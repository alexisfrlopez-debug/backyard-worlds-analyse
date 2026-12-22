#!/usr/bin/env python3
"""Télécharge des fichiers Drive via le compte de service (jeton jamais imprimé).

Usage: python3 dl_drive.py <file_id> <chemin_sortie> [<file_id2> <chemin2> ...]
"""
import sys

import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request as GRequest

SA_JSON = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"


def main():
    creds = service_account.Credentials.from_service_account_file(
        SA_JSON, scopes=["https://www.googleapis.com/auth/drive"])
    creds.refresh(GRequest())
    hdr = {"Authorization": f"Bearer {creds.token}"}
    ok = True
    for i in range(1, len(sys.argv), 2):
        fid, out = sys.argv[i], sys.argv[i + 1]
        r = requests.get(
            f"https://www.googleapis.com/drive/v3/files/{fid}?alt=media",
            headers=hdr, timeout=120)
        if r.status_code == 200:
            with open(out, "wb") as fh:
                fh.write(r.content)
            print(f"OK  {out.split('/')[-1]} : {len(r.content)} octets")
        else:
            ok = False
            print(f"ERR {fid} -> HTTP {r.status_code} : {r.text[:150]}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
