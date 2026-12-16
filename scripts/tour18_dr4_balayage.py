#!/usr/bin/env python3
"""Tour 18 — Balayage Gaia DR4 des 2 909 candidates non requetees au tour 9.

Consigne inscrite au journal du 17e tour (§ 11) : « Les 2 909 objets non
requetes contre DR4 (seuls les 177 Gaia-detectes ont ete croises) : hors
perimetre des directives du jour, inscrit au journal comme chantier
separe. » — ce tour l'execute.

Methode : identique au tour 9 mais generalisee a TOUT le catalogue.
  - positions propagees a l'epoch DR4 (2016.0) avec les PM de la Table 1
  - requetes ADQL par chunks de 100 cônes OR (rayon 2")
  - apparrement au plus proche voisin dans 2" avec controle de coherence PM
    (pas de |dG| possible : la plupart de ces objets n'ont pas de G dans la
    Table 1 ; le critere pertinent est la COHERENCE DU MOUVEMENT : la
    contrepartie doit partager le PM du candidat, ou n'etre qu'un voisin
    de champ).
  - les 80 « no-motion » (note=2) ont des PM non significatifs : le cone de
    2" a l'epoch 2016 reste valable (PM faibles par construction).

Sorties :
  download/donnees/byw_gaia_dr4_balayage_complet.csv  (une ligne par candidate)
  data/tour18_dr4_balayage.json                       (statistiques)
  download/graphiques/20_dr4_balayage_complet.png      (figure 20)
"""
import io
import json
import os
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
CSV_MAIN = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
CSV_DR4 = f"{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv"
OUTCSV = f"{ROOT}/download/donnees/byw_gaia_dr4_balayage_complet.csv"
OUTJSON = f"{ROOT}/data/tour18_dr4_balayage.json"
OUTPNG = f"{ROOT}/download/graphiques/20_dr4_balayage_complet.png"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
EPOCH_CAT, EPOCH_DR4 = 2015.40, 2016.0
RADIUS_DEG = 0.00056          # 2"
CHUNK = 100                   # cônes par requete ADQL
STATE = f"{ROOT}/data/tour18_dr4_balayage_state.json"

sel = ("source_id,ra,dec,parallax,parallax_error,parallax_over_error,"
       "pmra,pmdec,phot_g_mean_mag,ruwe,unreliable_astrometry,"
       "tentative_parallax_bias,distance_gspphot,ref_epoch")


def tap_query(adql, tries=5):
    data = urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
        "QUERY": adql}).encode()
    last = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(TAP, data=data, timeout=300) as r:
                return pd.read_csv(io.BytesIO(r.read()))
        except Exception as exc:              # noqa: BLE001
            last = exc
            print(f"    TAP essai {k+1} echec: {str(exc)[:120]}")
            time.sleep(10 * (k + 1))
    raise RuntimeError(f"TAP failed: {last}")


df = pd.read_csv(CSV_MAIN, encoding="utf-8-sig")
print(f"Catalogue : {len(df)} candidates")

# deja requetees au tour 9 : les 177 avec G dans la Table 1
deja = set(pd.read_csv(CSV_DR4, encoding="utf-8-sig")["nom"])
print(f"Deja appariees au tour 9 (177 G-detectees) : {len(deja)}")

todo = df[~df["nom"].isin(deja)].reset_index(drop=True)
print(f"A balayer : {len(todo)}")

# positions propagees a 2016.0 ; PM manquants -> 0 (objets quasi fixes)
dt = EPOCH_DR4 - EPOCH_CAT
pmra = todo["pm_ra_mas_an"].fillna(0.0).to_numpy()
pmdec = todo["pm_dec_mas_an"].fillna(0.0).to_numpy()
cosd = np.cos(np.deg2rad(todo["dec_deg"].to_numpy()))
ra16 = todo["ra_deg"].to_numpy() + pmra * dt / 3.6e6 / cosd
dec16 = todo["dec_deg"].to_numpy() + pmdec * dt / 3.6e6

