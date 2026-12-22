#!/usr/bin/env python3
"""Téléchargement en lot des fichiers parties depuis Google Drive
via le compte de service (identifiants jamais affichés)."""
import json
import sys

import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request as GRequest

SA_JSON = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
OUT_DIR = "/home/z/my-project/work/parts"

# file_id -> filename locale
FILES = {
    "1KXQlKOyW-To6DLRwwjHLsGcqq9iEupOh": "reponse_evaluation_externe.pdf",
    "1Gkxk9RQ1ouNQjlPLsJ0SdVeYMPZUYldq": "reponse_evaluation_2026-12-14_tour9.pdf",
    "16sIxcHW7xCwPRc83DZUZ8hDMwAS88lf0": "reponse_evaluation_2026-12-15_tour10.pdf",
    "1zW1FMYolJCWc9AVAx9f_wE14gWkbshc0": "reponse_evaluation_2026-12-15_tour11.pdf",
    "16i6VZMYglc647x2NGDwB26PYOmU2VhrI": "reponse_evaluation_2026-12-16_tour12.pdf",
    "1EqtPRTtD1m2oejTAQPQ0Q1KgWwJ39AzU": "reponse_evaluation_2026-12-16_tour13.pdf",
    "18uCFdgXs0iMrO7U60Vim7bA011iK7oao": "reponse_evaluation_2026-12-16_tour17.pdf",
    "1g85Vs6HIngZezkstodvspj4IcGNGODFn": "reponse_evaluation_2026-12-16_tour18.pdf",
    "1tFME9nU8rueDhDE-ryqLlM4iSvLUFYUA": "reponse_evaluation_2026-12-16_tour19.pdf",
    "1dErnGroy9dzAQvB8LEMvM1SftOoRIinZ": "reponse_evaluation_2026-12-16_tour20.pdf",
    "1_DN3Ch8lnCH_GhJWgwreKKjjbX6k7vda": "journal_empilements_science_gratuite_2026-12-16.pdf",
    "1kootJcri6qf4qUELRlxINR6EJAmMJZxt": "journal_suites_empilements_2026-12-16.pdf",
    "1Khgz9bRGCVCtib2PEUyS2eoLr_81JPJJ": "rapport_backyard_worlds_analyse.pdf",
    "1C7RgMLy6GD1fKTb2TG2FIE-cwzvLwfCd": "proposition_jwst_cycle7_brouillon.pdf",
    "1BE_QuoVKt4iU_PirrE-QMlSex_jT9rNn": "proposition_jwst_cycle7_en_draft.pdf",
    "1fsQ23c3pP5KXo2l7IUbcAsvD0HHl-Eq8": "demande_ddt_2027_top3_en.pdf",
    "1gNF7cGdsla9RJXZ09yc6eZzFG0DTQB4u": "plan_suivi_sol_metallicite_gnirs.pdf",
    "1VGV1XUGE70SUb1YQ3wjX6Tjwzs3HqtAg": "preparation_phase1_etc_apt_mast.pdf",
    "1l54m1dpefjcGiGAj254Xg-QuyEaB26XU": "courriel_byw_equipe_en.txt",
}


def main():
    creds = service_account.Credentials.from_service_account_file(
        SA_JSON, scopes=["https://www.googleapis.com/auth/drive"])
    creds.refresh(GRequest())
    token = creds.token  # jamais imprimé

    ok, errs = 0, []
    for fid, name in FILES.items():
        url = f"https://www.googleapis.com/drive/v3/files/{fid}?alt=media"
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=120)
        if r.status_code == 200 and len(r.content) > 0:
            with open(f"{OUT_DIR}/{name}", "wb") as fh:
                fh.write(r.content)
            ok += 1
            print(f"OK  {name} ({len(r.content)} octets)")
        else:
            errs.append(name)
            print(f"ERR {name} -> HTTP {r.status_code}")
    print(f"\n{ok} fichiers téléchargés, {len(errs)} erreurs")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
