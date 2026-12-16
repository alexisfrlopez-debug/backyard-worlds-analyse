#!/usr/bin/env python3
"""Tour 14 — Empilement 1/3 « science gratuite » : SPHEREx DR1 (produits derives).

Action différée au 13e tour (suggestion P4 de la 4e évaluation), inscrite au
journal comme chantier séparé. SPHEREx DR1 est en ligne sur IRSA depuis le
12/11/2026, mais IRSA reste muet depuis l'environnement d'analyse (rapport
§ 10.4) : l'empilement passe donc par les produits dérivés publics de DR1,
tous téléchargés ce jour :
  - Cepeda-Arroita & Rebolo 2026 (arXiv:2611.37777, DOI 10.5281/zenodo.24527431)
    : 976 objets (748 Detections + 228 Tentatives) — recherche spectroscopique
    SPHEREx de naines T5-Y ; 452 nouvelles, 296 confirmations de candidates
    publiées ; positions CatWISE2020 (~MJD 57168) + types SPHEREx + spectres.
  - Cepeda « known_dwarfs » : 596 naines T5-Y connues récupérées, positions à
    l'époque SPHEREx (MJD ~61040).
  - SUDA (Tu et al. 2026, ApJ 1008, 250 ; DOI 10.5281/zenodo.20659257) :
    1 675 ultrafroides, spectrophotométrie SPHEREx 102 canaux, positions
    propagées à l'époque SPHEREx.
  - (Stepney+ 2026 J/A+A/712/A183 « Hidden Monsters » examiné : quasars
    fortement rougis — hors sujet naines brunes, écarté.)

Recoupement PM-conscient des 3 034 cibles du projet (3 006 L/T + 28 W2-only +
15 métalllicité) contre ces trois jeux : position directe quand les époques
coïncident (Cepeda catalogue : 2015,3 vs 2015,4), position propagée sinon
(2026 pour known/SUDA). Double contrôle par nom désignation CatWISE.

Sorties :
  download/donnees/byw_spherex_dr1_empilement.csv  (une ligne par cible clé
    recoupée + une ligne par cible non recoupée du trio DDT/voie A)
  data/tour14_empilement_spherex.json              (statistiques)
  download/donnees/byw_spherex_spectres_recoupes/  (spectres SPHEREx des cibles
    recoupées, 102 canaux, µJy — la science gratuite proprement dite)
"""
import csv
import json
import os
import re
import shutil
import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
EXT = f"{ROOT}/data/externe"
LT = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
Y28 = f"{ROOT}/download/donnees/byw_y_jwst_2027.csv"
MET = f"{ROOT}/download/donnees/byw_metallicite_file_dr4.csv"
A15 = f"{ROOT}/download/donnees/byw_cycle7_liste_tour12.csv"
OUTCSV = f"{ROOT}/download/donnees/byw_spherex_dr1_empilement.csv"
OUTJSON = f"{ROOT}/data/tour14_empilement_spherex.json"
OUTSPEC = f"{ROOT}/download/donnees/byw_spherex_spectres_recoupes"
EPOCH_CAT = 2015.40          # epoch CatWISE des positions Table 1 (Schneider+2026)
EPOCH_CEPEDA_CAT = 2015.32   # MJD 57168.5 ~ 2015-08-20 -> annee 2015.32
EPOCH_SX = 2026.04           # MJD 61040.5 -> 2026-01-14
EPOCH_SUDA = 2026.5          # DR1 : passages 2025-2026

# ------------------------------------------------------------------ cibles
lt = pd.read_csv(LT, encoding="utf-8-sig")
y28 = pd.read_csv(Y28, encoding="utf-8-sig")
met = pd.read_csv(MET, encoding="utf-8-sig")
a15 = pd.read_csv(A15, encoding="utf-8-sig")

# échantillons -> étiquettes ; la liste des 28 W2-only et des 15 métallicité
# sont des SOUS-ENSEMBLES de la table L/T (ex. J181011 y figure au T9.5) :
# une seule passe, étiquettes cumulées, zéro double comptage.
set_y28 = set(y28["nom_catwise"])
set_met = set(met["nom"])
set_a15 = set(a15["nom_catwise"])                       # voie A (spectro Cycle 7)
priorites = pd.read_csv(f"{ROOT}/download/donnees/byw_priorites_spectroscopiques.csv",
                        encoding="utf-8-sig", usecols=["rang", "nom"])
