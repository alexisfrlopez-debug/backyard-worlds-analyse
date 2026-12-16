#!/usr/bin/env python3
"""Récupère l'UltraCoolSheet (version Zenodo la plus récente) dans data/ucs/.

Interroge l'API Zenodo : part du dépôt 4169085, passe par son conceptrecid pour
trouver la version la plus récente, puis télécharge les CSV Main et Binaries.
"""
import json
import os
import urllib.request

ROOT = "/home/z/my-project"
DEST = f"{ROOT}/data/ucs"
BASE = "4169085"
os.makedirs(DEST, exist_ok=True)


def get_json(url):
    with urllib.request.urlopen(url, timeout=60) as rep:
        return json.load(rep)


rec = get_json(f"https://zenodo.org/api/records/{BASE}")
concept = rec.get("conceptrecid", BASE)
print("conceptrecid :", concept)

latest_id, latest = BASE, rec
try:
    latest = get_json(f"https://zenodo.org/api/records/{concept}")
    latest_id = str(latest["id"])
except Exception as exc:  # pas de version plus récente accessible
    print("repli sur le dépôt de base :", exc)
print("version retenue :", latest_id, "|", latest["metadata"].get("publication_date"),
      "|", latest["metadata"]["title"][:90])

files = {f["key"]: f["links"]["self"] for f in latest.get("files", [])}
print("fichiers disponibles :", list(files))

wanted = [k for k in files if "main" in k.lower()] + \
         [k for k in files if "binar" in k.lower()]
for key in wanted:
    dest = os.path.join(DEST, key.replace(" ", "_"))
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        print("déjà présent :", dest)
        continue
    with urllib.request.urlopen(files[key], timeout=300) as rep:
        blob = rep.read()
    with open(dest, "wb") as fh:
        fh.write(blob)
    print(f"téléchargé : {dest} ({len(blob) / 1e6:.1f} Mo)")

# Métadonnées utiles pour la traçabilité
with open(f"{DEST}/source.json", "w", encoding="utf-8") as fh:
    json.dump({"zenodo_id": latest_id,
               "publication_date": latest["metadata"].get("publication_date"),
               "title": latest["metadata"]["title"],
               "doi": latest.get("doi")}, fh, indent=2)
print("OK")
