#!/usr/bin/env python3
"""Inventaire Drive v26 : dossiers dédiés du projet, état des 5 documents
d'évaluation, dossier 02-documents-correctes. Identifiants jamais imprimés
(seuls noms/tailles/date le sont)."""
import sys

import requests
from google.auth.transport.requests import Request as GRequest
from google.oauth2 import service_account

SA_JSON = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
FOLDER_EVAL = "1MCE3NveJAbHxy7AgHP5rGOISsxW-DF7T"
FOLDER_02 = "1gh2eyVtz7A9d9-uu13tu_6s7QTTtE6_k"

creds = service_account.Credentials.from_service_account_file(
    SA_JSON, scopes=["https://www.googleapis.com/auth/drive"])
creds.refresh(GRequest())
hdr = {"Authorization": f"Bearer {creds.token}"}


def inv(folder_id, label):
    r = requests.get(
        "https://www.googleapis.com/drive/v3/files", headers=hdr,
        params={"q": f"'{folder_id}' in parents and trashed = false",
                "fields": "files(id,name,size,modifiedTime)",
                "pageSize": 100}, timeout=60)
    files = r.json().get("files", [])
    print(f"== {label} ({len(files)} fichiers) ==")
    for f in sorted(files, key=lambda x: x["name"]):
        print(f"   {f['name']} — {int(f.get('size', 0)):,} o "
              f"(modifié {f.get('modifiedTime', '?')[:10]})")
    return files


a = inv(FOLDER_EVAL, "dossier évaluation (1MCE3N…)")
print()
b = inv(FOLDER_02, "02-documents-correctes (1gh2eyV…)")
print()
# les 5 documents fusionnés (racine) : état des IDs connus
RACINE = {"1cObmJPzs0qIuzq5cVMNByQlDDMCBXj2L": "01",
          "1_z5ijgzKUmyGY4jV_WcMg3aXc5zm6AQy": "02",
          "1Uo4uzDw2SOONF8ZLkZ1FL9Mi8e0dzWgt": "03",
          "1dnHyR23WKIgXau0TvP5B7y1__4l0Zazm": "04",
          "1K4KCRXtVON2P1s9ou7j8XW63IpXY8YHw": "05"}
print("== 5 documents fusionnés (IDs de la racine du dossier projet) ==")
for fid, label in RACINE.items():
    g = requests.get(
        f"https://www.googleapis.com/drive/v3/files/{fid}",
        params={"fields": "name,size,modifiedTime,parents,trashed"},
        headers=hdr, timeout=60)
    if g.status_code != 200:
        print(f"   {label} : HTTP {g.status_code}")
        continue
    j = g.json()
    print(f"   {label} : {j.get('name')} — {int(j.get('size', 0)):,} o "
          f"(modifié {j.get('modifiedTime', '?')[:10]}, "
          f"corbeille={'oui' if j.get('trashed') else 'non'})")
