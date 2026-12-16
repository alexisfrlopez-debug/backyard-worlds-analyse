#!/usr/bin/env python3
"""Tour 12 — Sync du dossier « PDF - évaluation du projet » + zip tour12.

Met à jour les 8 PDF du dossier d'évaluation (ceux du 12ᵉ tour), le
LISEZMOI (resté au 10ᵉ tour — la dérive signalée), retire la note DR3
périmée, et ajoute l'archive backyard_worlds_analyse_tour12.zip au
dossier parent.
"""
import json
import mimetypes
import os
import sys
import urllib.request

sys.path.insert(0, '/home/z/my-project/scripts')
import drive_sync as ds  # noqa: E402

ROOT = '/home/z/my-project'
FOLDER_PDF = '1DxCfVRALvVF2QHldZjKhPKKn9gVONusC'
FOLDER_PARENT = '1MCE3NveJAbHxy7AgHP5rGOISsxW-DF7T'

conf = ds.load_conf()
token = ds.refresh_access(conf)[0]
print('jeton OAuth obtenu')
pdf_remote = ds.list_folder(token, FOLDER_PDF)   # {nom: {id, name, size, mimeType}}
parent_remote = ds.list_folder(token, FOLDER_PARENT)
remote = {name: f['id'] for name, f in pdf_remote.items()}


def resumable_upload(path, remote_id=None, folder_id=None):
    name = os.path.basename(path)
    size = os.path.getsize(path)
    mime = mimetypes.guess_type(path)[0] or 'application/octet-stream'
    meta = {'name': name}
    if remote_id is None:
        meta['parents'] = [folder_id]
    url = ('https://www.googleapis.com/upload/drive/v3/files'
           '?uploadType=resumable&supportsAllDrives=true')
    if remote_id:
        url = (f'https://www.googleapis.com/upload/drive/v3/files/{remote_id}'
               '?uploadType=resumable&supportsAllDrives=true')
    req = urllib.request.Request(
        url, data=json.dumps(meta).encode(), method='POST',
        headers={'Authorization': f'Bearer {token}',
                 'Content-Type': 'application/json; charset=UTF-8',
                 'X-Upload-Content-Type': mime,
                 'X-Upload-Content-Length': str(size)})
    with urllib.request.urlopen(req, timeout=120) as rep:
        loc = rep.headers['Location']
    with open(path, 'rb') as f:
        req2 = urllib.request.Request(loc, data=f.read(), method='PUT',
                                      headers={'Content-Type': mime})
        with urllib.request.urlopen(req2, timeout=600) as rep2:
            return rep2.status


# 1) les 8 documents du dossier d'évaluation + LISEZMOI
DOCS = [
    'reponse_evaluation_2026-12-16_tour12.pdf',
    'reponse_evaluation_2026-12-15_tour11.pdf',
    'reponse_evaluation_2026-12-15_tour10.pdf',
    'reponse_evaluation_2026-12-14_tour9.pdf',
    'rapport_backyard_worlds_analyse.pdf',
    'draft_note_rnaas_gaia_dr4_en.pdf',
    'proposition_jwst_cycle7_brouillon.pdf',
    'proposition_jwst_cycle7_en_draft.pdf',
    'demande_ddt_2027_top3_en.pdf',
    'plan_suivi_sol_metallicite_gnirs.pdf',
    'preparation_phase1_etc_apt_mast.pdf',
    'LISEZMOI-evaluation-projet.txt',
]
for name in DOCS:
    p = f'{ROOT}/download/{name}'
    if not os.path.exists(p):
        print('ABSENT :', name)
        continue
    rid = remote.get(name)
    size_local = os.path.getsize(p)
    size_remote = (int(pdf_remote[name]['size']) if name in pdf_remote
                   and str(pdf_remote[name].get('size', '')).isdigit() else None)
    if rid and size_remote == size_local:
        print(f'= {name} (inchangé)')
        continue
    try:
        ds.upload(token, p, FOLDER_PDF, remote_id=rid)
        print(f'~ {name} mis à jour' if rid else f'+ {name} ajouté')
    except Exception as e:  # noqa: BLE001
        print(f'  échec {name} :', str(e)[:120])

# 2) retirer la note DR3 périmée du dossier d'évaluation (remplacée par DR4)
old_dr3 = remote.get('draft_note_rnaas_gaia_dr3_en.pdf')
if old_dr3:
    req = urllib.request.Request(
        f'https://www.googleapis.com/drive/v3/files/{old_dr3}?supportsAllDrives=true',
        method='DELETE', headers={'Authorization': f'Bearer {token}'})
    try:
        with urllib.request.urlopen(req, timeout=60) as rep:
            print('- draft_note_rnaas_gaia_dr3_en.pdf retiré (périmée)')
    except Exception as e:  # noqa: BLE001
        print('  retrait DR3 impossible :', str(e)[:120])

# 3) archive tour12 dans le dossier parent
zip_path = f'{ROOT}/backyard_worlds_analyse_tour12.zip'
parent_names = set(parent_remote.keys())
if 'backyard_worlds_analyse_tour12.zip' not in parent_names:
    st = resumable_upload(zip_path, folder_id=FOLDER_PARENT)
    print(f'+ backyard_worlds_analyse_tour12.zip ajouté au parent ({st})')
else:
    print('= archive tour12 déjà présente')

print('sync dossier évaluation : terminée')
