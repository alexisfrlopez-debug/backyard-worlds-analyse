#!/usr/bin/env python3
"""Dump complet du draft d'édition du record v9 (lecture seule)."""
import json
import ssl
import urllib.request

tok = open("/home/z/my-project/upload/zenodo.txt", encoding="utf-8").read().strip()
CTX = ssl.create_default_context()


def get(url):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=90, context=CTX) as rep:
        return json.load(rep)


d = get("https://zenodo.org/api/records/25224683/draft")
with open("/home/z/my-project/data/zenodo_draft_v9.json", "w", encoding="utf-8") as f:
    json.dump(d, f, indent=1, ensure_ascii=False)
m = d.get("metadata", {})
print("champs metadata :", sorted(m.keys()))
print("version:", m.get("version"), "| license:", m.get("license"))
print("publication_date:", m.get("publication_date"), "| upload_type:", m.get("resource_type"))
print("creators:", m.get("creators"))
print("related_identifiers:", m.get("related_identifiers"))
print("rights/licences:", m.get("rights"))
print("files n =", len(d.get("files", [])))
print("status:", d.get("status"))
print("Dump complet -> data/zenodo_draft_v9.json")
