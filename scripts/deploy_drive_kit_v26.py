#!/usr/bin/env python3
"""Déploiement Drive du kit v26 (pousseur Zenodo + archives + guides).

Créations (jeton OAuth utilisateur — le SA n'a pas de quota) :
  - byw_projet_complet_v26.zip (42 Mo, resumable) → dossier d'évaluation ;
  - PUSHER-ZENODO-V26.zip (25 Mo, resumable) → dossier 04-paquet-zenodo-v19 ;
  - backyard_worlds_analyse_tour26.zip (25 Mo) → dossier d'évaluation.
Mises à jour (service account, patch média, tailles vérifiées) :
  - GUIDE_actions_humaines_1-clic.txt (2 copies) → version 26e tour ;
  - LISEZMOI-evaluation-projet.txt (2 copies) → bloc MAJ 26e tour ;
  - REPRISE_PROJET.md (copies du dossier d'évaluation) → restampé 26e tour.
Corbeille : test_v26.tmp (résidu de test du dossier d'évaluation).
"""
import json
import os
import sys
import time

import requests
from google.auth.transport.requests import Request as GRequest
from google.oauth2 import service_account

ROOT = "/home/z/my-project"
DL = os.path.join(ROOT, "download")
KIT = os.path.join(ROOT, "work", "pousseur_v26")
SA_JSON = os.path.join(ROOT, "upload", "physichong-4b3b7222b48c.json")
OA = json.load(open(os.path.join(ROOT, "upload", "1-oauth_token_relais.json")))

FOLDER_EVAL = "1MCE3NveJAbHxy7AgHP5rGOISsxW-DF7T"
FOLDER_PUSH = "1vTMl4ZLUy21kQqe1GpjunXGVf6uBM4bM"  # 04-paquet-zenodo-v19

MIME = {"pdf": "application/pdf", "txt": "text/plain", "json": "application/json",
        "zip": "application/zip", "md": "text/markdown", "cff": "text/plain",
        "sh": "text/x-shellscript", "bat": "text/plain"}

ok = True

# --- jeton OAuth utilisateur (créations)
r = requests.post(OA["token_uri"], data={
    "client_id": OA["client_id"], "client_secret": OA["client_secret"],
    "refresh_token": OA["refresh_token"], "grant_type": "refresh_token"}, timeout=60)
assert r.status_code == 200, f"jeton OAuth : HTTP {r.status_code}"
hdr_oa = {"Authorization": f"Bearer {r.json()['access_token']}"}
print("jeton OAuth utilisateur obtenu (créations possibles)")

# --- service account (mises à jour)
creds = service_account.Credentials.from_service_account_file(
    SA_JSON, scopes=["https://www.googleapis.com/auth/drive"])
creds.refresh(GRequest())
hdr_sa = {"Authorization": f"Bearer {creds.token}"}
print("jeton service account obtenu (mises à jour possibles)")


def mime_of(name):
    return MIME.get(name.rsplit(".", 1)[-1], "application/octet-stream")


def list_folder(hdr, folder):
    r = requests.get("https://www.googleapis.com/drive/v3/files", headers=hdr,
                     params={"q": f"'{folder}' in parents and trashed = false",
                             "fields": "files(id,name,size)", "pageSize": 200}, timeout=60)
    return {f["name"]: f["id"] for f in r.json().get("files", [])}


def create_resumable(name, path, folder):
    meta = {"name": name, "parents": [folder]}
    r = requests.post("https://www.googleapis.com/drive/v3/files?uploadType=resumable",
                      headers=hdr_oa, json=meta, timeout=120)
    assert r.status_code == 200, f"{r.status_code} {r.text[:200]}"
    loc = r.headers["Location"]
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        r2 = requests.put(loc, headers={**hdr_oa, "Content-Length": str(size)},
                          data=fh, timeout=3600)
    return r2.status_code, size


def patch_media(fid, path):
    data = open(path, "rb").read()
    r = requests.patch(
        f"https://www.googleapis.com/upload/drive/v3/files/{fid}"
        f"?uploadType=media&fields=size,name",
        headers={**hdr_sa, "Content-Type": mime_of(path.split("/")[-1])},
        data=data, timeout=300)
    return r, len(data)


def verif(fid, path):
    g = requests.get(f"https://www.googleapis.com/drive/v3/files/{fid}"
                     f"?fields=size,modifiedTime", headers=hdr_sa, timeout=60)
    gm = g.json()
    loc = os.path.getsize(path)
    return int(gm.get("size", -1)) == loc, gm.get("modifiedTime", "")[:16], loc


eval_ids = list_folder(hdr_oa, FOLDER_EVAL)
push_ids = list_folder(hdr_oa, FOLDER_PUSH)