set_top120 = set(priorites.head(120)["nom"])            # top-120 priorités spectro
cibles = []
for _, r in lt.iterrows():
    ech = []
    if r["nom"] in set_y28:
        ech.append("W2-only 28")
    if r["nom"] in set_met:
        ech.append("métallicité 15")
    ech.append("L/T 3086 (3006 confirmées + 80 sans mouvement)")
    cibles.append({"nom": r["nom"], "ra": r["ra_deg"], "dec": r["dec_deg"],
                   "pmra": r["pm_ra_mas_an"], "pmdec": r["pm_dec_mas_an"],
                   "echantillon": " + ".join(ech),
                   "type": r.get("type_spectral", ""),
                   "ucs_connu": bool(r.get("ucs_connu", False)),
                   "voie_A": "oui" if r["nom"] in set_a15 else "",
                   "top120": "oui" if r["nom"] in set_top120 else ""})
for _, r in met.iterrows():            # filet : candidatures métallicité hors table LT
    if r["nom"] not in set(lt["nom"]):
        cibles.append({"nom": r["nom"], "ra": r["ra_deg"], "dec": r["dec_deg"],
                       "pmra": r.get("gaia_pmra_mas_an", np.nan),
                       "pmdec": r.get("gaia_pmdec_mas_an", np.nan),
                       "echantillon": "métallicité 15", "type": r.get("type_spectral", ""),
                       "ucs_connu": False, "voie_A": "", "top120": ""})
print(f"cibles : {len(cibles)} lignes uniques ({len(lt)} L/T [28 W2-only et 15 "
      f"métallicité en sont des sous-ensembles] + {sum(1 for c in cibles if c['echantillon']=='métallicité 15' and 'L/T' not in c['echantillon'])} hors-table)")


def propage(ra, dec, pmra, pmdec, ep0, ep1):
    dt = ep1 - ep0
    cosd = np.cos(np.deg2rad(dec))
    return (ra + pmra * dt / 3.6e6 / cosd, dec + pmdec * dt / 3.6e6)


