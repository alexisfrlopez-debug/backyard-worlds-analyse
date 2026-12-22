#!/usr/bin/env python3
"""Création des 15 copies individuelles via le jeton relais (OAuth utilisateur)
après suppression des coquilles vides créées par le compte de service.
Les jetons ne sont jamais imprimés."""
import json
import sys
import time

import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request as GRequest

SA_JSON = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
RELAIS = "/home/z/my-project/upload/oauth_token_relais.json"
FOLDER_02 = "1gh2eyVtz7A9d9-uu13tu_6s7QTTtE6_k"
PARTS = "/home/z/my-project/work/parts"

# identifiants des 15 coquilles vides (créées à l'instant par le SA)
VIDES = [
    "11lnVPnsBcuBmGNPiSfsMrpdeMpW6v-TH", "1IfmoNjAq22He0zzUg98ueIRYHwIdFhwF",
    "1FJ_g9JhLDMR4GS1OsORtTkU1zfNIL64T", "1-w47zsF92wE7Wr5K3_2MxHP_Qy_2A_LC",
    "1bGgQGRZoYduTbyVmy1ZHd9gd15jLHxe8", "1vIyeJUskOqCtkl_WYAZ0IgDDrs121xh6",
    "1eVVNx6t4ekl171TeJleWnQ01eney_3an", "1Cld_3ZtZ0Rm_Bszax_igh8y8i1lH7Etv",
    "1ANNiS2bhpmmaNibPSgfke8K-nkdp-anJ", "13PP-4RPyJDT3nE3ZaF9uPgV21TsolUaa",
    "afFv5Ro_Fkf1Tr4aK-etbxLza9ZuT_W", "15LT318CuZIU-iNMfuhUoToAqUO9tTQ3l",
    "1DIBpeBZ6pAoxi6nNne2FdgOGC7VJhIjS", "1DhdJemYXPtkFIJCLESliVWI2fzUp9bai",
    "1OIzxB_muf0e8qZ0MeCdfPcIyQFLjlkVz",
]

FICHIERS = [
    "reponse_evaluation_externe.pdf",
    "reponse_evaluation_2026-12-14_tour9.pdf",
    "reponse_evaluation_2026-12-15_tour10.pdf",
    "reponse_evaluation_2026-12-15_tour11.pdf",
    "reponse_evaluation_2026-12-16_tour12.pdf",
    "reponse_evaluation_2026-12-16_tour13.pdf",
    "reponse_evaluation_2026-12-16_tour20.pdf",
    "journal_empilements_science_gratuite_2026-12-16.pdf",
    "journal_suites_empilements_2026-12-16.pdf",
    "rapport_run_spherex_termine.pdf",
    "rapport_empilement_spherex.pdf",
    "rapport_croisement_spherex.pdf",
    "pack_evaluation_projet.pdf",
    "demande_spectres_t8_t9_rouges.pdf",
    "courriel_byw_equipe_en.txt",
]

MIME = {"pdf": "application/pdf", "txt": "text/plain"}


def main():
    # 1) suppression des coquilles vides par le SA (il en est propriétaire)
    sa = service_account.Credentials.from_service_account_file(
        SA_JSON, scopes=["https://www.googleapis.com/auth/drive"])
    sa.refresh(GRequest())
    hsa = {"Authorization": f"Bearer {sa.token}"}
    for fid in VIDES:
        r = requests.delete(
            f"https://www.googleapis.com/drive/v3/files/{fid}", headers=hsa, timeout=60)
        print(f"[purge] {fid[:12]}… HTTP {r.status_code}")
        time.sleep(0.2)

    # 2) jeton relais (OAuth utilisateur) — jamais imprimé
    conf = json.load(open(RELAIS))
    tr = requests.post(
        conf["token_uri"],
        data={"grant_type": "refresh_token",
              "refresh_token": conf["refresh_token"],
              "client_id": conf["client_id"],
              "client_secret": conf["client_secret"]},
        timeout=60)
    if tr.status_code != 200:
        print("ÉCHEC jeton relais :", tr.status_code)
        return 1
    tok = tr.json()["access_token"]
    hdr = {"Authorization": f"Bearer {tok}"}

    # 3) création multipart (métadonnées + contenu) en tant qu'utilisateur
    ok = True
    for name in FICHIERS:
        path = f"{PARTS}/{name}"
        data = open(path, "rb").read()
        mime = MIME.get(name.rsplit(".", 1)[-1], "application/octet-stream")
        b = "sep314159boundary"
        meta = json.dumps({"name": name, "parents": [FOLDER_02], "mimeType": mime})
        body = (
            f"--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}"
            f"\r\n--{b}\r\nContent-Type: {mime}\r\n\r\n"
        ).encode() + data + f"\r\n--{b}--".encode()
        r = requests.post(
            "https://www.googleapis.com/upload/drive/v3/files"
            "?uploadType=multipart&fields=id,size,name",
            headers={**hdr, "Content-Type": f"multipart/related; boundary={b}"},
            data=body, timeout=300)
        if r.status_code == 200:
            j = r.json()
            coh = int(j.get("size", -1)) == len(data)
            ok &= coh
            print(f"[02] {name} : créé {len(data)} o -> Drive {j.get('size')} o "
                  f"{'OK' if coh else 'ÉCART'}")
        else:
            ok = False
            print(f"[02] {name} -> HTTP {r.status_code} : {r.text[:150]}")
        time.sleep(0.3)

    print("\nCRÉATION RELAIS :", "PASS" if ok else "ÉCHEC")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
