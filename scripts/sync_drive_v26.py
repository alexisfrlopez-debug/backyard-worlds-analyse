#!/usr/bin/env python3
"""Synchronisation Drive du 26e tour (identifiants jamais imprimés).

A. Dossier d'évaluation (1MCE3N…) et racine (IDs connus) :
   les 5 documents fusionnés passent à l'état v26 ;
   dépôt des livrables v26 : byw_soumission_v26.zip,
   byw_projet_complet_v26.zip, journal_corrections_v26.pdf,
   faits_canoniques_v26.json, qa_v26.txt, pack v26 (PDF + xlsx).
B. Dossier « 02-documents-correctes » : les copies individuelles des
   parties régénérées v26 (note rev21, propositions FR/EN, DDT, plan sol,
   préparation, rapport, croisement, demande de spectres, pack).
Chaque écriture est vérifiée (taille relue)."""
import json
import sys
import time

import requests
from google.auth.transport.requests import Request as GRequest
from google.oauth2 import service_account

SA_JSON = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
DL = "/home/z/my-project/download"
PARTS = "/home/z/my-project/work/parts"
FOLDER_EVAL = "1MCE3NveJAbHxy7AgHP5rGOISsxW-DF7T"
FOLDER_02 = "1gh2eyVtz7A9d9-uu13tu_6s7QTTtE6_k"

RACINE = {
    "1cObmJPzs0qIuzq5cVMNByQlDDMCBXj2L": "01_reponses_evaluations_journaux_execution.pdf",
    "1_z5ijgzKUmyGY4jV_WcMg3aXc5zm6AQy": "02_rapport_analyse_note_rnaas.pdf",
    "1Uo4uzDw2SOONF8ZLkZ1FL9Mi8e0dzWgt": "03_proposition_jwst_cycle7_fr_en.pdf",
    "1dnHyR23WKIgXau0TvP5B7y1__4l0Zazm": "04_demandes_temps_ddt_2027_plan_sol.pdf",
    "1K4KCRXtVON2P1s9ou7j8XW63IpXY8YHw": "05_preparation_phase1_coordination.pdf",
}

MIME = {"pdf": "application/pdf", "txt": "text/plain",
        "json": "application/json", "zip": "application/zip",
        "xlsx": "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"}


def mime_of(name):
    return MIME.get(name.rsplit(".", 1)[-1], "application/octet-stream")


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


def verif(fid, path):
    g = requests.get(
        f"https://www.googleapis.com/drive/v3/files/{fid}"
        f"?fields=size,modifiedTime,name", headers=hdr, timeout=60)
    gm = g.json()
    loc = len(open(path, "rb").read())
    return int(gm.get("size", -1)) == loc, gm, loc


def id_map(folder):
    r = requests.get(
        "https://www.googleapis.com/drive/v3/files", headers=hdr,
        params={"q": f"'{folder}' in parents and trashed = false",
                "fields": "files(id,name)", "pageSize": 200}, timeout=60)
    return {f["name"]: f["id"] for f in r.json().get("files", [])}


eval_ids = id_map(FOLDER_EVAL)
ids02 = id_map(FOLDER_02)

# ------------------------------------------------ A1 : 5 documents fusionnés
print("== A1 : les cinq documents fusionnés → v26 ==")
for fid, name in RACINE.items():
    path = f"{DL}/{name}"
    r, n = patch_media(fid, path)
    m, gm, loc = verif(fid, path)
    ok &= r.status_code == 200 and m
    print(f"[racine] {name} : HTTP {r.status_code}, {n} o — "
          f"{'cohérent' if m else 'ÉCART'} (modifié {gm.get('modifiedTime', '')[:16]})")
    # copie du dossier d'évaluation si fichier distinct
    fid2 = eval_ids.get(name)
    if fid2 and fid2 != fid:
        r2, n2 = patch_media(fid2, path)
        m2, gm2, _ = verif(fid2, path)
        ok &= r2.status_code == 200 and m2
        print(f"[éval ] {name} : HTTP {r2.status_code}, {n2} o — "
              f"{'cohérent' if m2 else 'ÉCART'}")

