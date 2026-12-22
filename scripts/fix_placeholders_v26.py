#!/usr/bin/env python3
"""Répare les trois fichiers v26 créés vides : dépose le contenu réel par
patch média (service account d'abord, OAuth en repli), vérifie la taille.
"""
import json
import os
import sys

import requests
from google.auth.transport.requests import Request as GRequest
from google.oauth2 import service_account

ROOT = "/home/z/my-project"
DL = os.path.join(ROOT, "download")
KIT = os.path.join(ROOT, "work", "pousseur_v26")
SA_JSON = os.path.join(ROOT, "upload", "physichong-4b3b7222b48c.json")
OA = json.load(open(os.path.join(ROOT, "upload", "1-oauth_token_relais.json")))

FILES = [
    ("1Qu4CRT33kv-btQEnpE2vMAtjROYD-J57", os.path.join(DL, "byw_projet_complet_v26.zip")),
    ("1Y01wRiFtD2QQhvLzfDavwJwr_XD96OL0", os.path.join(KIT, "backyard_worlds_analyse_tour26.zip")),
    ("1om89BoSsxiBoGJPGcy3aax2nGrqzUviG", os.path.join(KIT, "PUSHER-ZENODO-V26.zip")),
]

creds = service_account.Credentials.from_service_account_file(
    SA_JSON, scopes=["https://www.googleapis.com/auth/drive"])
creds.refresh(GRequest())
hdr_sa = {"Authorization": f"Bearer {creds.token}"}
r = requests.post(OA["token_uri"], data={
    "client_id": OA["client_id"], "client_secret": OA["client_secret"],
    "refresh_token": OA["refresh_token"], "grant_type": "refresh_token"}, timeout=60)
hdr_oa = {"Authorization": f"Bearer {r.json()['access_token']}"}


def patch(hdr, fid, path):
    with open(path, "rb") as fh:
        rr = requests.patch(
            f"https://www.googleapis.com/upload/drive/v3/files/{fid}"
            f"?uploadType=media&fields=size,name",
            headers={**hdr, "Content-Type": "application/zip"},
            data=fh, timeout=2400)
    return rr


ok = True
for fid, path in FILES:
    size = os.path.getsize(path)
    rr = patch(hdr_sa, fid, path)
    who = "SA"
    if rr.status_code != 200:
        rr = patch(hdr_oa, fid, path)
        who = "OAuth"
    g = requests.get(f"https://www.googleapis.com/drive/v3/files/{fid}?fields=size,modifiedTime",
                     headers=hdr_oa, timeout=60).json()
    drv = int(g.get("size", -1))
    good = rr.status_code == 200 and drv == size
    ok &= good
    print(f"[{who:5s}] {os.path.basename(path)} : HTTP {rr.status_code} — "
          f"Drive {drv:,} / local {size:,} o — {'cohérent' if good else 'ÉCART'} "
          f"({g.get('modifiedTime','')[:19]})")

print("RÉPARATION :", "PASS" if ok else "ÉCHEC")
sys.exit(0 if ok else 1)
