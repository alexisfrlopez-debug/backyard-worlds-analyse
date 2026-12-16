#!/usr/bin/env python3
"""Sonde 4 — validation du cône CAOM sur des cibles FIXES JWST :
1) liste des cibles/positions du programme GO-2124 (NIRSpec G395H, 12 T/Y) ;
2) cône CAOM sur l'une d'elles : le service retourne-t-il ses obs JWST ?
"""
import json
import warnings

import requests

warnings.filterwarnings("ignore")
API = "https://mast.stsci.edu/api/v0/invoke"


def post(payload, timeout=150):
    r = requests.post(API, data={"request": json.dumps(payload)},
                      headers={"Content-Type": "application/x-www-form-urlencoded"},
                      timeout=timeout)
    r.raise_for_status()
    return r.json()


# 1) programme 2124 : cibles et positions (requête rapide par critères simples)
d = post({"service": "Mast.Caom.Filtered",
          "format": "json",
          "params": {"columns": "obs_id,obs_collection,instrument_name,"
                                "target_name,proposal_id,s_ra,s_dec,t_exptime",
                     "filters": [{"param_name": "obs_collection",
                                  "values": ["JWST"]},
                                 {"param_name": "proposal_id",
                                  "values": ["2124"]}]}})
print("statut :", d.get("status"))
rows = d.get("data", [])
print("obs JWST prog 2124 :", len(rows))
cibles = {}
for o in rows:
    cibles.setdefault((o.get("target_name"), o.get("s_ra"), o.get("s_dec")),
                      []).append(o)
for (tn, ra, dec), obs in sorted(cibles.items(), key=lambda x: str(x[0]))[:14]:
    print(f"  {str(tn):<34} ({ra:8.4f}, {dec:+8.4f})  {len(obs)} obs  "
          f"{sorted(set(o['instrument_name'] for o in obs))}")

# 2) cône sur la première cible
if rows:
    ra0, dec0 = rows[0]["s_ra"], rows[0]["s_dec"]
    tn = rows[0]["target_name"]
    print(f"\nCône CAOM 18\" sur {tn} ({ra0}, {dec0}) :")
    d2 = post({"service": "Mast.Caom.Cone", "format": "json",
               "params": {"ra": ra0, "dec": dec0, "radius": 0.005}})
    data = d2.get("data", [])
    from collections import Counter
    print("  statut :", d2.get("status"), "| lignes :", len(data))
    print("  par collection :", dict(Counter(o.get("obs_collection")
                                             for o in data)))
    jw = [o for o in data if o.get("obs_collection") == "JWST"]
    print("  JWST :", len(jw))
    for o in jw[:5]:
        print("   ", o.get("obs_id"), "|", o.get("instrument_name"),
              "| prog", o.get("proposal_id"), "|", o.get("target_name"))
