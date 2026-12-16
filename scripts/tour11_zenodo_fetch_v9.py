#!/usr/bin/env python3
"""Fetch le record v9 publié complet (pour base de métadonnées)."""
import json
import ssl
import urllib.request

tok = open("/home/z/my-project/upload/zenodo.txt", encoding="utf-8").read().strip()
CTX = ssl.create_default_context()


def get(url, use_token=True):
    headers = {"Authorization": f"Bearer {tok}"} if use_token else {}
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=90, context=CTX) as rep:
        return json.load(rep)


r = get("https://zenodo.org/api/records/25224683")
with open("/home/z/my-project/data/zenodo_record_v9_publie.json", "w", encoding="utf-8") as f:
    json.dump(r, f, indent=1, ensure_ascii=False)
m = r["metadata"]
print("champs publiés :", sorted(m.keys()))
print("keywords:", m.get("keywords"))
print("license:", m.get("license"))
print("version:", m.get("version"))
print("related:", m.get("related_identifiers"))
print("rights:", m.get("rights"))
print("description (début):", str(m.get("description"))[:200])
