#!/usr/bin/env python3
"""Téléversement final du 25e tour (jetons jamais imprimés).

1. Via jeton relais (OAuth utilisateur — le SA n'a pas de quota) :
   - PUSHER-ZENODO-V25.zip dans 04-paquet-zenodo-v19 ;
   - zenodo_v25_metadata.json dans le même dossier.
2. Via compte de service (mise à jour sur place, fichiers existants) :
   - CITATION.cff v25 (04-paquet-zenodo-v19) ;
   - GUIDE_actions_humaines_1-clic.txt (racine + 05-guide-actions-humaines) ;
   - LISEZMOI-evaluation-projet.txt (racine + 01-dossier-evaluation).
Chaque écriture est vérifiée (taille + modifiedTime relues)."""
import json
import sys
import time

import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request as GRequest

SA_JSON = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
RELAIS = "/home/z/my-project/upload/oauth_token_relais.json"
POUSS = "/home/z/my-project/work/pousseur"
LOT = "/home/z/my-project/work/lot"
F04 = "1vTMl4ZLUy21kQqe1GpjunXGVf6uBM4bM"   # 04-paquet-zenodo-v19


def main():
    ok = True

    # ---------- 1) créations via jeton relais ----------
    conf = json.load(open(RELAIS))
    tr = requests.post(conf["token_uri"], data={
        "grant_type": "refresh_token", "refresh_token": conf["refresh_token"],
        "client_id": conf["client_id"], "client_secret": conf["client_secret"]},
        timeout=60)
    if tr.status_code != 200:
        print("ÉCHEC jeton relais :", tr.status_code)
        return 1
    hdr = {"Authorization": f"Bearer {tr.json()['access_token']}"}

    def multipart(path, folder, name):
        data = open(path, "rb").read()
        mime = ("application/zip" if path.endswith(".zip")
                else "application/json" if path.endswith(".json") else "text/plain")
        b = "sep314159boundary"
        meta = json.dumps({"name": name, "parents": [folder], "mimeType": mime})
        body = (f"--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}"
                f"\r\n--{b}\r\nContent-Type: {mime}\r\n\r\n").encode() + data + \
            f"\r\n--{b}--".encode()
        return requests.post(
            "https://www.googleapis.com/upload/drive/v3/files"
            "?uploadType=multipart&fields=id,size,name",
            headers={**hdr, "Content-Type": f"multipart/related; boundary={b}"},
            data=body, timeout=600)

    for path, name in [
        (f"{POUSS}/PUSHER-ZENODO-V25.zip", "PUSHER-ZENODO-V25.zip"),
        (f"{LOT}/zenodo_v25_metadata.json", "zenodo_v25_metadata.json"),
    ]:
        r = multipart(path, F04, name)
        if r.status_code == 200:
            j = r.json()
            coh = int(j.get("size", -1)) == len(open(path, "rb").read())
            ok &= coh
            print(f"[04] {name} : créé {j.get('size')} o "
                  f"{'OK' if coh else 'ÉCART'}")
        else:
            ok = False
            print(f"[04] {name} -> HTTP {r.status_code} : {r.text[:150]}")
        time.sleep(0.4)

    # ---------- 2) mises à jour sur place via SA ----------
    sa = service_account.Credentials.from_service_account_file(
        SA_JSON, scopes=["https://www.googleapis.com/auth/drive"])
    sa.refresh(GRequest())
    hsa = {"Authorization": f"Bearer {sa.token}"}

    def patch_media(fid, path, mime):
        data = open(path, "rb").read()
        return requests.patch(
            f"https://www.googleapis.com/upload/drive/v3/files/{fid}"
            f"?uploadType=media&fields=size,modifiedTime,name",
            headers={**hsa, "Content-Type": mime}, data=data, timeout=120)

    def verif(fid, path):
        g = requests.get(
            f"https://www.googleapis.com/drive/v3/files/{fid}?fields=size,modifiedTime",
            headers=hsa, timeout=60)
        gm = g.json()
        return int(gm.get("size", -1)) == len(open(path, "rb").read()), gm

    maj = [
        ("1_i_f9bKkgf9tRvxFElYgE87CB7pvGT1e", f"{LOT}/CITATION.cff", "text/plain",
         "CITATION.cff (04-paquet-zenodo)"),
        ("1UY6VPE13GnSk_YWR_Ziybe9aDsZ6QzmH", "/home/z/my-project/work/GUIDE_actions_humaines_1-clic.txt",
         "text/plain", "GUIDE (racine)"),
        ("1ByzuZ053p90d9eQ7wJQ7UpDruuzrS7uB", "/home/z/my-project/work/GUIDE_actions_humaines_1-clic.txt",
         "text/plain", "GUIDE (05-guide-actions-humaines)"),
        ("15bCjlBQcAzpUMYfl_s9SlrjCB0Xzgi6X", "/home/z/my-project/work/LISEZMOI-evaluation-projet-MAJ.txt",
         "text/plain", "LISEZMOI (racine)"),
        ("1pbhWfr9lBnMyY_9ulDeFPPT9LYhAdkIe", "/home/z/my-project/work/LISEZMOI-evaluation-projet-MAJ.txt",
         "text/plain", "LISEZMOI (01-dossier-evaluation)"),
    ]
    for fid, path, mime, label in maj:
        r = patch_media(fid, path, mime)
        ok &= r.status_code == 200
        match, gm = verif(fid, path)
        ok &= match
        print(f"[MAJ] {label} : HTTP {r.status_code}, {len(open(path, 'rb').read())} o "
              f"-> Drive {gm.get('size')} o {'OK' if match else 'ÉCART'} "
              f"— modifié {gm.get('modifiedTime')}")
        time.sleep(0.3)

    print("\nTÉLÉVERSEMENT FINAL :", "PASS" if ok else "ÉCHEC")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
