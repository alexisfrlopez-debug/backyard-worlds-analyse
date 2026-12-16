#!/usr/bin/env python3
"""Tour 8 — retente les 3 champs MAST restés « en attente » au tour 6 :
J065229.89-595729.9, J181011.19+654319.0, J182341.71+631525.0.

Même méthode que suivi9_mast_ecran.py (CAOM Mast.Caom.Cone, cône 18" sur
la position catalogue pour les Y). Imprime le verdict par champ
(obs JWST = doublon potentiel, sinon propre) et **écrit la trace durable**
`data/mast_pending_t8.json` (date, requête, verdict par champ) pour
l'exactitude du « 34/35 criblés, 2 champs re-requêtés » du dossier DDT.
"""
import datetime
import json
import time

import requests

API = "https://mast.stsci.edu/api/v0/invoke"
OUT_JSON = "/home/z/my-project/data/mast_pending_t8.json"

# (nom, ra_deg, dec_deg) — positions catalogue (époque CatWISE 2015,40)
CHAMPS = [
    ("J065229.89-595729.9", 103.1245, -59.9583),
    ("J181011.19+654319.0", 272.5466, 65.7219),
    ("J182341.71+631525.0", 275.9238, 63.2903),
]


def cone(ra, dec, radius=0.005, timeout=280, retries=2):
    payload = json.dumps({"service": "Mast.Caom.Cone", "format": "json",
                          "params": {"ra": ra, "dec": dec,
                                     "radius": radius}})
    for i in range(retries):
        try:
            r = requests.post(API, data={"request": payload},
                              headers={"Content-Type":
                                       "application/x-www-form-urlencoded"},
                              timeout=timeout)
            r.raise_for_status()
            d = r.json()
            if d.get("status") != "COMPLETE":
                raise RuntimeError(d.get("msg", "?"))
            return d.get("data", [])
        except Exception as e:  # noqa: BLE001
            print(f"   tentative {i + 1} échouée : {type(e).__name__}: {e}")
            time.sleep(8)
    return None


trace = {"date": datetime.datetime.now(datetime.timezone.utc).isoformat(),
         "api": "Mast.Caom.Cone", "radius_deg": 0.005,
         "epoch_positions": "CatWISE 2015.40", "champs": {}}

for nom, ra, dec in CHAMPS:
    print(f"\n=== {nom} (cone 18\", centre {ra}, {dec}) ===", flush=True)
    res = cone(ra, dec)
    if res is None:
        print("   -> toujours en erreur réseau — à passer au portail", flush=True)
        trace["champs"][nom] = {"verdict": "TIMEOUT", "note":
                               "requete >280 s x2 — a passer au portail MAST"}
        continue
    jwst = [o for o in res if o.get("obs_collection") == "JWST"]
    autres = {}
    for o in res:
        c = o.get("obs_collection")
        if c and c != "JWST":
            autres[c] = autres.get(c, 0) + 1
    print(f"   {len(res)} appariement(s) toutes missions ; "
          f"JWST : {len(jwst)} ; autres : {autres if autres else 'aucun'}",
          flush=True)
    for o in jwst:
        print("   !! JWST :", o.get("obs_id"), o.get("instrument_name"),
              o.get("proposal_id"), flush=True)
    if not jwst:
        print("   -> PROPRE : aucun doublon JWST", flush=True)
    trace["champs"][nom] = {
        "matches_total": len(res), "jwst": len(jwst), "autres": autres,
        "jwst_obs_ids": [o.get("obs_id") for o in jwst],
        "verdict": "DOUBLON JWST" if jwst else "PROPRE",
    }

with open(OUT_JSON, "w") as f:
    json.dump(trace, f, indent=2, ensure_ascii=False)
print(f"\nTrace écrite : {OUT_JSON}", flush=True)
