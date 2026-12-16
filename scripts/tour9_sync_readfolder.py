#!/usr/bin/env python3
"""Met à jour le dossier « PDF - évaluation du projet » (jeu de lecture de
l'évaluateur) avec les documents courants du 9e tour.
"""
import json
import mimetypes
import os
import urllib.error
import urllib.parse
import urllib.request

ROOT = '/home/z/my-project'
TOKEN = f'{ROOT}/upload/oauth_token_relais.json'
FOLDER = '1DxCfVRALvVF2QHldZjKhPKKn9gVONusC'
FILES = [
    'reponse_evaluation_2026-12-14_tour9.pdf',
    'draft_note_rnaas_gaia_dr4_en.pdf',
    'rapport_backyard_worlds_analyse.pdf',
    'proposition_jwst_cycle7_brouillon.pdf',
    'proposition_jwst_cycle7_en_draft.pdf',
    'demande_ddt_2027_top3_en.pdf',
    'plan_suivi_sol_metallicite_gnirs.pdf',
    'preparation_phase1_etc_apt_mast.pdf',
    'LISEZMOI-evaluation-projet.txt',
]

conf = json.load(open(TOKEN, encoding='utf-8'))
data = urllib.parse.urlencode({
    'client_id': conf['client_id'], 'client_secret': conf['client_secret'],
    'refresh_token': conf['refresh_token'], 'grant_type': 'refresh_token'}).encode()
tok = json.load(urllib.request.urlopen(
    urllib.request.Request(conf['token_uri'], data=data, method='POST'), timeout=60))['access_token']


def drive(path, method='GET', body=None, ctype=None):
    req = urllib.request.Request(('https://www.googleapis.com/upload/drive/v3' if 'uploadType' in path else 'https://www.googleapis.com/drive/v3') + path,
                                 method=method, data=body,
                                 headers={'Authorization': f'Bearer {tok}'}
                                 | ({'Content-Type': ctype} if ctype else {}))
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


# liste des fichiers du dossier
files, page = {}, None
while True:
    q = urllib.parse.quote(f"'{FOLDER}' in parents and trashed = false")
    p = f'/files?pageSize=200&q={q}&fields=nextPageToken,files(id,name)'
    if page:
        p += f'&pageToken={page}'
    out = drive(p)
    for f in out.get('files', []):
        files[f['name']] = f['id']
    page = out.get('nextPageToken')
    if not page:
        break
print(f'{len(files)} fichiers dans le dossier de lecture.')

for name in FILES:
    path = f'{ROOT}/download/{name}'
    if not os.path.exists(path):
        print('ABSENT', name)
        continue
    blob = open(path, 'rb').read()
    ctype = mimetypes.guess_type(path)[0] or 'application/octet-stream'
    if name in files:
        drive(f"/files/{files[name]}?uploadType=media", 'PATCH', blob, ctype)
        print('mis à jour ', name)
    else:
        boundary = 'bYwT9bOuNdArY'
        meta = json.dumps({'name': name, 'parents': [FOLDER]})
        body = (f'--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n'
                f'{meta}\r\n--{boundary}\r\nContent-Type: {ctype}\r\n\r\n').encode() + blob \
            + f'\r\n--{boundary}--'.encode()
        drive(f'/files?uploadType=multipart&fields=id,name', 'POST', body,
              f'multipart/related; boundary={boundary}')
        print('créé     ', name)
print('OK dossier de lecture.')
