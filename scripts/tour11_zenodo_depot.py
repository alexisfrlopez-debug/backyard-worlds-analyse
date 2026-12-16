#!/usr/bin/env python3
"""Tour 11 — Dépôt Zenodo : VRAIE nouvelle version du concept 25227975.

Étapes : dépôt du fichier (flux InvenioRDM), métadonnées complètes au format
natif RDM (vocabulaires minuscules, publisher requis), publication, vérification.
"""
import json
import ssl
import sys
import time
import urllib.error
import urllib.request

ROOT = '/home/z/my-project'
ZIP = f'{ROOT}/backyard_worlds_analyse_tour11.zip'
tok = open(f'{ROOT}/upload/zenodo.txt', encoding='utf-8').read().strip()
CTX = ssl.create_default_context()
BASE = 'https://zenodo.org/api/records/25239335'
KEY = 'backyard_worlds_analyse_tour11.zip'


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


# 0) état du brouillon
code, draft = call(f'{BASE}/draft')
print('draft:', code, '| id', draft.get('id'), '| concept', draft.get('conceptrecid'))
if code != 200:
    sys.exit('brouillon introuvable')

# 1) déclaration du fichier
code, resp = call(f'{BASE}/draft/files', 'POST', payload=[{'key': KEY}])
print('déclare fichier ->', code)

# 2) dépôt du contenu (14 Mo)
with open(ZIP, 'rb') as f:
    blob = f.read()
code, resp = call(f'{BASE}/draft/files/{KEY}/content', 'PUT', data=blob,
                  ctype='application/octet-stream', timeout=600)
print('dépose contenu   ->', code, '|', resp if isinstance(resp, str) else '')

# 3) commit
code, resp = call(f'{BASE}/draft/files/{KEY}/commit', 'POST')
print('commit           ->', code)
if code not in (200, 201):
    print(json.dumps(resp, ensure_ascii=False)[:400])
    sys.exit('échec commit fichier')

# 4) métadonnées complètes (format RDM natif éprouvé au correctif v9)
meta = {
    'title': 'Backyard Worlds: Planet 9 — analyse des donnees publiques (tour 11)',
    'publication_date': '2026-12-15',
    'description': (
        '<p>Analyse secondaire du catalogue Schneider et al. 2026 (3 006 candidates '
        'naines L/T a mouvement confirme) : recoupement Gaia DR4 (120 parallaxes '
        'significatives), fonction de selection Gaia G&lt;=21 mode lisee (posterior '
        'bayesien + simulation Malmquist : le facteur 2 lointain est un artefact de '
        'selection), prescription proche x1,27 [1,19-1,30] restreinte aux L0-L3, '
        'rendement Y recalibre sur l etalon-or SPHEREx de Cepeda-Arroita &amp; Rebolo '
        '2026 (centre 4,07 ; plancher 18 retire ; 2 [0-6] a la limite, 4-12 en '
        'censure realiste), recoupements Honaker 2026b et UltracoolSheet, plan '
        'd observation JWST Cycle 7 (72,6 h, categorie Medium), DDT 2027, plan sol '
        'GNIRS 15 chaudes (cibles n.1 : J011705 et J213116 ; calendrier ESO corrige : '
        'cycles annuels, FTC 118A appel fevrier 2027, P119 ~septembre 2027), note '
        'RNAAS prete a soumettre (1 499 mots), feuille de saisie ETC JDox (42 '
        'calculs). Scripts Python, CSV, figures et PDF.</p>'
        '<p>Corrections du 11e tour (reponse a la 2e evaluation independante du '
        '15/12/2026) : headline proche x1,27 (gap 0,89/0,79 explique par le drapeau '
        'DR4 : 0,95 drapelees vs 0,786 propres), recalibration lointaine x2 retiree '
        '(selection), rendement Y recalibre, calendrier ESO passe aux cycles '
        'annuels (P118 cloture 22/09/2026, FTC 117B 16/12/2026, FTC 118A appel '
        'fevrier 2027), cross-match Honaker 2026b (1/200) et UCS (1/3086, PSO '
        'J213.3-027.3), ETC officiel : feuille de saisie livree, J213116/J011705 '
        'cibles n.1 du plan sol.</p>'),
    'creators': [{'person_or_org': {'type': 'personal', 'family_name': 'Lopez',
                                    'given_name': 'Alexis'},
                  'affiliations': [{'name': 'Independent analysis'}]}],
    'resource_type': {'id': 'dataset'},
    'access_right': 'open',
    'access': {'record': 'public', 'files': 'public'},
    'version': '11.0',
    'license': {'id': 'cc-by-4.0'},
    'keywords': [{'subject': 'brown dwarfs'}, {'subject': 'Gaia DR4'},
                 {'subject': 'Backyard Worlds'}, {'subject': 'JWST'},
                 {'subject': 'citizen science'},
                 {'subject': 'selection function'}, {'subject': 'SPHEREx'}],
    'related_identifiers': [
        {'identifier': '10.48550/arXiv.2604.01323', 'scheme': 'doi',
         'relation_type': {'id': 'issupplementto'}},
        {'identifier': '10.3847/1538-4357/adb39f', 'scheme': 'doi',
         'relation_type': {'id': 'cites'}},
        {'identifier': '10.5281/zenodo.24527431', 'scheme': 'doi',
         'relation_type': {'id': 'cites'}},
        {'identifier': '10.5281/zenodo.25227977', 'scheme': 'doi',
         'relation_type': {'id': 'isnewversionof'}},
    ],
    'publisher': 'Zenodo',
}
code, resp = call(f'{BASE}/draft', 'PUT', payload={'metadata': meta})
print('métadonnées     ->', code)
if code not in (200, 201):
    print(json.dumps(resp, ensure_ascii=False)[:500])
    sys.exit('échec métadonnées')
m = resp.get('metadata', {})
print('  version:', m.get('version'), '| license:', m.get('license'))
print('  related:', [(r.get('relation'), r.get('identifier'))
                     for r in m.get('related_identifiers', [])])
print('  files:', [(f.get('key'), f.get('size')) for f in resp.get('files', [])])

# 5) publication
code, resp = call(f'{BASE}/draft/actions/publish', 'POST')
print('publication     ->', code)
if code not in (200, 202):
    print(json.dumps(resp, ensure_ascii=False)[:500])
    sys.exit('échec publication — brouillon intact, fichier déjà en ligne')

time.sleep(6)
code, rec = call(BASE)
print('vérification    ->', code)
m = rec.get('metadata', {})
print('  doi:', rec.get('doi'), '| conceptdoi:', rec.get('conceptdoi'))
print('  version:', m.get('version'), '| license:', m.get('license'))
print('  keywords:', m.get('keywords'))
print('  related:', [(r.get('relation'), r.get('identifier'))
                    for r in m.get('related_identifiers', [])])
print('  files:', [(f.get('key'), f.get('size'), f.get('checksum'))
                  for f in rec.get('files', [])])
