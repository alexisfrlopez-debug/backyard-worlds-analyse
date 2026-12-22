#!/usr/bin/env python3
"""Téléversement des 5 documents fusionnés mis à jour + LISEZMOI sur Drive
(remplacement sur place, identifiants jamais affichés).

Étape 1 : les 5 PDF dans « Livrables 19e tour/01-dossier-evaluation » ;
Étape 2 : le LISEZMOI-evaluation-projet.txt (copie du dossier + copie racine).
Chaque envoi est vérifié (relève de la taille + modifiedTime)."""
import sys
import time

import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request as GRequest

SA_JSON = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
DL = "/home/z/my-project/download"
LISEZMOI = "/home/z/my-project/work/LISEZMOI-evaluation-projet-MAJ.txt"

UPLOADS = [
    # (file_id Drive, chemin local, mime)
    ("1WfgLa1BYnHOnJq4AzQVmKsQD1vt0ST_G",
     f"{DL}/01_reponses_evaluations_journaux_execution.pdf", "application/pdf",
     "01_reponses_evaluations_journaux_execution.pdf"),
    ("1uHsvV8n-cC__nVSjQ5tvwjYkIgI3fp6a",
     f"{DL}/02_rapport_analyse_note_rnaas.pdf", "application/pdf",
     "02_rapport_analyse_note_rnaas.pdf"),
    ("19YQeqyt5JaU1TS5wCj1YGGhAl8Q_HiHW",
     f"{DL}/03_proposition_jwst_cycle7_fr_en.pdf", "application/pdf",
     "03_proposition_jwst_cycle7_fr_en.pdf"),
    ("1Oqn3TugDpEP5-zHHiJdtfxXcgfX1fliI",
     f"{DL}/04_demandes_temps_ddt_2027_plan_sol.pdf", "application/pdf",
     "04_demandes_temps_ddt_2027_plan_sol.pdf"),
    ("11dzO5x9m8Da6tgdH-_58SkU1G68O83EP",
     f"{DL}/05_preparation_phase1_coordination.pdf", "application/pdf",
     "05_preparation_phase1_coordination.pdf"),
    ("1pbhWfr9lBnMyY_9ulDeFPPT9LYhAdkIe",
     LISEZMOI, "text/plain", "LISEZMOI-evaluation-projet.txt (dossier éval.)"),
    ("15bCjlBQcAzpUMYfl_s9SlrjCB0Xzgi6X",
     LISEZMOI, "text/plain", "LISEZMOI-evaluation-projet.txt (racine)"),
]


def main():
    creds = service_account.Credentials.from_service_account_file(
        SA_JSON, scopes=["https://www.googleapis.com/auth/drive"])
    creds.refresh(GRequest())
    token = creds.token  # jamais imprimé
    hdr = {"Authorization": f"Bearer {token}"}

    ok = True
    for fid, path, mime, label in UPLOADS:
        with open(path, "rb") as fh:
            data = fh.read()
        size = len(data)
        url = (f"https://www.googleapis.com/upload/drive/v3/files/{fid}"
               f"?uploadType=media&fields=size,modifiedTime,name")
        r = requests.patch(url, headers={**hdr, "Content-Type": mime},
                           data=data, timeout=300)
        if r.status_code == 200:
            meta = r.json()
            # vérification : relire la métadonnée du fichier
            g = requests.get(
                f"https://www.googleapis.com/drive/v3/files/{fid}"
                f"?fields=size,modifiedTime,name", headers=hdr, timeout=60)
            gm = g.json()
            match = int(gm.get("size", -1)) == size
            print(f"OK  {label} : {size} octets envoyés, "
                  f"Drive={gm.get('size')} octets, modifié {gm.get('modifiedTime')} "
                  f"{'(cohérent)' if match else '(TAILLE INCOHÉRENTE)'}")
            ok = ok and match
        else:
            ok = False
            print(f"ERR {label} -> HTTP {r.status_code} : {r.text[:200]}")
        time.sleep(0.4)

    print("\nTÉLÉVERSEMENT :", "PASS" if ok else "ÉCHEC")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