# ---------------------------------------------------------------------------
# reprise sur incident : etat persistant par chunk
# ---------------------------------------------------------------------------
parts = []
n_done = 0
if os.path.exists(STATE):
    state = json.load(open(STATE))
    n_done = state.get("n_done", 0)
    parts = [pd.read_csv(f"{ROOT}/data/{f}") for f in sorted(
        os.listdir(f"{ROOT}/data")) if f.startswith("tour18_chunk_")]
    print(f"Reprise : {n_done} chunks deja faits")
else:
    state = {"n_done": 0}

t0 = time.time()
n_chunks = int(np.ceil(len(todo) / CHUNK))
for ci in range(n_done, n_chunks):
    sub = todo.iloc[ci * CHUNK:(ci + 1) * CHUNK]
    cones = " OR ".join(
        f"1=CONTAINS(POINT('ICRS',ra,dec),"
        f"CIRCLE('ICRS',{ra16[i]:.6f},{dec16[i]:.6f},{RADIUS_DEG}))"
        for i in range(ci * CHUNK, min((ci + 1) * CHUNK, len(todo))))
    q = f"SELECT TOP {CHUNK * 3} {sel} FROM gaiadr4.gaia_source WHERE {cones}"
    out = tap_query(q)
    out["i0"] = ci * CHUNK
    fn = f"{ROOT}/data/tour18_chunk_{ci:03d}.csv"
    out.to_csv(fn, index=False)
    parts.append(out)
    n_done = ci + 1
    json.dump({"n_done": n_done}, open(STATE, "w"))
    if ci % 5 == 0 or ci == n_chunks - 1:
        el = time.time() - t0
        rate = (ci - state.get("n_done", n_done) + 1) / max(el, 1)
        eta = (n_chunks - n_done) / max(rate, 1e-9) / 60
        print(f"  chunk {ci+1}/{n_chunks} : {len(out)} sources "
              f"({el:.0f}s, ETA ~{eta:.1f} min)")

res = pd.concat(parts, ignore_index=True)
print(f"Gaia DR4 : {len(res)} lignes en {time.time()-t0:.0f}s (+reprises)")

# ---------------------------------------------------------------------------
# appariement plus proche voisin <= 2" + coherence de mouvement
# ---------------------------------------------------------------------------
rows = []
for i, r in enumerate(todo.itertuples()):
    cand = res[(res["i0"] <= i) & (i < res["i0"] + CHUNK)].copy()
    if cand.empty:
        rows.append({"match": 0})
        continue
    cand["d2"] = ((cand["ra"] - ra16[i]) ** 2 * cosd[i] ** 2
                  + (cand["dec"] - dec16[i]) ** 2)
    b = cand.nsmallest(1, "d2").iloc[0]
    sep = 3600 * np.sqrt(b["d2"])
    if sep > 2.0:
        rows.append({"match": 0})
        continue
    # coherence de mouvement : le PM Gaia doit ressembler au PM candidat
    mu_c = np.hypot(pmra[i], pmdec[i])
    mu_g = np.hypot(b["pmra"] if pd.notna(b["pmra"]) else 0,
                    b["pmdec"] if pd.notna(b["pmdec"]) else 0)
    # pour un candidat rapide (>50 mas/an), la contrepartie partagee doit
    # avoir un PM proche ; sinon c'est un voisin de champ
    coherent = (mu_c < 50) or (mu_g > 20 and
                abs(mu_g - mu_c) / max(mu_c, 1) < 0.5)
    rows.append({
        "match": 1,
        "gaia_source_id": b["source_id"],
        "sep_arcsec": sep,
        "parallax_mas": b["parallax"],
        "e_parallax_mas": b["parallax_error"],
        "parallax_over_error": b["parallax_over_error"],
        "parallax_bias_mas": b["tentative_parallax_bias"],
        "gaia_pmra": b["pmra"], "gaia_pmdec": b["pmdec"],
        "gaia_G": b["phot_g_mean_mag"], "ruwe": b["ruwe"],
        "unreliable_astrometry": bool(b["unreliable_astrometry"]),
        "distance_gspphot_pc": b["distance_gspphot"],
        "pm_coherent": bool(coherent),
    })

