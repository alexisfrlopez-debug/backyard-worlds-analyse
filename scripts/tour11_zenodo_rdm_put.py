#!/usr/bin/env python3
"""Essai format natif RDM pour l'édition du record v9 (draft = bac à sable)."""
import json
import ssl
import sys
import urllib.error
import urllib.request

tok = open("/home/z/my-project/upload/zenodo.txt", encoding="utf-8").read().strip()
CTX = ssl.create_default_context()
HDR = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
BASE = "https://zenodo.org/api/records/25224683"


def call(url, method="GET", payload=None, timeout=90):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=HDR, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as rep:
            return rep.status, json.load(rep)
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, json.load(exc)
        except Exception:
            return exc.code, exc.read().decode()[:800]
    except Exception as exc:
        return "EXC", str(exc)[:300]


code, draft = call(f"{BASE}/draft")
print("GET draft:", code)
if code != 200:
    sys.exit("pas de draft")

rel = [
    {"identifier": "10.48550/arXiv.2604.01323", "scheme": "doi",
     "relation_type": "is-supplement-to"},
    {"identifier": "10.3847/1538-4357/adb39f", "scheme": "doi",
     "relation_type": "cites"},
    {"identifier": "10.5281/zenodo.25227977", "scheme": "doi",
     "relation_type": "is-previous-version-of"},
]
meta = {
    "title": "Backyard Worlds: Planet 9 — analyse des données publiques (tour 9)",
    "publication_date": "2026-12-15",
    "description": ("<p>Analyse secondaire du catalogue Schneider et al. 2026 "
                    "(3 006 candidates naines L/T a mouvement confirme) : nettoyage, "
                    "validation, hierarchisation, recoupement Gaia DR4 (120 parallaxes "
                    "significatives, deux regimes de distance), plan d'observation JWST "
                    "Cycle 7 / DDT 2027, note RNAAS. Scripts Python, CSV, figures et "
                    "PDF.</p><p>Corrections du 9e tour : reference Burgasser corrigee "
                    "(ApJ 982, 79), audit bibliographique, decalage AB-Vega W2 +3,34, "
                    "recalibration conditionnelle, intervalle credible du rendement Y, "
                    "3e epoque NIRCam en baseline.</p>"),
    "creators": [{"person_or_org": {"type": "personal",
                                    "family_name": "Lopez",
                                    "given_name": "Alexis"},
                  "affiliations": [{"name": "Independent analysis"}]}],
    "resource_type": {"id": "dataset"},
    "access_right": "open",
    "access": {"record": "public", "files": "public"},
    "version": "9.0",
    "license": {"id": "cc-by-4.0"},
    "keywords": ["brown dwarfs", "Gaia DR4", "Backyard Worlds", "JWST",
                 "citizen science"],
    "related_identifiers": rel,
}
code, resp = call(f"{BASE}/draft", "PUT", {"metadata": meta})
print("PUT draft (RDM natif) ->", code)
if code not in (200, 201):
    print(json.dumps(resp, ensure_ascii=False)[:700])
    sys.exit("échec PUT")
m = resp.get("metadata", {})
print("  version:", m.get("version"), "| license:", m.get("license"))
print("  keywords:", m.get("keywords"))
print("  resource_type:", m.get("resource_type"))
print("  creators:", json.dumps(m.get("creators"), ensure_ascii=False)[:200])
print("  related_identifiers:", json.dumps(m.get("related_identifiers"),
                                           ensure_ascii=False)[:400])

# état du draft rechargé
code, d2 = call(f"{BASE}/draft")
print("re-GET draft:", code)
m2 = d2.get("metadata", {})
print("  version:", m2.get("version"), "| license:", m2.get("license"),
      "| keywords:", m2.get("keywords"))
print("  related:", json.dumps(m2.get("related_identifiers"),
                               ensure_ascii=False)[:400])
print("  files:", len(d2.get("files", [])))
