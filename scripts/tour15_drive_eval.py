#!/usr/bin/env python3
"""Tour 15 — Sync Google Drive : dossier d'évaluation + dossier parent.

Ajoute le journal des suites (15e session), met à jour le rapport (38 p.,
§ 10.11-10.12 + figures 18-19), le LISEZMOI et le REPRISE restampés 15e
session, la figure 19, le CSV du recoupement Essai, scripts_byw.zip (140
scripts) et l'archive backyard_worlds_analyse_tour15.zip. (La sync récursive
complète de download/ est faite par scripts/drive_sync.py ; ce script couvre
les dossiers curés.)
"""
import os
import sys

sys.path.insert(0, '/home/z/my-project/scripts')
import drive_sync as ds  # noqa: E402

ROOT = '/home/z/my-project'
REPO = f'{ROOT}'   # source canonique (work/repo est un miroir partiel)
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


# 1) dossier d'évaluation : le journal des empilements + rapport 36 p. +
#    LISEZMOI restampé (la réponse tour 13 reste, elle inscrit l'action différée)
EVAL_DOCS = [
    'journal_suites_empilements_2026-12-16.pdf',
    'journal_empilements_science_gratuite_2026-12-16.pdf',
    'reponse_evaluation_2026-12-16_tour13.pdf',
    'rapport_backyard_worlds_analyse.pdf',
    'LISEZMOI-evaluation-projet.txt',
]
for name in EVAL_DOCS:
    sync(remote_pdf, FOLDER_PDF, name, f'{REPO}/download/{name}',
         f'éval/{name}')

# 2) dossier parent : mêmes documents + REPRISE + figure 18 + CSV empilements
PARENT_DOCS = [
    'journal_suites_empilements_2026-12-16.pdf',
    'journal_empilements_science_gratuite_2026-12-16.pdf',
    'reponse_evaluation_2026-12-16_tour13.pdf',
    'rapport_backyard_worlds_analyse.pdf',
    'LISEZMOI-evaluation-projet.txt',
    'REPRISE_PROJET.md',
    '18_empilements_science_gratuite.png',
    '19_suites_veille.png',
    'byw_spherex_dr1_empilement.csv',
    'byw_euclid_q1_empilement.csv',
    'byw_allwise_empilement.csv',
    'byw_essai2026_recoupement.csv',
]
for name in PARENT_DOCS:
    if name.endswith('.csv'):
        src = f'{REPO}/download/donnees/{name}'
    elif name.endswith('.png'):
        src = f'{REPO}/download/graphiques/{name}'
    else:
        src = f'{REPO}/download/{name}'
    sync(remote_parent, FOLDER_PARENT, name, src, f'parent/{name}')

# 3) scripts_byw.zip (129 scripts) + archive tour 14
sync(remote_parent, FOLDER_PARENT, 'scripts_byw.zip',
     f'{ROOT}/work/scripts_byw.zip', 'parent/scripts_byw.zip')
sync(remote_parent, FOLDER_PARENT, 'backyard_worlds_analyse_tour15.zip',
     f'{ROOT}/backyard_worlds_analyse_tour15.zip', 'parent/archive_tour15')
sync(remote_parent, FOLDER_PARENT, 'byw_spherex_spectres_recoupes.zip',
     f'{ROOT}/work/byw_spherex_spectres_recoupes.zip', 'parent/spectres_spherex')

print('sync tour 15 terminée')
