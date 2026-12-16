#!/usr/bin/env python3
"""16e session — récupère reponse_evaluation_externe.pdf depuis Drive (jeton relais).

Le fichier n'existe que dans les dossiers Drive (éval + parent) ; on le rapatrie
dans le download/ canonique pour l'identifier et l'inclure à la fusion.
"""
import sys

sys.path.insert(0, '/home/z/my-project/scripts')
import drive_sync as ds  # noqa: E402

FILE_ID = '1upizZACeD12ozTUH_bri9DNmeSRnjs2v'
OUT = '/home/z/my-project/download/reponse_evaluation_externe.pdf'

import os
import urllib.request

conf = ds.load_conf()
token = ds.refresh_access(conf)[0]
url = ('https://www.googleapis.com/drive/v3/files/'
       f'{FILE_ID}?alt=media&supportsAllDrives=true')
req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
with urllib.request.urlopen(req, timeout=120) as rep:
    blob = rep.read()
with open(OUT, 'wb') as fh:
    fh.write(blob)
print('OK', OUT, len(blob), 'octets')
