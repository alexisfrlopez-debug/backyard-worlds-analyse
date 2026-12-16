#!/usr/bin/env python3
"""Tour 12 — Dépôt Zenodo : nouvelle version du concept 25227975 (v12).

Étapes : création du brouillon de version (POST /records/25239335/versions),
déclaration + dépôt + commit du fichier, métadonnées RDM natives,
publication, vérification.
"""
import json
import ssl
import sys
import time
import urllib.error
import urllib.request

ROOT = '/home/z/my-project'
ZIP = f'{ROOT}/backyard_worlds_analyse_tour12.zip'
tok = open(f'{ROOT}/upload/zenodo.txt', encoding='utf-8').read().strip()
CTX = ssl.create_default_context()
BASE_RECORD = 'https://zenodo.org/api/records/25239335'   # v11 (dernière du concept)
KEY = 'backyard_worlds_analyse_tour12.zip'


def call(url, method='GET', payload=None, data=None, ctype='application/json',
         timeout=300):
    hdr = {'Authorization': f'Bearer {tok}'}
    body = None
    if payload is not None:
        hdr['Content-Type'] = ctype
        body = json.dumps(payload).encode()
    elif data is not None:
        hdr['Content-Type'] = ctype
        body = data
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


# 0) vérifier l'état du concept et de la dernière version
code, rec = call(BASE_RECORD)
if code != 200:
    print('record v11 :', code)
    sys.exit('record v11 introuvable')
print('v11 :', rec.get('doi'), '| concept :', rec.get('conceptdoi'),
      '| version :', rec.get('metadata', {}).get('version'))

# 1) créer le brouillon de NOUVELLE version
code, draft = call(f'{BASE_RECORD}/versions', 'POST')
print('nouvelle version ->', code, '| draft id',
      draft.get('id') if isinstance(draft, dict) else draft)
if code not in (200, 201):
    print(json.dumps(draft, ensure_ascii=False)[:400] if not isinstance(draft, str)
          else draft)
    sys.exit('échec création du brouillon de version')
DRAFT = f"https://zenodo.org/api/records/{draft['id']}"

# 2) déclaration du fichier
code, resp = call(f'{DRAFT}/draft/files', 'POST', payload=[{'key': KEY}])
print('déclare fichier ->', code)
if code not in (200, 201):
    print(json.dumps(resp, ensure_ascii=False)[:400] if not isinstance(resp, str)
          else resp)
    sys.exit('échec déclaration fichier')

# 3) dépôt du contenu (11,2 Mo)
with open(ZIP, 'rb') as f:
    blob = f.read()
code, resp = call(f'{DRAFT}/draft/files/{KEY}/content', 'PUT', data=blob,
                  ctype='application/octet-stream', timeout=600)
print('dépose contenu   ->', code, '|',
      resp if isinstance(resp, str) else '')
if code not in (200, 201):
    sys.exit('échec dépôt contenu')

# 4) commit
code, resp = call(f'{DRAFT}/draft/files/{KEY}/commit', 'POST')
print('commit           ->', code)
if code not in (200, 201):
    print(json.dumps(resp, ensure_ascii=False)[:400] if not isinstance(resp, str)
          else resp)
    sys.exit('échec commit fichier')

