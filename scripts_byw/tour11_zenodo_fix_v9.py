#!/usr/bin/env python3
"""Correction Zenodo #1 (v2) — complète et publie l'édition du record v9.

Variante qui marche : PUT {\"metadata\": ...} sans relations/doi/files
(champs gérés par le serveur).
"""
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
            return exc.code, exc.read().decode()[:600]
    except Exception as exc:
        return "EXC", str(exc)[:300]


code, draft = call(f"{BASE}/draft")
if code != 200:
    sys.exit(f"brouillon introuvable : HTTP {code}")

meta = {k: v for k, v in draft["metadata"].items() if k not in ("relations", "doi")}
meta["version"] = "9.0"
meta["license"] = {"id": "cc-by-4.0"}
meta["keywords"] = ["brown dwarfs", "Gaia DR4", "Backyard Worlds", "JWST",
                    "citizen science"]
meta["related_identifiers"] = [
    {"identifier": "10.48550/arXiv.2604.01323", "relation": "isSupplementTo",
     "scheme": "doi"},
    {"identifier": "10.3847/1538-4357/adb39f", "relation": "cites",
     "scheme": "doi"},
    {"identifier": "10.5281/zenodo.25227977", "relation": "isPreviousVersionOf",
     "scheme": "doi"},
]
code, resp = call(f"{BASE}/draft", "PUT", {"metadata": meta})
print("PUT draft ->", code)
if code not in (200, 201):
    print(json.dumps(resp, ensure_ascii=False)[:500])
    sys.exit("échec du PUT — rien de publié")
m = resp["metadata"]
print("  version:", m.get("version"), "| license:", m.get("license"))
print("  related:", [(r.get("relation"), r.get("identifier"))
                     for r in m.get("related_identifiers", [])])
print("  keywords:", m.get("keywords"))

code, resp = call(f"{BASE}/draft/actions/publish", "POST")
print("publish ->", code)
if code not in (200, 202):
    print(json.dumps(resp, ensure_ascii=False)[:500])
    sys.exit("échec de la publication — brouillon intact")

code, rec = call(BASE)
print("vérification ->", code)
m = rec["metadata"]
print("  version:", m.get("version"), "| license:", m.get("license"))
print("  related:", [(r.get("relation"), r.get("identifier"))
                    for r in m.get("related_identifiers", [])])
print("  files:", [(f.get("key"), f.get("checksum")) for f in rec.get("files", [])])
print("  doi:", rec.get("doi"), "| id:", rec.get("id"),
      "| conceptdoi:", rec.get("conceptdoi"))