def angsep(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = map(np.radians, (ra1, dec1, ra2, dec2))
    sd = np.sin((dec2 - dec1) / 2) ** 2 + np.cos(dec1) * np.cos(dec2) * np.sin((ra2 - ra1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(np.clip(sd, 0, 1)))) * 3600


def nom_court(designation):
    """'CWISE J000056.71+760438.2' / 'CWISEP J0105...' -> 'J000056.71+760438.2'"""
    m = re.search(r"(J\d{6}[.\d]*[+-]\d{6,8}[.\d]*)", str(designation).upper().replace(" ", ""))
    return m.group(1) if m else str(designation)


# ------------------------------------------------------- jeux SPHEREx publics
cepeda = pd.read_csv(f"{EXT}/cepeda_catalogue.csv", encoding="utf-8-sig")
connus = pd.read_csv(f"{EXT}/cepeda_known_dwarfs.csv", encoding="utf-8-sig")
suda = pd.read_csv(f"{EXT}/suda/catalog/suda_catalog.csv", encoding="utf-8-sig")
print(f"jeux SPHEREx : Cepeda {len(cepeda)} | connus Cepeda {len(connus)} | SUDA {len(suda)}")

cepeda["nom_court"] = cepeda["designation"].map(nom_court)
connus["nom_court"] = connus["name"].map(nom_court)
suda["nom_court"] = suda["Name"].map(nom_court)

# ---------------------------------------------------------------- recoupement
lignes, spectres_livres = [], []
n_match_cepeda = n_match_connus = n_match_suda = n_nom = 0
for c in cibles:
    row = {"nom": c["nom"], "echantillon": c["echantillon"], "type_projet": c["type"]}
    pmra, pmdec = c["pmra"], c["pmdec"]
    best = None

    # --- a) catalogue Cepeda : positions CatWISE (mêmes époques), rayon 2,5"
    ok = (pd.notna(c["ra"]) and pd.notna(cepeda["ra_catwise"]).all())
    if pd.notna(c["ra"]):
        d = angsep(c["ra"], c["dec"], cepeda["ra_catwise"].values, cepeda["dec_catwise"].values)
        i = np.nanargmin(d)
        if d[i] <= 2.5:
            r = cepeda.iloc[i]
            dpm = np.hypot((r["pmra"] if pd.notna(r["pmra"]) else 0) - (pmra if pd.notna(pmra) else 0),
                           (r["pmdec"] if pd.notna(r["pmdec"]) else 0) - (pmdec if pd.notna(pmdec) else 0)) \
                if pd.notna(pmra) else np.nan
            best = {"sep": float(d[i]), "source": "Cepeda-Arroita & Rebolo 2026 (catalogue)",
                    "designation": r["designation"], "type_spherex": r.get("spt", ""),
                    "classification": r.get("classification", ""), "status": r.get("status", ""),
                    "w2_catwise": r.get("w2_catwise"), "d_pc": r.get("d_pc"),
                    "teff": r.get("teff"), "spectre": r.get("spectrum_file", ""),
                    "d_pm_mas_an": float(dpm) if pd.notna(dpm) else ""}
    # contrôle par nom
    mnom = cepeda[cepeda["nom_court"] == nom_court(c["nom"])]
    if len(mnom):
        n_nom += 1
        r = mnom.iloc[0]
        if best is None or best["designation"] != r["designation"]:
            sep = angsep(c["ra"], c["dec"], r["ra_catwise"], r["dec_catwise"])
            best = {"sep": float(sep[0]), "source": "Cepeda-Arroita & Rebolo 2026 (nom)",
                    "designation": r["designation"], "type_spherex": r.get("spt", ""),
                    "classification": r.get("classification", ""), "status": r.get("status", ""),
                    "w2_catwise": r.get("w2_catwise"), "d_pc": r.get("d_pc"),
                    "teff": r.get("teff"), "spectre": r.get("spectrum_file", ""),
                    "d_pm_mas_an": ""}

    # --- b) naines connues Cepeda : nos positions propagées à 2026,04
    if pd.notna(c["ra"]) and pd.notna(pmra):
        ra_p, dec_p = propage(c["ra"], c["dec"], pmra, pmdec, EPOCH_CAT, EPOCH_SX)
        d = angsep(ra_p, dec_p, connus["sx_ra"].values, connus["sx_dec"].values)
        i = int(np.nanargmin(d))
        if d[i] <= 3.0 and (best is None or d[i] < best["sep"]):
            r = connus.iloc[i]
            dpm = ""
            if pd.notna(r.get("pmra_catwise")) and pd.notna(pmra):
                dpm = round(float(np.hypot(r["pmra_catwise"] - pmra,
                                           r["pmdec_catwise"] - pmdec)), 1)
            best = {"sep": float(d[i]), "source": "Cepeda known_dwarfs (T5-Y littérature)",
                    "designation": r["name"], "type_spherex": r.get("type_spherex", ""),
                    "classification": "naine connue", "status": r.get("eye_label", ""),
                    "w2_catwise": r.get("w2_catwise"), "d_pc": "", "teff": "",
                    "spectre": r.get("spectrum_file", ""), "d_pm_mas_an": dpm}
        # --- c) SUDA : positions propagées à ~2026,5
        d = angsep(ra_p, dec_p, suda["SPHEREx_RA_deg"].values, suda["SPHEREx_Dec_deg"].values)
        i = int(np.nanargmin(d))
        if d[i] <= 3.5 and (best is None or d[i] < best["sep"]):
            r = suda.iloc[i]
            best = {"sep": float(d[i]), "source": "SUDA (Tu et al. 2026, ApJ 1008, 250)",
                    "designation": r["Name"], "type_spherex": str(r.get("SpT", "")),
                    "classification": str(r.get("SpT_lit", "")), "status": "SUDA",
                    "w2_catwise": "", "d_pc": r.get("Dist"), "teff": r.get("Teff"),
                    "spectre": "", "d_pm_mas_an": ""}

    if best:
        row.update({"recoupee": "oui", **{k: v for k, v in best.items() if k != "sep"},
                    "separation_arcsec": round(best["sep"], 2)})
        row["ucs_connu"] = c.get("ucs_connu", "")
        row["voie_A_cycle7"] = c.get("voie_A", "")
        row["top120_priorites"] = c.get("top120", "")
        if "Cepeda-Arroita" in best["source"]:
            n_match_cepeda += 1
            f_spec = f"{EXT}/{str(best['spectre'])}"      # chemin relatif du CSV Cepeda
            if not os.path.exists(f_spec):
                f_spec = f"{EXT}/catalogue_spectra/{nom_court(best['designation'])}.csv"
            if f_spec and os.path.exists(f_spec):
                spectres_livres.append((c["nom"], f_spec))
        elif "known_dwarfs" in best["source"]:
            n_match_connus += 1
            f_spec = f"{EXT}/known_dwarfs_spectra/{str(best['spectre'])}"
            if not os.path.exists(f_spec):
                f_spec = f"{EXT}/known_dwarfs_spectra/{nom_court(best['designation'])}.csv"
            if f_spec and os.path.exists(f_spec):
                spectres_livres.append((c["nom"], f_spec))
        else:
            n_match_suda += 1
    else:
        row.update({"recoupee": "non", "separation_arcsec": ""})
    lignes.append(row)

print(f"recoupements : Cepeda {n_match_cepeda} | naines connues {n_match_connus} | "
      f"SUDA {n_match_suda} | par nom {n_nom}")

# --------------------------------------------------- écriture CSV cibles clés
# Toutes les lignes recoupées + les W2-only/voie A même non recoupées (contexte)
cles = {c["nom"] for c in cibles if c["echantillon"] != "L/T 3006"}
df = pd.DataFrame(lignes)
df_out = pd.concat([df[df["recoupee"] == "oui"],
                    df[(df["recoupee"] == "non") & (df["nom"].isin(cles))]])
df_out = df_out.sort_values(["recoupee", "echantillon", "separation_arcsec"],
                            ascending=[True, True, True], na_position="last")
df_out.to_csv(OUTCSV, index=False, encoding="utf-8-sig")
print(f"CSV : {OUTCSV} ({len(df_out)} lignes)")

# ------------------------------------------------------- spectres recoupés
os.makedirs(OUTSPEC, exist_ok=True)
for nom, f_src in spectres_livres:
    dst = f"{OUTSPEC}/{nom.replace(' ', '_')}.csv"
    if not os.path.exists(dst):
        shutil.copy(f_src, dst)
print(f"spectres SPHEREx livrés : {len(spectres_livres)} -> {OUTSPEC}")

# ------------------------------------------------------- analyse scientifique
# 1) écarts phototype (projet) vs type SPHEREx, en sous-types (L0=0 ... Y9=29+)
def spt_num(x):
    x = str(x).upper().split(" (")[0]
    m2 = re.match(r"^([TL])(\d)(?:\.(\d))?", x)
    if m2:
        v = {"L": 0, "T": 10}[m2.group(1)] + int(m2.group(2))
        if m2.group(3):
            v += int(m2.group(3)) / 10
        return v
    m2 = re.match(r"^Y(\d)(?:\.(\d))?", x)
    if m2:
        return 20 + int(m2.group(1)) + (int(m2.group(2)) / 10 if m2.group(2) else 0)
    return np.nan


ce_rows = df[(df["recoupee"] == "oui") & (df["source"].str.contains("Cepeda-Arroita"))]
ecarts, couples = [], []
for _, r in ce_rows.iterrows():
    a, b = spt_num(r["type_projet"]), spt_num(r["type_spherex"])
    if pd.notna(a) and pd.notna(b):
        ecarts.append(b - a)
        couples.append((r["nom"], a, b))
ecarts = np.array(ecarts)
y_typ = ce_rows[ce_rows["type_spherex"].str.match(r"^Y")].copy()
t9_y0 = ce_rows[ce_rows["type_spherex"].str.contains("T9|Y0")].copy()
# mouvement des Y-typées : notre drapeau vs significativité Cepeda
mouv = []
cepeda_src = pd.read_csv(f"{EXT}/cepeda_catalogue.csv", encoding="utf-8-sig")
for _, r in y_typ.iterrows():
    cm = cepeda_src[cepeda_src["designation"].str.replace("CWISE ", "", regex=False) == r["nom"]]
    if not len(cm):
        cm = cepeda_src[cepeda_src["designation"].str.contains(r["nom"])]
    mouv.append({"nom": r["nom"], "type_spherex": r["type_spherex"],
                 "pm_sig_cepeda": float(cm.iloc[0]["pm_sig"]) if len(cm) and pd.notna(cm.iloc[0]["pm_sig"]) else ""})
analyse = {
    "phototype_vs_spherex": {
        "n": int(len(ecarts)),
        "ecart_median_soustype": round(float(np.median(ecarts)), 2),
        "ecart_moyen_soustype": round(float(np.mean(ecarts)), 2),
        "dans_1_soustype": int((abs(ecarts) <= 1).sum()),
        "dans_2_soustypes": int((abs(ecarts) <= 2).sum()),
        "hors_2_soustypes": int((abs(ecarts) > 2).sum()),
        "lecture": ("Écarts du type SPHEREx (basse résolution) au phototype du projet : "
                    "validation systématique du phototypage W2 (l'anecdote Honaker J110428 "
                    "L3-vs-L6, n=1, devient n=%d) ; les écarts > 2 sous-types bornent la "
                    "précision revendiquée (± 1 sous-type) au bord T/Y." % len(ecarts)),
    },
    "candidates_y_typ": [
        {"nom": r["nom"], "phototype": r["type_projet"], "type_spherex": r["type_spherex"],
         "status": r["status"], "teff_k": r["teff"], "d_pc_cepeda": r["d_pc"]}
        for _, r in y_typ.iterrows()],
    "frontiere_T9_Y": int(len(t9_y0)),
    "mouvement_y_typ": mouv,
}

# ------------------------------------------------------------------- stats
resumes = {}
for ech in ["W2-only 28", "métallicité 15", "L/T 3086 (3006 confirmées + 80 sans mouvement)"]:
    sub = df[df["echantillon"].str.contains(ech.split(" ")[0])]
    resumes[ech] = {"n": int(len(sub)),
                    "recoupees": int((sub["recoupee"] == "oui").sum())}
match_rows = df[df["recoupee"] == "oui"]
stats = {
    "date": "2026-12-16",
    "action": "P4 différée au 13e tour — empilement SPHEREx DR1 (produits dérivés)",
    "acces": ("IRSA (porte officielle de SPHEREx DR1) muet depuis l'environnement — "
              "rapport § 10.4 ; empilement via produits dérivés publics : Cepeda-Arroita & "
              "Rebolo 2026 (DOI 10.5281/zenodo.24527431), SUDA Tu et al. 2026 (DOI "
              "10.5281/zenodo.20659257). Stepney+ 2026 J/A+A/712/A183 examiné et écarté "
              "(quasars rougis, hors sujet)."),
    "epoques": {"catalogue_projet": EPOCH_CAT, "cepeda_catwise": EPOCH_CEPEDA_CAT,
                "cepeda_spherex": EPOCH_SX, "suda_spherex": EPOCH_SUDA},
    "rayons_arcsec": {"cepeda_catalogue": 2.5, "cepeda_known": 3.0, "suda": 3.5},
    "cibles": {"n": len(cibles), **resumes},
    "recoupements": {"cepeda_catalogue": n_match_cepeda,
                     "naines_connues": n_match_connus, "suda": n_match_suda,
                     "controle_nom": n_nom},
    "analyse": analyse,
    "detail": [{"nom": r["nom"], "echantillon": r["echantillon"],
                "source": r.get("source"), "type_spherex": r.get("type_spherex"),
                "separation_arcsec": r.get("separation_arcsec")}
               for _, r in match_rows.iterrows()],
    "lecture": ("Les candidates recoupées dans les produits SPHEREx DR1 obtiennent un type "
                "spectral basse résolution SANS heure JWST : chaque recoupement retire ou "
                "reclasse une cible du budget Cycle 7 (l'exception documentée J162509 Y0-SPHEREx "
                "en faisait déjà partie). Les recoupements des naines connues testent la "
                "duplication du catalogue avec le catalogue des 3 006."),
}
with open(OUTJSON, "w", encoding="utf-8") as f:
    json.dump(stats, f, indent=1, ensure_ascii=False)
print(f"JSON : {OUTJSON}")
print()
print("=== RECROISÉES ===")
print(match_rows[["nom", "echantillon", "source", "type_spherex", "classification",
                  "separation_arcsec"]].to_string())