# ------------------------------------- A2 : livrables v26 (nouveaux / maj)
print("\n== A2 : livrables v26 dans le dossier d'évaluation ==")
LIVRAISON = [
    ("byw_soumission_v26.zip", f"{DL}/byw_soumission_v26.zip"),
    ("byw_projet_complet_v26.zip", f"{DL}/byw_projet_complet_v26.zip"),
    ("journal_corrections_v26.pdf", f"{DL}/journal_corrections_v26.pdf"),
    ("faits_canoniques_v26.json", f"{DL}/faits_canoniques_v26.json"),
    ("qa_v26.txt", f"{DL}/qa_v26.txt"),
    ("pack_evaluation_projet.pdf", f"{DL}/pack_evaluation_projet.pdf"),
    ("pack_evaluation_indicateurs.xlsx",
     f"{DL}/pack_evaluation_indicateurs.xlsx"),
]
for name, path in LIVRAISON:
    fid = eval_ids.get(name)
    if fid:
        r, n = patch_media(fid, path)
        m, gm, loc = verif(fid, path)
        ok &= r.status_code == 200 and m
        print(f"[maj  ] {name} : HTTP {r.status_code}, {n} o — "
              f"{'cohérent' if m else 'ÉCART'}")
    else:
        meta = {"name": name, "parents": [FOLDER_EVAL]}
        r = requests.post(
            "https://www.googleapis.com/upload/drive/v3/files"
            "?uploadType=multipart&fields=id,name,size",
            headers=hdr,
            files={"metadata": (None, json.dumps(meta), "application/json"),
                   "file": (name, open(path, "rb"), mime_of(name))},
            timeout=600)
        j = r.json()
        ok &= r.status_code == 200
        print(f"[créé ] {name} : HTTP {r.status_code} — "
              f"{j.get('size', '?')} o")
        time.sleep(1)

# -------------------------------------- B : dossier 02-documents-correctes
print("\n== B : 02-documents-correctes → parties v26 ==")
for name, path in [
        ("draft_note_rnaas_gaia_dr4_en_rev21.pdf",
         f"{DL}/draft_note_rnaas_gaia_dr4_en_rev21.pdf"),
        ("proposition_jwst_cycle7_brouillon.pdf",
         f"{DL}/proposition_jwst_cycle7_brouillon.pdf"),
        ("proposition_jwst_cycle7_en_draft.pdf",
         f"{DL}/proposition_jwst_cycle7_en_draft.pdf"),
        ("demande_ddt_2027_top3_en.pdf", f"{DL}/demande_ddt_2027_top3_en.pdf"),
        ("plan_suivi_sol_metallicite_gnirs.pdf",
         f"{DL}/plan_suivi_sol_metallicite_gnirs.pdf"),
        ("preparation_phase1_etc_apt_mast.pdf",
         f"{DL}/preparation_phase1_etc_apt_mast.pdf"),
        ("rapport_backyard_worlds_analyse.pdf",
         f"{DL}/rapport_backyard_worlds_analyse.pdf"),
        ("rapport_croisement_spherex.pdf",
         f"{DL}/rapport_croisement_spherex.pdf"),
        ("demande_spectres_t8_t9_rouges.pdf",
         f"{DL}/demande_spectres_t8_t9_rouges.pdf"),
        ("pack_evaluation_projet.pdf", f"{DL}/pack_evaluation_projet.pdf")]:
    fid = ids02.get(name)
    if not fid:
        print(f"[absent] {name} : pas de copie dans 02 — ignoré")
        continue
    r, n = patch_media(fid, path)
    m, gm, loc = verif(fid, path)
    ok &= r.status_code == 200 and m
    print(f"[02   ] {name} : HTTP {r.status_code}, {n} o — "
          f"{'cohérent' if m else 'ÉCART'}")

print("\nSYNC DRIVE v26 :", "PASS" if ok else "ÉCHEC")
sys.exit(0 if ok else 1)
