#!/usr/bin/env python3
"""Synchronisation Drive de fin de 25e tour (identifiants jamais imprimés).

A. Dossier « Livrables 19e tour/02-documents-correctes » :
   - note RNAAS remplacée par la révision 21 (contenu + renommage) ;
   - 15 copies individuelles manquantes créées (miroir complet des parties
     fusionnées dans les documents 1-5).
B. Racine du dossier projet : les 5 documents fusionnés mis à jour vers
   l'état du 25e tour (remplacement sur place).
Chaque écriture est vérifiée (taille + modifiedTime relues)."""
import sys
import time

import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request as GRequest

SA_JSON = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
PARTS = "/home/z/my-project/work/parts"
DL = "/home/z/my-project/download"

FOLDER_02 = "1gh2eyVtz7A9d9-uu13tu_6s7QTTtE6_k"   # 02-documents-correctes (série 21:37)
NOTE_RNAAS_ID = "1aPL_NeI-YwNcMHaA_f6Dy6jwmc-ovnv6"  # copie ancienne révision

# Parties des documents fusionnées absentes du dossier 02 (chemin local, nom Drive)
AJOUTS = [
    ("reponse_evaluation_externe.pdf", "reponse_evaluation_externe.pdf"),
    ("reponse_evaluation_2026-12-14_tour9.pdf", "reponse_evaluation_2026-12-14_tour9.pdf"),
    ("reponse_evaluation_2026-12-15_tour10.pdf", "reponse_evaluation_2026-12-15_tour10.pdf"),
    ("reponse_evaluation_2026-12-15_tour11.pdf", "reponse_evaluation_2026-12-15_tour11.pdf"),
    ("reponse_evaluation_2026-12-16_tour12.pdf", "reponse_evaluation_2026-12-16_tour12.pdf"),
    ("reponse_evaluation_2026-12-16_tour13.pdf", "reponse_evaluation_2026-12-16_tour13.pdf"),
    ("reponse_evaluation_2026-12-16_tour20.pdf", "reponse_evaluation_2026-12-16_tour20.pdf"),
    ("journal_empilements_science_gratuite_2026-12-16.pdf",
     "journal_empilements_science_gratuite_2026-12-16.pdf"),
    ("journal_suites_empilements_2026-12-16.pdf",
     "journal_suites_empilements_2026-12-16.pdf"),
    ("rapport_run_spherex_termine.pdf", "rapport_run_spherex_termine.pdf"),
    ("rapport_empilement_spherex.pdf", "rapport_empilement_spherex.pdf"),
    ("rapport_croisement_spherex.pdf", "rapport_croisement_spherex.pdf"),
    ("pack_evaluation_projet.pdf", "pack_evaluation_projet.pdf"),
    ("demande_spectres_t8_t9_rouges.pdf", "demande_spectres_t8_t9_rouges.pdf"),
    ("courriel_byw_equipe_en.txt", "courriel_byw_equipe_en.txt"),
]

# Les 5 documents fusionnés à la racine (lien d'origine de l'utilisateur)
RACINE = [
    ("1cObmJPzs0qIuzq5cVMNByQlDDMCBXj2L", f"{DL}/01_reponses_evaluations_journaux_execution.pdf"),
    ("1_z5ijgzKUmyGY4jV_WcMg3aXc5zm6AQy", f"{DL}/02_rapport_analyse_note_rnaas.pdf"),
    ("1Uo4uzDw2SOONF8ZLkZ1FL9Mi8e0dzWgt", f"{DL}/03_proposition_jwst_cycle7_fr_en.pdf"),
    ("1dnHyR23WKIgXau0TvP5B7y1__4l0Zazm", f"{DL}/04_demandes_temps_ddt_2027_plan_sol.pdf"),
    ("1K4KCRXtVON2P1s9ou7j8XW63IpXY8YHw", f"{DL}/05_preparation_phase1_coordination.pdf"),
]

MIME = {
    "pdf": "application/pdf",
    "txt": "text/plain",
}


def mime_of(name):
    return MIME.get(name.rsplit(".", 1)[-1], "application/octet-stream")


