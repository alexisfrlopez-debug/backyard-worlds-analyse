#!/usr/bin/env python3
"""Tour 15 — Recoupement des 6 candidates d'Essai (2026, Zenodo 25244354)
contre les catalogues externes disponibles (Cepeda recherche/connus, SUDA,
UltracoolSheet v2.1.0) et contre notre liste maîtresse (3 086).

Répond à deux questions :
  1. La publication Essai touche-t-elle nos candidates ? (nouvelle fenêtre)
  2. La revendication « no prior public ultracool-dwarf identification »
     tient-elle contre les jeux publics que nous avons déjà ?
Sortie : data/tour15_essai_recoupement.json + CSV
"""
import json

import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
EXT = f"{ROOT}/data/externe"
OUT_JSON = f"{ROOT}/data/tour15_essai_recoupement.json"
OUT_CSV = f"{ROOT}/download/donnees/byw_essai2026_recoupement.csv"

cepeda = pd.read_csv(f"{EXT}/cepeda_catalogue.csv", encoding="utf-8-sig")
connus = pd.read_csv(f"{EXT}/cepeda_known_dwarfs.csv", encoding="utf-8-sig")
suda = pd.read_csv(f"{EXT}/suda/catalog/suda_catalog.csv", encoding="utf-8-sig")
ucs = pd.read_csv(f"{ROOT}/data/ucs/UltracoolSheet_-_Main.csv", low_memory=False)
ucs = ucs[ucs["ra_j2000_P1"].notna() & ucs["dec_j2000_P1"].notna()]
essai = pd.read_csv(f"{EXT}/tour15_zenodo/"
                    "25244354_euclid_dr1_spherex_6_candidates_catalog_v1.csv")
maitre = pd.read_csv(f"{ROOT}/download/donnees/byw_spherex_dr1_empilement.csv",
                     encoding="utf-8-sig")
print(f"jeux : Cepeda {len(cepeda)} | connus {len(connus)} | SUDA {len(suda)} "
      f"| UCS {len(ucs)} | Essai {len(essai)} | maîtres {len(maitre)}")


def angsep(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = map(np.radians, [ra1, dec1, ra2, dec2])
    dra = ra2 - ra1
    a = (np.sin((dec2 - dec1) / 2) ** 2
         + np.cos(dec1) * np.cos(dec2) * np.sin(dra / 2) ** 2)
    return np.degrees(2 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))) * 3600


JEUX = [
    ("cepeda_recherche", cepeda, "ra_catwise", "dec_catwise"),
    ("cepeda_connus", connus, "sx_ra", "sx_dec"),
    ("suda", suda, "RA", "Dec"),          # positions SUDA ~ époque SPHEREx
    ("ucs_v2_1", ucs, "ra_j2000_P1", "dec_j2000_P1"),   # époque J2000
]

rows, res = [], []
for _, e in essai.iterrows():
    ra, dec = e["RA_Euc_deg"], e["Dec_Euc_deg"]
    nom = e["CatWISE_Name"]
    row = {"nom": nom, "tier_essai": e["Tier"], "spt_essai": e["Est_SpT"],
           "w2_vega": e["W2_Vega"], "j_moins_w2": e["J_minus_W2"],
           "pm_mas_an": e["pm_2ep_mas_yr"],
           "teff_k": e["Teff_K"], "d_evol_pc": e["d_evol_pc"],
           "dans_liste_byw": "non"}
    # 1) notre liste : par désignation (noms CatWISE des deux côtés)
    n_court = nom.replace("CWISE ", "")
    pres = maitre[maitre["nom"] == n_court]
    if len(pres):
        row["dans_liste_byw"] = "oui"
        row["type_projet"] = pres.iloc[0]["type_projet"]
    # 2) cônes sur les jeux externes (30" — couvre l'écart d'époque ~1-2")
    for lab, df, c_ra, c_dec in JEUX:
        d = angsep(ra, dec, df[c_ra].values, df[c_dec].values)
        i = int(d.argmin())
        sep = float(d.min())
        row[f"sep_{lab}"] = round(sep, 2)
        if sep <= 30:
            src = df.iloc[i]
            extra = ""
            if lab == "cepeda_recherche":
                extra = f" type={src['spt']} w2={src['w2_catwise']}"
            if lab == "cepeda_connus":
                extra = f" name={src['name']} liste={src['known_list']}"
            if lab == "suda":
                extra = f" Teff={src['Teff']}"
            if lab == "ucs_v2_1":
                extra = f" name={src['name']}"
            row[f"match_{lab}"] = f"{sep:.1f}\"{extra}"
        else:
            row[f"match_{lab}"] = ""
    rows.append(row)
    res.append(row)
    seps = [row["sep_cepeda_recherche"], row["sep_cepeda_connus"],
            row["sep_suda"], row["sep_ucs_v2_1"]]
    print(f"{nom:28s} tier={row['tier_essai']:26s} sep_min="
          f"{min(seps):5.1f}\" | maîtres={row['dans_liste_byw']}")

df = pd.DataFrame(rows)
df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

bilan = {
    "n_essai": len(essai),
    "dans_notre_liste_3086": int((df["dans_liste_byw"] == "oui").sum()),
    "dans_cepeda_recherche_30as": int((df["match_cepeda_recherche"] != "").sum()),
    "dans_cepeda_connus_30as": int((df["match_cepeda_connus"] != "").sum()),
    "dans_suda_30as": int((df["match_suda"] != "").sum()),
    "dans_ucs_30as": int((df["match_ucs_v2_1"] != "").sum()),
    "plus_proche_tous_catalogues_as": round(float(df[[
        "sep_cepeda_recherche", "sep_cepeda_connus", "sep_suda",
        "sep_ucs_v2_1"]].min().min()), 2),
}
print("\nBILAN :", json.dumps(bilan, indent=1))
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump({"bilan": bilan, "lignes": rows}, f, indent=1, ensure_ascii=False)
print("OK ->", OUT_JSON)
print("OK ->", OUT_CSV)
