#!/usr/bin/env python3
"""Tour 10 — Synchronisation Google Drive (API REST via jeton relais).

Met à jour les PDF corrigés du dossier « PDF - évaluation du projet »,
ajoute la réponse du 10e tour, le CSV DR4, l'archive tour10 et les
métadonnées dans le dossier parent. Fichiers > 5 Mo : envoi resumable.
"""
import json
import mimetypes
import os
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, '/home/z/my-project/scripts')
import drive_sync as ds  # noqa: E402  (refresh_access, drive, list_folder)

ROOT = '/home/z/my-project'
FOLDER_PDF = '1DxCfVRALvVF2QHldZjKhPKKn9gVONusC'
FOLDER_PARENT = '1MCE3NveJAbHxy7AgHP5rGOISsxW-DF7T'

conf = ds.load_conf()
token = ds.refresh_access(conf)[0]
print('jeton OAuth obtenu')

pdf_remote = ds.list_folder(token, FOLDER_PDF)
parent_remote = ds.list_folder(token, FOLDER_PARENT)
print('dossier PDF : %d fichiers | parent : %d fichiers' % (
    len(pdf_remote), len(parent_remote)))


def resumable_upload(token, path, remote_id=None, folder_id=None):
    """Envoi resumable en une session (fichiers > 5 Mo)."""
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
        session_uri = rep.headers['Location']
    with open(path, 'rb') as fh:
        req = urllib.request.Request(
            session_uri, data=fh.read(), method='PUT',
            headers={'Content-Type': mime,
                     'Content-Range': f'bytes 0-{size-1}/{size}'})
        with urllib.request.urlopen(req, timeout=600) as rep:
            out = json.load(rep)
    return out


def put_file(token, local_path, remote_map, folder_id):
    name = os.path.basename(local_path)
    existing = remote_map.get(name)
    size = os.path.getsize(local_path)
    if existing:
        if int(existing.get('size', -1)) == size:
            print(f'  inchangé : {name} ({size} octets)')
            return
        remote_id = existing['id']
        if size > 5_000_000:
            out = resumable_upload(token, local_path, remote_id=remote_id)
        else:
            out = ds.upload(token, local_path, folder_id, remote_id=remote_id)
        print(f'  mis à jour : {name} ({size} octets) -> {out.get("id")}')
    else:
        if size > 5_000_000:
            out = resumable_upload(token, local_path, folder_id=folder_id)
        else:
            out = ds.upload(token, local_path, folder_id)
        print(f'  créé : {name} ({size} octets) -> {out.get("id")}')


# ---- dossier PDF
print('--- dossier « PDF - évaluation du projet » ---')
for fn in ['LISEZMOI-evaluation-projet.txt',
           'reponse_evaluation_2026-12-15_tour10.pdf',
           'rapport_backyard_worlds_analyse.pdf',
           'draft_note_rnaas_gaia_dr4_en.pdf',
           'proposition_jwst_cycle7_brouillon.pdf',
           'proposition_jwst_cycle7_en_draft.pdf',
           'demande_ddt_2027_top3_en.pdf',
           'plan_suivi_sol_metallicite_gnirs.pdf',
           'preparation_phase1_etc_apt_mast.pdf']:
    put_file(token, f'{ROOT}/download/{fn}', pdf_remote, FOLDER_PDF)

# ---- dossier parent
print('--- dossier parent ---')
for fn in ['REPRISE_PROJET.md', 'CITATION.cff', 'zenodo.json',
           'backyard_worlds_analyse_tour10.zip']:
    put_file(token, f'{ROOT}/download/{fn}' if os.path.exists(f'{ROOT}/download/{fn}')
             else f'{ROOT}/{fn}', parent_remote, FOLDER_PARENT)

# CSV DR4 dans le parent (les autres CSV vivent dans le parent)
put_file(token, f'{ROOT}/download/donnees/byw_metallicite_file_dr4.csv',
         parent_remote, FOLDER_PARENT)

print('Synchronisation Drive terminée.')