# ============================== A. créations ================================
print("\n== A : créations (OAuth utilisateur) ==")
CREATIONS = [
    ("byw_projet_complet_v26.zip", os.path.join(DL, "byw_projet_complet_v26.zip"), FOLDER_EVAL),
    ("backyard_worlds_analyse_tour26.zip",
     os.path.join(KIT, "backyard_worlds_analyse_tour26.zip"), FOLDER_EVAL),
    ("PUSHER-ZENODO-V26.zip", os.path.join(KIT, "PUSHER-ZENODO-V26.zip"), FOLDER_PUSH),
]
created = {}
for name, path, folder in CREATIONS:
    existing = (eval_ids if folder == FOLDER_EVAL else push_ids).get(name)
    if existing:
        print(f"[déjà présent] {name} — id {existing} (mise à jour SA)")
        created[name] = existing
        continue
    try:
        code, size = create_resumable(name, path, folder)
        ok &= code in (200, 201)
        print(f"[créé ] {name} : HTTP {code} — {size:,} o")
        time.sleep(1)
    except Exception as e:  # noqa: BLE001
        ok = False
        print(f"[échec] {name} : {e}")

# tailles relues
inv = list_folder(hdr_oa, FOLDER_EVAL)
inv2 = list_folder(hdr_oa, FOLDER_PUSH)
for name, path, folder in CREATIONS:
    ids_map = inv if folder == FOLDER_EVAL else inv2
    fid = ids_map.get(name) or created.get(name)
    if not fid:
        ok = False
        print(f"[vérif] {name} : ABSENT du Drive — ÉCHEC")
        continue
    m, mt, loc = verif(fid, path)
    ok &= m
    print(f"[vérif] {name} : Drive {mt} — {'cohérent' if m else 'ÉCART'} ({loc:,} o)")

# ============================== B. mises à jour =============================
print("\n== B : mises à jour guides / LISEZMOI / REPRISE (SA) ==")
GUIDE_IDS = ["1UY6VPE13GnSk_YWR_Ziybe9aDsZ6QzmH",   # dossier évaluation
             "1ByzuZ053p90d9eQ7wJQ7UpDruuzrS7uB"]   # 05-guide-actions-humaines
LIS_IDS = ["15bCjlBQcAzpUMYfl_s9SlrjCB0Xzgi6X",    # dossier évaluation
           "1pbhWfr9lBnMyY_9ulDeFPPT9LYhAdkIe"]    # dossier parent du projet
MAJ = [("GUIDE_actions_humaines_1-clic.txt",
         os.path.join(KIT, "GUIDE_actions_humaines_1-clic.txt"), GUIDE_IDS),
        ("LISEZMOI-evaluation-projet.txt",
         os.path.join(KIT, "LISEZMOI-evaluation-projet.txt"), LIS_IDS)]
for name, path, ids in MAJ:
    for fid in ids:
        r, n = patch_media(fid, path)
        m, mt, loc = verif(fid, path)
        ok &= r.status_code == 200 and m
        print(f"[maj  ] {name} ({fid[:10]}…) : HTTP {r.status_code}, {n:,} o — "
              f"{'cohérent' if m else 'ÉCART'} ({mt})")

# REPRISE : copies du dossier d'évaluation (par nom)
rep_path = os.path.join(KIT, "REPRISE_PROJET.md")
rep_ids = [(n, i) for n, i in eval_ids.items() if n == "REPRISE_PROJET.md"]
if rep_ids:
    for n, fid in rep_ids:
        r, nb = patch_media(fid, rep_path)
        m, mt, loc = verif(fid, rep_path)
        ok &= r.status_code == 200 and m
        print(f"[maj  ] REPRISE_PROJET.md ({fid[:10]}…) : HTTP {r.status_code}, "
              f"{nb:,} o — {'cohérent' if m else 'ÉCART'}")
else:
    print("[info ] pas de copie REPRISE_PROJET.md au dossier d'évaluation — ignoré")

# ============================== C. corbeille ================================
print("\n== C : corbeille du résidu test_v26.tmp ==")
r = requests.get("https://www.googleapis.com/drive/v3/files", headers=hdr_sa,
                 params={"q": "name = 'test_v26.tmp'", "fields": "files(id,name,parents)",
                         "pageSize": 10}, timeout=60)
for f in r.json().get("files", []):
    if f.get("parents") and FOLDER_EVAL in f["parents"]:
        d = requests.patch(f"https://www.googleapis.com/drive/v3/files/{f['id']}",
                           headers=hdr_sa, json={"trashed": True}, timeout=60)
        print(f"[corbeille] test_v26.tmp ({f['id']}) : HTTP {d.status_code}")
        ok &= d.status_code == 200

print("\nDÉPLOIEMENT DRIVE v26 :", "PASS" if ok else "ÉCHEC")
sys.exit(0 if ok else 1)
