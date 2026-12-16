#!/usr/bin/env python3
"""Suivi 9b (tour 6) — Ré-écran de duplication MAST conscient des mouvements
propres réels des 28 candidates Y.

Correction : l'écran initial (suivi 9) interrogeait des cônes de 18" autour
des positions CatWISE2020 en supposant des « mouvements propres non mesurés
ou négligeables » — hypothèse fausse. Les 28 sources W2-only ont TOUTES un
mouvement propre mesuré dans la Table 1 (150-1202 mas/an). Les positions
CatWISE2020 réfèrent à l'époque MJD 57170 (28 mai 2015, Marocco et al. 2021)
: d'ici la fin du cycle 7 (30 juin 2029), les cibles se seront déplacées de
2 à 17" de leur position catalogue. Un cône de 18" centré sur la position
catalogue peut donc manquer une observation JWST/HST pointée sur la position
propagée. Un mouvement propre ≥ 3σ exclut en outre les quasars/galaxies —
mais l'écran doit couvrir la trace complète 2015,4-2029,5.

Méthode :
  - cône Mast.Caom.Cone centré sur la position CatWISE2020, de rayon
    r_i = 18" + µ_i × 14,1 ans (dérive maximale 2015,4 -> 2029,5) ;
  - les 7 candidates « métallicité » et la cible de validation sont reprises
    telles quelles de l'écran v1 (déjà conscientes des PM : positions
    prédites 2026,5 pour les Gaia, GO-2124 pour la validation) ;
  - journal JSONL incrémental neuf (data/mast_ecran_v2.jsonl), les résultats
    v2 remplacent download/donnees/byw_mast_ecran.csv.

Sortie : byw_mast_ecran.csv (régénéré) + verdict.
"""
import json
import math
import os
import shutil
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import requests

ROOT = "/home/z/my-project"
Y7 = f"{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv"
JL_V1 = f"{ROOT}/data/mast_ecran.jsonl"
JL = f"{ROOT}/data/mast_ecran_v2.jsonl"
OUT = f"{ROOT}/download/donnees/byw_mast_ecran.csv"

API = "https://mast.stsci.edu/api/v0/invoke"
WORKERS = 6
EPOCH_CATWISE = 2015.396          # MJD 57170
T_FIN = 2029.5                    # 30 juin 2029 (fin période GO cycle 7)
ARCSEC_BASE = 18.0                # rayon d'appariement d'une observation


def sep_arcsec(ra1, dec1, ra2, dec2):
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    return math.degrees(math.acos(min(
        1.0, math.sin(d1) * math.sin(d2)
        + math.cos(d1) * math.cos(d2) * math.cos(r1 - r2)))) * 3600


def cone(nom, ra, dec, radius, timeout=150, retries=2):
    payload = json.dumps({"service": "Mast.Caom.Cone", "format": "json",
                          "params": {"ra": ra, "dec": dec, "radius": radius}})
    for i in range(retries):
        try:
            r = requests.post(
                API, data={"request": payload},
                headers={"Content-Type":
                         "application/x-www-form-urlencoded"},
                timeout=timeout)
            r.raise_for_status()
            d = r.json()
            if d.get("status") != "COMPLETE":
                raise RuntimeError(d.get("msg", "?"))
            return d.get("data", [])
        except Exception as e:  # noqa: BLE001
            if i == retries - 1:
                return {"__erreur__": f"{type(e).__name__}: {e}"}
            time.sleep(5)


# ---- cibles -------------------------------------------------------------------
# 28 candidates Y : cône centré sur la position CatWISE2020, rayon PM-aware.
y7 = pd.read_csv(Y7, encoding="utf-8-sig")
cibles = []
for _, r in y7.iterrows():
    derive = r["pm_total_mas_an"] / 1000.0 * (T_FIN - EPOCH_CATWISE)  # "
    radius_deg = (ARCSEC_BASE + derive) / 3600.0
    cibles.append((r["nom_catwise"], r["ra_deg"], r["dec_deg"], radius_deg,
                   "jwst_y"))
    if derive > 10:
        print(f"  {r['nom_catwise']} : mu = {r['pm_total_mas_an']:.0f} mas/an"
              f" -> derive 2015,4-2029,5 = {derive:.1f}\" ; rayon "
              f"{ARCSEC_BASE + derive:.1f}\"")
# 7 candidates métallicité : positions prédites 2026,5 (PM Gaia), cône 94"
met = pd.read_csv(f"{ROOT}/download/donnees/byw_metallicite_7_candidates.csv",
                  encoding="utf-8-sig")