# 5) métadonnées complètes (format RDM natif)
meta = {
    'title': 'Backyard Worlds: Planet 9 — analyse des donnees publiques (tour 12)',
    'publication_date': '2026-12-16',
    'description': (
        '<p>Analyse secondaire du catalogue Schneider et al. 2026 (3 006 '
        'candidates naines L/T a mouvement confirme) : recoupement Gaia DR4 '
        '(120 parallaxes significatives), modele hierarchique bayesien du rapport '
        'd_phot/d_Gaia avec erreurs de parallaxe propagees et cassure AJUSTEE a '
        '112 pc [100-124], amplitude publiee en intervalle x1,12-1,28 (x1,25 '
        '[1,19-1,31] sur les ancrages propres), selection Malmquist pour le '
        'regime lointain, note RNAAS conditionnelle a un spectre test, rendement '
        'Y recalibre sur l etalon-or SPHEREx avec calibration publiee (fiabilite '
        '+ validation croisee 5-folds), plan JWST Cycle 7 resserre a 15 cibles '
        '(73,3 h) avec snapshots d acquisition NIRCam + pointage aveugle '
        'reference et voie B a quatre epoques phasees parallaxe (sigma_pi = 8 '
        'mas), DDT 2027 refondee (pilote de validation du modele), budget de '
        'bruit par cible, ancre ETC reparee (AB 24,5, conforme au repere JDox), '
        'plan de reduction/retrieval, protocole d anonymisation, coordination '
        'avec l equipe Backyard Worlds engagee. Scripts Python, CSV, figures et '
        'PDF.</p>'
        '<p>Corrections du 12e tour (reponse a la 3e evaluation independante du '
        '16/12/2026) : les huit suggestions traitees, dont cinq par de nouvelles '
        'analyses executees.</p>'),
    'creators': [{'person_or_org': {'type': 'personal', 'family_name': 'Lopez',
                                    'given_name': 'Alexis'},
                  'affiliations': [{'name': 'Independent analysis'}]}],
    'resource_type': {'id': 'dataset'},
    'access_right': 'open',
    'access': {'record': 'public', 'files': 'public'},
    'version': '12.0',
    'license': {'id': 'cc-by-4.0'},
    'keywords': [{'subject': 'brown dwarfs'}, {'subject': 'Gaia DR4'},
                 {'subject': 'Backyard Worlds'}, {'subject': 'JWST'},
                 {'subject': 'citizen science'},
                 {'subject': 'selection function'}, {'subject': 'SPHEREx'},
                 {'subject': 'Bayesian hierarchical model'},
                 {'subject': 'target acquisition'}],
    'related_identifiers': [
        {'identifier': '10.48550/arXiv.2604.01323', 'scheme': 'doi',
         'relation_type': {'id': 'issupplementto'}},
        {'identifier': '10.3847/1538-4357/adb39f', 'scheme': 'doi',
         'relation_type': {'id': 'cites'}},
        {'identifier': '10.5281/zenodo.24527431', 'scheme': 'doi',
         'relation_type': {'id': 'cites'}},
        {'identifier': '10.5281/zenodo.25239335', 'scheme': 'doi',
         'relation_type': {'id': 'isnewversionof'}},
    ],
    'publisher': 'Zenodo',
}
code, resp = call(f'{DRAFT}/draft', 'PUT', payload={'metadata': meta})
print('métadonnées     ->', code)
if code not in (200, 201):
    print(json.dumps(resp, ensure_ascii=False)[:500] if not isinstance(resp, str)
          else resp)
    sys.exit('échec métadonnées')

# 6) publication
code, resp = call(f'{DRAFT}/draft/actions/publish', 'POST')
print('publication     ->', code)
if code not in (200, 202):
    print(json.dumps(resp, ensure_ascii=False)[:500] if not isinstance(resp, str)
          else resp)
    sys.exit('échec publication — brouillon intact, fichier déjà en ligne')

time.sleep(6)
code, rec = call(DRAFT)
m = rec.get('metadata', {})
print('vérification    ->', code)
print('  doi:', rec.get('doi'), '| conceptdoi:', rec.get('conceptdoi'))
print('  version:', m.get('version'), '| license:', m.get('license', {}).get('id'))
print('  related:', [(r.get('relation'), r.get('identifier'))
                     for r in m.get('related_identifiers', [])])
print('  files:', [(f.get('key'), round(f.get('size', 0) / 1e6, 1))
                   for f in rec.get('files', [])])
print('  À CITER (concept) : https://doi.org/10.5281/zenodo.25227975')
