#!/usr/bin/env python3
"""Tour 14 — Dépôt Zenodo v14 : nouvelle version du concept 10.5281/zenodo.25227975.

La v13 (tour 13) est publiée (record 25262439) ; ce script dépose la 14e
session comme version 14.0 : création du brouillon de nouvelle version,
déclaration + dépôt + commit du fichier (curl — urllib échoue en broken pipe
sur les gros corps), métadonnées, publication, vérification.
"""
import json
import os
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

ROOT = '/home/z/my-project'
ZIP = f'{ROOT}/backyard_worlds_analyse_tour14.zip'
tok = open(f'{ROOT}/upload/zenodo.txt', encoding='utf-8').read().strip()
CTX = ssl.create_default_context()
BASE_RECORD = 'https://zenodo.org/api/records/25262439'   # v13 (dernière du concept)
KEY = 'backyard_worlds_analyse_tour14.zip'


def call(url, method='GET', payload=None, timeout=300):
    hdr = {'Authorization': f'Bearer {tok}'}
    body = None
    if payload is not None:
        hdr['Content-Type'] = 'application/json'
        body = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=body, headers=hdr, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as rep:
            raw = rep.read()
            try:
                return rep.status, json.loads(raw)
            except Exception:
                return rep.status, raw.decode()[:400]
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, json.loads(exc.read())
        except Exception:
            return exc.code, exc.read().decode()[:600]
    except Exception as exc:
        return 'EXC', str(exc)[:300]


def curl_put_content(url, path):
    """Dépose un gros corps via curl ; le jeton passe par un fichier de
    configuration (jamais en argument de ligne de commande)."""
    with tempfile.NamedTemporaryFile('w', delete=False) as cf:
        cf.write(f'header = "Authorization: Bearer {tok}"\n')
        cfg = cf.name
    try:
        os.chmod(cfg, 0o600)
        r = subprocess.run(
            ['curl', '-s', '-w', '\n%{http_code}', '-X', 'PUT',
             '-K', cfg, '-H', 'Content-Type: application/octet-stream',
             '--data-binary', f'@{path}', '--max-time', '900', url],
            capture_output=True, text=True, timeout=960)
        out = r.stdout.strip().rsplit('\n', 1)
        code = int(out[-1]) if len(out) > 1 and out[-1].isdigit() else 'EXC'
        return code, '\n'.join(out[:-1])[:400]
    finally:
        os.unlink(cfg)


def etape(nom, f, *a, codes_ok=(200, 201, 202), essais=8, **k):
    for essai in range(essais):
        code, resp = f(*a, **k)
        print(f'{nom} (essai {essai + 1}) ->', code)
        if code in codes_ok:
            return code, resp
        print('  ', (resp if isinstance(resp, str)
                     else json.dumps(resp, ensure_ascii=False))[:300])
        time.sleep(min(15 * (essai + 1), 90))
    sys.exit(f'échec persistant : {nom}')


# 0) état de la v13 (dernière publiée du concept)
code, rec = call(BASE_RECORD)
if code != 200:
    sys.exit('record v13 introuvable')
print('v13 :', rec.get('doi'), '| concept :', rec.get('conceptdoi'),
      '| version :', rec.get('metadata', {}).get('version'))

# 1) brouillon de nouvelle version
code, resp = etape('nouvelle version', call, f'{BASE_RECORD}/versions', 'POST',
                   codes_ok=(200, 201))
DRAFT = f'https://zenodo.org/api/records/{resp["id"]}/draft'
print('  brouillon :', resp['id'])

# 2) déclaration du fichier (201 = déclaré, 400 = déjà déclaré : les deux OK)
code, resp = etape('déclare fichier', call, f'{DRAFT}/files', 'POST',
                   payload=[{'key': KEY}], codes_ok=(200, 201, 400))

# 3) contenu via curl
code, resp = etape('dépose contenu', curl_put_content,
                   f'{DRAFT}/files/{KEY}/content', ZIP)
print('  ', resp[:200])

# 4) commit
code, resp = etape('commit', call, f'{DRAFT}/files/{KEY}/commit', 'POST')
fmeta = resp if isinstance(resp, dict) else {}
print('  status:', fmeta.get('status'), '| size:', fmeta.get('size'),
      '| checksum:', fmeta.get('checksum'))

