#!/usr/bin/env python3
"""Suivi 9 (v4, définitif) — Écran de duplication MAST réel.

Méthode validée : service CAOM Mast.Caom.Cone (cône), qui indexe bien les
observations JWST/HST des cibles FIXES (validation : J171104.60+350036.8,
GO-2124 -> 20 obs JWST retrouvées ; les cibles MOBILES comme TRAPPIST-1 ont
des positions CAOM inutilisables, hors sujet ici).

Cibles :
  - 28 candidates Y du plan JWST Cycle 7 : cône 18" sur la position catalogue
    (mouvements propres inconnus ou négligeables) ;
  - 7 candidates « métallicité » : PM Gaia jusqu'à ~8"/an -> cône 94" sur la
    position prédite à l'époque 2026.5, couvrant la trace 2016-2029 ;
  - 1 cible de validation (GO-2124).

Reprise JSONL incrémentale. Sorties : byw_mast_ecran.csv + verdict.
"""
import json
import math
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import requests

ROOT = "/home/z/my-project"
Y7 = f"{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv"
MET = f"{ROOT}/download/donnees/byw_metallicite_7_candidates.csv"
JL = f"{ROOT}/data/mast_ecran.jsonl"
OUT = f"{ROOT}/download/donnees/byw_mast_ecran.csv"

API = "https://mast.stsci.edu/api/v0/invoke"
WORKERS = 4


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


# ---- cibles et éventail ------------------------------------------------------
cibles = []
for _, r in pd.read_csv(Y7, encoding="utf-8-sig").iterrows():
    cibles.append((r["nom_catwise"], r["ra_deg"], r["dec_deg"], 0.005,
                   "jwst_y"))
met = pd.read_csv(MET, encoding="utf-8-sig")
for _, r in met.iterrows():
    cibles.append((r["nom"], r["ra_deg_ep2026_5"], r["dec_deg_ep2026_5"],
                   0.026, "metallicite"))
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
print(f"Écran MAST : {len(cibles)} requêtes (28 Y + 7 métallicité + 1 "
      f"validation) ; déjà traitées : {len(deja)} ; à faire : {len(todo)}")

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
                    out.write(json.dumps({"cible": nom, "groupe": grp,
                                          "vide": True,
                                          "obs_collection": None}) + "\n")
            out.flush()
            print(f"  [{done}/{len(todo)}] {nom} : "
                  f"{'ERREUR' if isinstance(res, dict) else len(res)} lignes")

# ---- synthèse ----------------------------------------------------------------
rows = []
with open(JL, encoding="utf-8") as f:
    for line in f:
        try:
            d = json.loads(line)
            if not d.get("erreur") and not d.get("vide"):
                rows.append(d)
        except json.JSONDecodeError:
            pass
erreurs = []
with open(JL, encoding="utf-8") as f:
    for line in f:
        try:
            d = json.loads(line)
            if d.get("erreur"):
                erreurs.append((d["cible"], d["erreur"]))
        except json.JSONDecodeError:
            pass

df = pd.DataFrame(rows)
df.to_csv(OUT, index=False, encoding="utf-8-sig")
print(f"\nCSV : {OUT} ({len(df)} appariements)")
print("\nAppariements par mission :")
print(df["obs_collection"].fillna("?").value_counts().to_string())

val = df[df["groupe"] == "validation"]
jw_val = val[val["obs_collection"] == "JWST"]
print(f"\nValidation GO-2124 : {len(jw_val)} obs JWST sur "
      f"{len(jw_val['cible'].unique() if len(jw_val) else [])} cible "
      f"-> {'OK' if len(jw_val) >= 10 else 'A REVOIR'}")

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
    for coll in ("HST", "SPITZER_SHA", "SPITZER_BCD"):
        s2 = sub[sub["obs_collection"] == coll]
        if len(s2):
            print(f"   {coll} : {len(s2)} appariements ; cibles : "
                  f"{', '.join(sorted(s2['cible'].unique()))}")
if erreurs:
    print(f"\nATTENTION {len(erreurs)} erreurs réseau :", erreurs)
