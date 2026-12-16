#!/usr/bin/env python3
"""Tour 8 — sonde un seul champ MAST passé en argument (CAOM cone)."""
import json
import sys
import time

import requests

API = "https://mast.stsci.edu/api/v0/invoke"

# (nom, ra_deg, dec_deg)
CHAMPS = {
    "J065229.89": (103.1245, -59.9583),
    "J181011.19": (272.5466, 65.7219),
    "J182341.71": (275.9238, 63.2903),
}


def cone(ra, dec, radius=0.005, timeout=280, retries=3):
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
            print(f"   tentative {i + 1} échouée : {type(e).__name__}: {e}",
                  flush=True)
            time.sleep(8)
    return None


key = sys.argv[1]
ra, dec = CHAMPS[key]
print(f"=== {key} (cone 18\", centre {ra}, {dec}) ===", flush=True)
res = cone(ra, dec)
if res is None:
    print("   -> toujours en erreur — à passer au portail")
else:
    jwst = [o for o in res if o.get("obs_collection") == "JWST"]
    autres = {}
    for o in res:
        c = o.get("obs_collection")
        if c and c != "JWST":
            autres[c] = autres.get(c, 0) + 1
    print(f"   {len(res)} appariement(s) toutes missions ; "
          f"JWST : {len(jwst)} ; autres : {autres if autres else 'aucun'}")
    for o in jwst:
        print("   !! JWST :", o.get("obs_id"), o.get("instrument_name"),
              o.get("proposal_id"))
    if not jwst:
        print("   -> PROPRE : aucun doublon JWST")