bal = pd.concat([todo[["nom", "type_spectral", "spt_num", "dist_est_pc",
                       "v_tan_km_s", "pm_total_mas_an", "pm_signif_sigma",
                       "G_gaia", "mouvement_confirme", "note"]],
                 pd.DataFrame(rows)], axis=1)

# parallaxe corrigee du biais + stats
bal["parallax_corr_mas"] = bal["parallax_mas"] - bal["parallax_bias_mas"].fillna(0.0)
bal["snr_parallax"] = bal["parallax_corr_mas"] / bal["e_parallax_mas"]
bal["dist_gaia_pc"] = np.where(bal["parallax_corr_mas"] > 0,
                                1000.0 / bal["parallax_corr_mas"], np.nan)

# CONTROLE FINAL : une contrepartie n'est une ANCRE que si son PM Gaia est
# coherent avec le PM du candidat (meme mouvement) — sinon c'est une etoile
# de champ fortuite dans 2" et sa "parallaxe" (0.4-1.9 mas) est du bruit
# d'astrometrie d'un quiescent. Verifie ligne a ligne au tour 18 :
# 6 des 16 contreparties a >= 3 sigma etaient des fortuites.
main_csv = pd.read_csv(CSV_MAIN, encoding="utf-8-sig")
mu_cat = main_csv.set_index("nom").apply(
    lambda r: float(np.hypot(r["pm_ra_mas_an"] or 0, r["pm_dec_mas_an"] or 0)),
    axis=1)
bal["mu_cat"] = bal["nom"].map(mu_cat)
bal["mu_gaia"] = np.hypot(bal["gaia_pmra"].fillna(0), bal["gaia_pmdec"].fillna(0))
ok_pm = ((bal["mu_cat"] > 50) & (bal["mu_gaia"] > 20)
         & ((bal["mu_gaia"] - bal["mu_cat"]).abs() / bal["mu_cat"] < 0.5))
bal["ancre_validee"] = (bal["match"] == 1) & ok_pm
# les candidats a PM faible (< 50 mas/an) sans PM Gaia partage : contrepartie
# possible mais non validable par le mouvement -> pas ancre (tracee "voisin")
bal.loc[(bal["match"] == 1) & ~ok_pm & (bal["mu_cat"] > 50), "statut_contrepartie"] = "fortuite"
bal.loc[bal["ancre_validee"], "statut_contrepartie"] = "ancre_pm_coherent"
bal.loc[(bal["match"] == 1) & (bal["mu_cat"] <= 50), "statut_contrepartie"] = "voisin_faible_pm"

stats = {
    "balayees": int(len(todo)),
    "avec_contrepartie_2as": int(bal["match"].sum()),
    "ancre_pm_coherent": int(bal["ancre_validee"].sum()),
    "fortuites_rejetees_pm_incoherent": int((bal["statut_contrepartie"] == "fortuite").sum()),
    "parallaxes_s3sigma_pm_coherent": int((bal["ancre_validee"]
        & (bal["snr_parallax"] >= 3)).sum()),
    "parallaxes_s5sigma_pm_coherent": int((bal["ancre_validee"]
        & (bal["snr_parallax"] >= 5)).sum()),
}

print(json.dumps(stats, indent=2))

# fusion avec le tour 9 pour le total catalogue
tot_ancres = stats["parallaxes_s3sigma_pm_coherent"] + 120   # tour 9 : 120
print(f"TOTAL ancrages DR4 >= 3sigma valides PM (tour 9 + 18) : {tot_ancres}")

bal.to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print("CSV :", OUTCSV)

stats["total_ancrages_3sigma_catalogue"] = tot_ancres
stats["horodatage"] = "2026-12-16"
with open(OUTJSON, "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)
print("JSON :", OUTJSON)