def main():
    creds = service_account.Credentials.from_service_account_file(
        SA_JSON, scopes=["https://www.googleapis.com/auth/drive"])
    creds.refresh(GRequest())
    hdr = {"Authorization": f"Bearer {creds.token}"}
    ok = True

    def patch_media(fid, path):
        data = open(path, "rb").read()
        r = requests.patch(
            f"https://www.googleapis.com/upload/drive/v3/files/{fid}"
            f"?uploadType=media&fields=size,modifiedTime,name",
            headers={**hdr, "Content-Type": mime_of(path.split("/")[-1])},
            data=data, timeout=300)
        return r, len(data)

    def patch_name(fid, name):
        return requests.patch(
            f"https://www.googleapis.com/drive/v3/files/{fid}?fields=id,name",
            headers={**hdr, "Content-Type": "application/json"},
            json={"name": name}, timeout=60)

    def verif(fid, path):
        g = requests.get(
            f"https://www.googleapis.com/drive/v3/files/{fid}"
            f"?fields=size,modifiedTime,name", headers=hdr, timeout=60)
        gm = g.json()
        loc = len(open(path, "rb").read())
        return int(gm.get("size", -1)) == loc, gm, loc

    # ---------- A1 : note RNAAS rev. 21 (contenu + renommage) ----------
    rev21 = f"{PARTS}/draft_note_rnaas_gaia_dr4_en_rev21.pdf"
    r, n = patch_media(NOTE_RNAAS_ID, rev21)
    ok &= r.status_code == 200
    print(f"[note RNAAS] contenu HTTP {r.status_code} ({n} octets)")
    r2 = patch_name(NOTE_RNAAS_ID, "draft_note_rnaas_gaia_dr4_en_rev21.pdf")
    ok &= r2.status_code == 200
    print(f"[note RNAAS] renommage HTTP {r2.status_code} -> {r2.json().get('name')}")
    match, gm, loc = verif(NOTE_RNAAS_ID, rev21)
    ok &= match
    print(f"[note RNAAS] vérif : Drive={gm.get('size')} o / local={loc} o "
          f"{'(cohérent)' if match else '(ÉCART)'} — modifié {gm.get('modifiedTime')}")

    # ---------- A2 : inventaire du dossier 02 ----------
    r = requests.get(
        "https://www.googleapis.com/drive/v3/files",
        headers=hdr,
        params={"q": f"'{FOLDER_02}' in parents and trashed = false",
                "fields": "files(id,name,size)", "pageSize": 100},
        timeout=60)
    existing = {f["name"]: f["id"] for f in r.json().get("files", [])}
    print(f"[dossier 02] inventaire initial : {len(existing)} fichiers")

    # ---------- A3 : création / mise à jour des 15 copies ----------
    for local, drive_name in AJOUTS:
        path = f"{PARTS}/{local}"
        data = open(path, "rb").read()
        if drive_name in existing:
            fid = existing[drive_name]
            r, n = patch_media(fid, path)
            action = "mis à jour"
        else:
            meta = requests.post(
                "https://www.googleapis.com/drive/v3/files",
                headers={**hdr, "Content-Type": "application/json"},
                json={"name": drive_name, "parents": [FOLDER_02],
                      "mimeType": mime_of(drive_name)},
                timeout=60)
            fid = meta.json()["id"]
            r, n = patch_media(fid, path)
            action = "créé"
        ok &= r.status_code == 200
        match, gm, loc = verif(fid, path)
        ok &= match
        print(f"[02] {drive_name} {action} : {loc} o -> Drive {gm.get('size')} o "
              f"{'OK' if match else 'ÉCART'}")
        time.sleep(0.3)

    # ---------- B : les 5 fusionnés à la racine ----------
    for fid, path in RACINE:
        r, n = patch_media(fid, path)
        ok &= r.status_code == 200
        match, gm, loc = verif(fid, path)
        ok &= match
        print(f"[racine] {path.split('/')[-1]} : {loc} o -> Drive {gm.get('size')} o "
              f"{'OK' if match else 'ÉCART'} — modifié {gm.get('modifiedTime')}")
        time.sleep(0.3)

    print("\nSYNCHRONISATION :", "PASS" if ok else "ÉCHEC")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