for _, r in met.iterrows():
    cibles.append((r["nom"], r["ra_deg_ep2026_5"], r["dec_deg_ep2026_5"],
                   0.026, "metallicite"))
# cible de validation GO-2124 (cycle 1)
cibles.append(("J171104.60+350036.8", 257.7684, 35.0100, 0.005, "validation"))

deja = set()
if os.path.exists(JL):
    with open(JL, encoding="utf-8") as f:
        for line in f:
            try:
                deja.add(json.loads(line)["cible"])
            except (json.JSONDecodeError, KeyError):
                pass
todo = [c for c in cibles if c[0] not in deja]
print(f"Écran MAST v2 : {len(cibles)} requêtes (28 Y PM-aware + 7 métallicité "
      f"+ 1 validation) ; rayons Y {min(c[3] for c in cibles if c[4] == 'jwst_y') * 3600:.0f}-"
      f"{max(c[3] for c in cibles if c[4] == 'jwst_y') * 3600:.0f}\" ; "
      f"déjà traitées : {len(deja)} ; à faire : {len(todo)}")

with open(JL, "a", encoding="utf-8") as out:
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        fut = {ex.submit(cone, nom, ra, dec, rad): (nom, ra, dec, rad, grp)
               for nom, ra, dec, rad, grp in todo}
        done = 0
        for f in as_completed(fut):
            nom, ra, dec, rad, grp = fut[f]
            res = f.result()
            done += 1
            if isinstance(res, dict):
                out.write(json.dumps({"cible": nom, "groupe": grp,
                                      "erreur": res["__erreur__"],
                                      "obs_collection": None}) + "\n")
            else:
                for o in res:
                    out.write(json.dumps({
                        "cible": nom, "groupe": grp,
                        "sep_arcsec": round(sep_arcsec(
                            ra, dec, o.get("s_ra") or ra,
                            o.get("s_dec") or dec), 2),
                        "obs_collection": o.get("obs_collection"),
                        "instrument_name": o.get("instrument_name"),
                        "dataproduct_type": o.get("dataproduct_type"),
                        "obs_id": o.get("obs_id"),
                        "target_name": o.get("target_name"),
                        "proposal_id": o.get("proposal_id"),
                        "t_exptime_s": o.get("t_exptime"),
                        "s_ra": o.get("s_ra"), "s_dec": o.get("s_dec"),
                    }, default=str) + "\n")
                if not res:
                    out.write(json.dumps({"cible": nom, "groupe": "jwst_y",
                                          "vide": True,
                                          "obs_collection": None}) + "\n")
            out.flush()
            print(f"  [{done}/{len(todo)}] {nom} : "
                  f"{'ERREUR' if isinstance(res, dict) else len(res)} lignes")

# ---- synthèse (v2 = canonique) -------------------------------------------------
if os.path.exists(OUT):
    shutil.copy(OUT, f"{ROOT}/data/byw_mast_ecran_v1_backup.csv")
rows, erreurs = [], []
with open(JL, encoding="utf-8") as f:
    for line in f:
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("erreur"):
            erreurs.append((d["cible"], d["erreur"]))
        elif not d.get("vide"):
            rows.append(d)

df = pd.DataFrame(rows)
df.to_csv(OUT, index=False, encoding="utf-8-sig")
print(f"\nCSV : {OUT} ({len(df)} appariements)")
print("\nAppariements par mission :")
print(df["obs_collection"].fillna("?").value_counts().to_string())

val = df[df["groupe"] == "validation"]
jw_val = val[val["obs_collection"] == "JWST"]
print(f"\nValidation GO-2124 : {len(jw_val)} obs JWST -> "
      f"{'OK' if len(jw_val) >= 10 else 'A REVOIR'}")

for grp in ("jwst_y", "metallicite"):
    sub = df[df["groupe"] == grp]
    jw = sub[sub["obs_collection"] == "JWST"]
    n_cibles = {"jwst_y": 28, "metallicite": 7}[grp]
    print(f"\n== {grp} : {len(sub)} appariements toutes missions, "
          f"{len(jw)} JWST ==")
    if len(jw):
        print(jw[["cible", "sep_arcsec", "instrument_name", "proposal_id",
                  "obs_id", "target_name"]].to_string(index=False))
    print(f"-> JWST : {len(jw)} doublon(s) sur {n_cibles} cibles vérifiées")
if erreurs:
    print(f"\nATTENTION {len(erreurs)} erreurs réseau/timeout :", erreurs)
