#!/usr/bin/env python3
"""Tour 13 — Sync Google Drive : dossier d'évaluation + dossier parent.

Met à jour les documents touchés par le 13ᵉ tour (rapport § 10.10 + J192402,
plan sol RUWE 1,04, phase I biais W2, note RNAAS J192402, réponse tour 9),
ajoute le journal reponse_evaluation_2026-12-16_tour13.pdf, restampe le
LISEZMOI et REPRISE_PROJET.md, met à jour les figures 1 et 4 (graduation
T9,5), scripts_byw.zip et ajoute l'archive backyard_worlds_analyse_tour13.zip.
"""
import os
import sys

sys.path.insert(0, '/home/z/my-project/scripts')
import drive_sync as ds  # noqa: E402

ROOT = '/home/z/my-project'
REPO = f'{ROOT}/work/repo'
FOLDER_PDF = '1DxCfVRALvVF2QHldZjKhPKKn9gVONusC'
FOLDER_PARENT = '1MCE3NveJAbHxy7AgHP5rGOISsxW-DF7T'

conf = ds.load_conf()
token = ds.refresh_access(conf)[0]
print('jeton OAuth obtenu')
pdf_remote = ds.list_folder(token, FOLDER_PDF)
parent_remote = ds.list_folder(token, FOLDER_PARENT)
remote_pdf = {name: f['id'] for name, f in pdf_remote.items()}
remote_parent = {name: f['id'] for name, f in parent_remote.items()}


def sync(folder_remote, folder_id, name, local_path, label):
    rid = folder_remote.get(name)
    if not os.path.exists(local_path):
        print(f'ABSENT : {name}')
        return
    size_local = os.path.getsize(local_path)
    entry = (pdf_remote if folder_id == FOLDER_PDF else parent_remote).get(name)
    size_remote = (int(entry['size']) if entry
                   and str(entry.get('size', '')).isdigit() else None)
    if rid and size_remote == size_local:
        print(f'= {label} (inchangé)')
        return
    try:
        ds.upload(token, local_path, folder_id, remote_id=rid)
        print(f'~ {label} mis à jour' if rid else f'+ {label} ajouté')
    except Exception as e:  # noqa: BLE001
        print(f'  échec {label} :', str(e)[:140])


# 1) dossier d'évaluation : le journal tour 13 + les 5 documents corrigés
#    + le LISEZMOI restampé
EVAL_DOCS = [
    'reponse_evaluation_2026-12-16_tour13.pdf',
    'rapport_backyard_worlds_analyse.pdf',
    'plan_suivi_sol_metallicite_gnirs.pdf',
    'preparation_phase1_etc_apt_mast.pdf',
    'draft_note_rnaas_gaia_dr4_en.pdf',
    'reponse_evaluation_2026-12-14_tour9.pdf',
    'LISEZMOI-evaluation-projet.txt',
]
for name in EVAL_DOCS:
    sync(remote_pdf, FOLDER_PDF, name, f'{REPO}/download/{name}',
         f'éval/{name}')

# 2) dossier parent : mêmes documents + REPRISE + figures 1 et 4 + zips
PARENT_DOCS = [
    'reponse_evaluation_2026-12-16_tour13.pdf',
    'rapport_backyard_worlds_analyse.pdf',
    'plan_suivi_sol_metallicite_gnirs.pdf',
    'preparation_phase1_etc_apt_mast.pdf',
    'draft_note_rnaas_gaia_dr4_en.pdf',
    'reponse_evaluation_2026-12-14_tour9.pdf',
    'LISEZMOI-evaluation-projet.txt',
    'REPRISE_PROJET.md',
    '01_types_spectraux.png',
    '04_couleur_type.png',
]
for name in PARENT_DOCS:
    src = (f'{REPO}/download/graphiques/{name}' if name.endswith('.png')
           else f'{REPO}/download/{name}')
    sync(remote_parent, FOLDER_PARENT, name, src, f'parent/{name}')

# 3) scripts_byw.zip (116 scripts du 13ᵉ tour) + archive tour 13
sync(remote_parent, FOLDER_PARENT, 'scripts_byw.zip',
     f'{ROOT}/work/scripts_byw.zip', 'parent/scripts_byw.zip')
sync(remote_parent, FOLDER_PARENT, 'backyard_worlds_analyse_tour13.zip',
     f'{ROOT}/backyard_worlds_analyse_tour13.zip', 'parent/archive_tour13')

print('sync tour 13 terminée')
