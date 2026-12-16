#!/usr/bin/env python3
"""Tour 15 — Veille VizieR CfA (Q2/DR1/Dominguez-Tagle/SPHEREx) + Zenodo."""
import json
import urllib.parse
import urllib.request

import warnings
warnings.filterwarnings("ignore")

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/data/tour15_veille_catalogues.json"
RESULTS = {"date": "2026-12-16", "tour": 15}
UA = {"User-Agent": "byw-analyse/15 (mailto:alexis.fr.lopez@gmail.com)"}


def fetch(url, data=None, timeout=30):
    h = dict(UA)
    try:
        req = urllib.request.Request(url, data=data, headers=h,
                                     method="POST" if data is not None else "GET")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.getcode(), r.read()
    except urllib.error.HTTPError as e:
        return e.code, getattr(e, "read", lambda: b"")()
    except Exception as e:                        # noqa: BLE001
        return 0, f"{type(e).__name__}: {e}".encode()


print("[A] VizieR CfA — veille")
try:
    from astroquery.vizier import Vizier
    v = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=50, timeout=90)
    viz_new = {}
    for req in ["Dominguez-Tagle", "Euclid Q2", "Euclid DR1 Foundation",
                "Euclid deep field ultracool", "SPHEREx DR1",
                "Euclid DR1", "ultracool dwarf spectroscopy"]:
        res = v.find_catalogs(req, include_obsolete=True)
        viz_new[req] = {k: (c.description or "").replace("\n", " ")[:110]
                        for k, c in list(res.items())[:15]}
        print(f"  '{req}' : {len(res)} catalogue(s)")
        for k, d in list(viz_new[req].items())[:10]:
            print(f"     {k}  |  {d[:92]}")
    RESULTS["vizier_cfa"] = viz_new
except Exception as e:                            # noqa: BLE001
    RESULTS["vizier_cfa"] = {"erreur": str(e)[:300]}
    print("  VizieR CfA échec :", str(e)[:200])

print("\n[B] Zenodo — veille (requêtes corrigées)")
zen = {}
for q, key in [('+"Dominguez-Tagle"', "dominguez_tagle"),
               ('+"Euclid DR1" +"ultracool"', "euclid_dr1_ucd"),
               ('+"Euclid DR1" +spectroscopic', "euclid_dr1_spec"),
               ('+"SPHEREx DR1" +ultracool', "spherex_dr1_ucd"),
               ('+Euclid +"quick data release"', "euclid_q2"),
               ('+Euclid +Q2 +catalog', "euclid_q2_cat")]:
    st, body = fetch(f"https://zenodo.org/api/records?q={urllib.parse.quote(q)}"
                     "&size=5", timeout=30)
    hits = []
    if st == 200:
        try:
            for h in json.loads(body)["hits"]["hits"]:
                md = h["metadata"]
                hits.append({"doi": h.get("doi"),
                             "titre": md.get("title", "?")[:100],
                             "publie": md.get("publication_date")})
        except Exception as e:                    # noqa: BLE001
            hits = [{"erreur": str(e)[:120]}]
    zen[key] = {"status": st, "hits": hits}
    print(f"  '{q}' : status {st}, {len(hits)} résultat(s)")
    for hit in hits[:4]:
        print(f"     {hit}")
RESULTS["zenodo"] = zen

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(RESULTS, f, indent=1, ensure_ascii=False)
print("\nOK ->", OUT)