# 5) métadonnées v14
meta = {
    'title': 'Backyard Worlds: Planet 9 — analyse des donnees publiques (tour 14 : empilements science gratuite)',
    'publication_date': '2026-12-16',
    'description': (
        '<p>Analyse secondaire du catalogue Schneider et al. 2026 (3 006 '
        'candidates naines L/T a mouvement confirme). Cette 14e session '
        'execute l action differee P4 de la 4e evaluation independante : les '
        'empilements science gratuite SPHEREx DR1 / Euclid Q1 / NEOWISE, '
        'avec les seules portes accessibles depuis l environnement d analyse '
        '(IRSA et archive ESA muettes) : produits derives publics '
        'Cepeda-Arroita &amp; Rebolo 2026 et SUDA (Zenodo), miroir VizieR '
        'CfA (catalogue fusionne Euclid Q1 EDF-N II/388, UCD de Zerjal+ 2026 '
        'et Mohandasan+ 2026, AllWISE II/328). Resultats : SPHEREx — 251/3 '
        '086 candidates recoupees, 123 types spectraux basse resolution '
        'gratuits T4-Y1 (dont 12 Y0/Y1), 123 spectres a 102 canaux livres, '
        'zero doublon externe, validation du phototypage W2 sur n = 123 '
        '(mediane +0,5 sous-type) ; Euclid — 62 candidates dans l empreinte '
        'Q1, 0/62 dans les catalogues UCD photometriques (pipelines aveugles '
        'aux movers : fenetre de nouveaute renforcee), contrepartie '
        'ponctuelle de J181011 a 0,76 arcsec de la position predite 2024, '
        'Y conforme au gabarit Y0-Y1 a +0,08 mag — consignee comme piste, '
        'sans statut de preuve ; NEOWISE — paire d epoques AllWISE/CatWISE : '
        '129 matches fiables, 8 candidates W2-only ancrees a l epoque '
        '2010,66, delta-W2 median -0,03 (flux stables). Le cap est maintenu : '
        'le trio DDT n a pas de spectre public, la voie A du Cycle 7 reste '
        'intacte, seule la spectroscopie type. Rapport 36 pages avec la '
        'section 10.11 et la figure 18 ; journal '
        'journal_empilements_science_gratuite_2026-12-16.pdf ; scripts '
        'tour14_*.py, CSV et JSON.</p>'),
    'creators': [{'person_or_org': {'type': 'personal', 'family_name': 'Lopez',
                                    'given_name': 'Alexis'},
                  'affiliations': [{'name': 'Independent analysis'}]}],
    'resource_type': {'id': 'dataset'},
    'access_right': 'open',
    'access': {'record': 'public', 'files': 'public'},
    'version': '14.0',
    'license': {'id': 'cc-by-4.0'},
    'keywords': [{'subject': 'brown dwarfs'}, {'subject': 'Backyard Worlds'},
                 {'subject': 'SPHEREx'}, {'subject': 'Euclid'},
                 {'subject': 'NEOWISE'}, {'subject': 'AllWISE'},
                 {'subject': 'ultracool dwarfs'}, {'subject': 'JWST'},
                 {'subject': 'citizen science'}],
    'related_identifiers': [
        {'identifier': '10.48550/arXiv.2604.01323', 'scheme': 'doi',
         'relation_type': {'id': 'issupplementto'}},
        {'identifier': '10.5281/zenodo.24527431', 'scheme': 'doi',
         'relation_type': {'id': 'cites'}},
        {'identifier': '10.5281/zenodo.20659257', 'scheme': 'doi',
         'relation_type': {'id': 'cites'}},
        {'identifier': '10.5281/zenodo.25262439', 'scheme': 'doi',
         'relation_type': {'id': 'isnewversionof'}},
    ],
    'publisher': 'Zenodo',
}
code, resp = etape('métadonnées', call, f'{DRAFT}', 'PUT',
                   payload={'metadata': meta})
m = resp.get('metadata', {})
print('  version:', m.get('version'), '| title:', m.get('title', '')[:60])

# 6) publication
etape('publication', call, f'{DRAFT}/actions/publish', 'POST')

time.sleep(6)
code, rec = call(DRAFT)
m = rec.get('metadata', {})
print('vérification    ->', code)
print('  doi:', rec.get('doi'), '| conceptdoi:', rec.get('conceptdoi'))
print('  version:', m.get('version'))
print('  files:', [(f.get('key'), round(f.get('size', 0) / 1e6, 1),
                   f.get('checksum')) for f in rec.get('files', [])])
print('  À CITER (concept) : https://doi.org/10.5281/zenodo.25227975')
