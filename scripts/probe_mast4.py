#!/usr/bin/env python3
"""Sonde 2 : où sont les positions JWST de TRAPPIST-1 dans CAOM ?
a) cône CAOM brut (service Mast.Caom.Cone, prouvé fonctionnel) ;
b) requête par target_name des obs JWST de TRAPPIST-1 + séparations.
"""
import json
import math
import warnings

import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.mast import Observations
import requests

warnings.filterwarnings("ignore")
RA0, DEC0 = 231.71273, -5.04137
API = "https://mast.stsci.edu/api/v0/invoke"


def sep(ra, dec):
    dra = (ra - RA0) * math.cos(math.radians((dec + DEC0) / 2))
    return math.hypot(dra, dec - DEC0) * 3600


print("a) Cône CAOM brut 30\" sur TRAPPIST-1 :")
payload = json.dumps({"service": "Mast.Caom.Cone", "format": "json",
                      "params": {"ra": RA0, "dec": DEC0, "radius": 0.00833}})
r = requests.post(API, data={"request": payload}, timeout=120)
d = r.json()
compte = {}
for o in d.get("data", []):
    c = o.get("obs_collection", "?")
    compte[c] = compte.get(c, 0) + 1
print("   statut :", d.get("status"), "| par collection :", compte)
jw = [o for o in d.get("data", []) if o.get("obs_collection") == "JWST"]
for o in jw[:5]:
    print(f"   JWST: {o.get('obs_id')} {o.get('instrument_name')} "
          f"s_ra={o.get('s_ra')} s_dec={o.get('s_dec')} "
          f"sep={sep(o.get('s_ra'), o.get('s_dec')):.1f}\"")

print("\nb) JWST par target_name='TRAPPIST-1' :")
t = Observations.query_criteria(target_name="TRAPPIST-1",
                                 obs_collection="JWST")
print("   lignes :", len(t))
seps = []
for r2 in t.iterrows():
    seps.append(sep(float(r2["s_ra"]), float(r2["s_dec"])))
if seps:
    seps.sort()
    print(f"   séparations catalogue->obs : min {seps[0]:.1f}\" ; "
          f"médiane {seps[len(seps) // 2]:.1f}\" ; max {seps[-1]:.1f}\"")
    print(f"   nb <= 30\" : {sum(s <= 30 for s in seps)} / {len(seps)}")
    print("   ex:", t["obs_id"][0], t["instrument_name"][0],
          t["target_name"][0])
