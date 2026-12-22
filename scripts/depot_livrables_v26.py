#!/usr/bin/env python3
"""Dépôt des livrables v26 dans le dossier d'évaluation Drive.

Le service account peut mettre à jour des fichiers existants mais pas en
créer (aucun quota de stockage) : la création des nouveaux fichiers passe
par le jeton OAuth du compte utilisateur (upload/oauth_token_relais.json,
jamais imprimé). Petit/moyen fichier : multipart ; gros zip : session
resumable."""
import json
import sys
import time

import requests

DL = "/home/z/my-project/download"
FOLDER_EVAL = "1MCE3NveJAbHxy7AgHP5rGOISsxW-DF7T"
OA = json.load(open("/home/z/my-project/upload/oauth_token_relais.json"))

MIME = {"pdf": "application/pdf", "txt": "text/plain",
        "json": "application/json", "zip": "application/zip",
        "xlsx": "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"}


def mime_of(name):
    return MIME.get(name.rsplit(".", 1)[-1], "application/octet-stream")


r = requests.post(OA["token_uri"], data={
    "client_id": OA["client_id"], "client_secret": OA["client_secret"],
    "refresh_token": OA["refresh_token"], "grant_type": "refresh_token",
}, timeout=60)
assert r.status_code == 200, f"jeton OAuth : HTTP {r.status_code}"
tok = r.json()["access_token"]
hdr = {"Authorization": f"Bearer {tok}"}
print("jeton OAuth utilisateur obtenu (créations possibles)")


def create_multipart(name, path):
    data = open(path, "rb").read()
    meta = {"name": name, "parents": [FOLDER_EVAL]}
    r = requests.post(
        "https://www.googleapis.com/upload/drive/v3/files"
        "?uploadType=multipart&fields=id,name,size",
        headers=hdr,
        files={"metadata": (None, json.dumps(meta), "application/json"),
               "file": (name, data, mime_of(name))}, timeout=600)
    return r


def create_resumable(name, path):
    meta = {"name": name, "parents": [FOLDER_EVAL]}
    r = requests.post(
        "https://www.googleapis.com/drive/v3/files?uploadType=resumable",
        headers=hdr, json=meta, timeout=60)
    assert r.status_code == 200, r.text[:200]
    loc = r.headers["Location"]
    size = len(open(path, "rb").read())
    with open(path, "rb") as fh:
        r2 = requests.put(loc, headers={**hdr,
                                        "Content-Length": str(size)},
                           data=fh, timeout=1800)
    return r2, size


# inventaire : ne pas recréer ce qui existe (sera patché par le SA ensuite)
inv = requests.get(
    "https://www.googleapis.com/drive/v3/files", headers=hdr,
    params={"q": f"'{FOLDER_EVAL}' in parents and trashed = false",
            "fields": "files(id,name)", "pageSize": 200}, timeout=60)
existing = {f["name"] for f in inv.json().get("files", [])}

NEW = [
    ("journal_corrections_v26.pdf", "multipart"),
    ("faits_canoniques_v26.json", "multipart"),
    ("qa_v26.txt", "multipart"),
    ("byw_soumission_v26.zip", "multipart"),
    ("byw_projet_complet_v26.zip", "resumable"),
]
ok = True
for name, mode in NEW:
    if name in existing:
        print(f"[déjà présent] {name} — mise à jour via SA requise")
        continue
    path = f"{DL}/{name}"
    try:
        if mode == "multipart":
            r = create_multipart(name, path)
            j = r.json()
            ok &= r.status_code == 200
            print(f"[créé ] {name} : HTTP {r.status_code} — "
                  f"{j.get('size', '?')} o (multipart)")
        else:
            r, size = create_resumable(name, path)
            ok &= r.status_code in (200, 201)
            print(f"[créé ] {name} : HTTP {r.status_code} — "
                  f"{size:,} o (resumable)")
    except Exception as e:  # noqa: BLE001
        ok = False
        print(f"[échec] {name} : {e}")
    time.sleep(1)

# vérification finale des tailles
inv2 = requests.get(
    "https://www.googleapis.com/drive/v3/files", headers=hdr,
    params={"q": f"'{FOLDER_EVAL}' in parents and trashed = false",
            "fields": "files(id,name,size)", "pageSize": 200}, timeout=60)
sizes = {f["name"]: int(f.get("size", 0)) for f in inv2.json().get("files", [])}
import os  # noqa: E402
for name, _ in NEW:
    loc = os.path.getsize(f"{DL}/{name}")
    dr = sizes.get(name, 0)
    ok &= dr == loc
    print(f"[vérif] {name} : Drive {dr:,} o / local {loc:,} o — "
          f"{'cohérent' if dr == loc else 'ÉCART'}")

print("DÉPÔT LIVRABLES v26 :", "PASS" if ok else "ÉCHEC")
sys.exit(0 if ok else 1)
