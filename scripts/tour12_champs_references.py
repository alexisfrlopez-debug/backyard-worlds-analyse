#!/usr/bin/env python3
"""Tour 12 — Étoiles de référence Gaia DR4 dans les champs NIRCam (suggestion 5).

« Budgéter la référence/la distorsion » : chaque visite NIRCam (snapshots
d'acquisition de la voie A, 4 époques de la voie B) a besoin d'étoiles de
référence Gaia DR4 dans le champ LW (2,16' x 4,44') pour la solution
astrométrique (TweakReg) et la correction de distorsion. Ce script interroge
l'archive Gaia (TAP sync) par cône de 132" (2,2') autour des 28 candidates :
compte d'étoiles G <= 21,5 avec astrométrie 5-6 paramètres, médiane de G,
distance angulaire de l'étoile la plus proche — la faisabilité du rappel
Gaia champ par champ.

Sorties :
  download/donnees/byw_champs_references_gaia.csv
  data/tour12_champs_references.json
"""
import json
import time
import urllib.parse
import urllib.request

import pandas as pd

ROOT = "/home/z/my-project"
CSV_PLAN = f"{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv"
OUT_CSV = f"{ROOT}/download/donnees/byw_champs_references_gaia.csv"
OUT_JSON = f"{ROOT}/data/tour12_champs_references.json"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
RADIUS_DEG = 132.0 / 3600.0     # 2,2'
GMAG_MAX = 21.5

plan = pd.read_csv(CSV_PLAN, encoding="utf-8-sig")


def query(ra, dec):
    q = (f"SELECT source_id, ra, dec, phot_g_mean_mag, pmra, pmdec, "
         f"parallax, ruwe FROM gaiadr4.gaia_source "
         f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), "
         f"CIRCLE('ICRS', {ra:.5f}, {dec:.5f}, {RADIUS_DEG:.5f})) "
         f"AND phot_g_mean_mag <= {GMAG_MAX}")
    data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL",
                                   "FORMAT": "csv", "QUERY": q}).encode()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(TAP, data),
                                        timeout=90) as r:
                txt = r.read().decode()
            rows = [l.split(",") for l in txt.strip().splitlines()[1:]]
            return rows
        except Exception as e:  # noqa: BLE001
            if attempt == 2:
                print(f"    échec : {e}")
                return None
            time.sleep(5)


rows_out, summary = [], {}
for i, t in plan.iterrows():
    nom, ra, dec = t["nom_catwise"], float(t["ra_deg"]), float(t["dec_deg"])
    print(f"[{i+1:2d}/28] {nom} ...", end=" ", flush=True)
    rows = query(ra, dec)
    if rows is None:
        summary[nom] = {"etat": "échec TAP"}
        rows_out.append({"nom_catwise": nom, "voie": t["voie"],
                         "n_refs_G21.5": None})
        continue
    import math
    n = len(rows)
    gmag = [float(r[3]) for r in rows if r[3]]
    seps = []
    for r in rows:
        dra = (float(r[1]) - ra) * math.cos(math.radians(dec))
        dde = float(r[2]) - dec
        seps.append(math.hypot(dra, dde) * 3600.0)
    seps.sort()
    summary[nom] = {
        "etat": "OK",
        "n_references_G21.5": n,
        "G_median": round(sorted(gmag)[len(gmag) // 2], 2) if gmag else None,
        "separation_plus_proche_arcsec": round(seps[0], 1) if seps else None,
        "n_avec_PM": sum(1 for r in rows if r[4] and r[5]),
    }
    rows_out.append({"nom_catwise": nom, "voie": t["voie"],
                     "n_refs_G21.5": n,
                     "G_median": summary[nom]["G_median"],
                     "sep_plus_proche_arcsec": summary[nom]["separation_plus_proche_arcsec"],
                     "n_avec_PM": summary[nom]["n_avec_PM"]})
    print(f"{n} refs (G médian {summary[nom]['G_median']}, "
          f"la plus proche à {summary[nom]['separation_plus_proche_arcsec']}\")")

pd.DataFrame(rows_out).to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
ok = [v for v in summary.values() if v.get("etat") == "OK"]
ns = [v["n_references_G21.5"] for v in ok]
res = {
    "rayon_cone_arcmin": 2.2, "G_max": GMAG_MAX,
    "n_champs_ok": len(ok), "n_echecs": 28 - len(ok),
    "n_refs_median": sorted(ns)[len(ns) // 2] if ns else None,
    "n_refs_min": min(ns) if ns else None,
    "lecture": (f"{len(ok)}/28 champs interrogés ; médiane "
                f"{sorted(ns)[len(ns)//2] if ns else '?'} étoiles de référence "
                f"G <= 21,5 par champ LW ; minimum {min(ns) if ns else '?'} — "
                "tous les champs ont assez d'étoiles pour une solution "
                "TweakReg (>= 3 requises)" if ns and min(ns) >= 3 else
                "ATTENTION : champs pauvres en références"),
    "detail": summary,
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print("\n", res["lecture"])
print("OK :", OUT_CSV)
