#!/usr/bin/env python3
"""Tour 15 — Dépôt Zenodo v15 : nouvelle version du concept 10.5281/zenodo.25227975.

La v14 (tour 14) est publiée (record 25265099) ; ce script dépose la 15e
session (suites des empilements : re-sondage des portes + veille) comme
version 15.0 : même protocole que le tour 14.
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
ZIP = f'{ROOT}/backyard_worlds_analyse_tour15.zip'
tok = open(f'{ROOT}/upload/zenodo.txt', encoding='utf-8').read().strip()
CTX = ssl.create_default_context()
BASE_RECORD = 'https://zenodo.org/api/records/25227975'  # concept ; la v14
# (25265099) est la dernière publiée — l'API record directe donne un 502
# passager le 16/12, le point concept répond et porte la même version.
KEY = 'backyard_worlds_analyse_tour15.zip'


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
for _essai0 in range(5):
    code, rec = call(BASE_RECORD)
    print(f'état du concept (essai {_essai0 + 1}) -> {code}')
    if code == 200:
        break
    time.sleep(min(15 * (_essai0 + 1), 60))
if code != 200:
    print('  réponse:', (rec if isinstance(rec, str)
                        else json.dumps(rec, ensure_ascii=False))[:300])
    sys.exit('record concept introuvable')
print('concept (v14) :', rec.get('doi'), '| concept :', rec.get('conceptdoi'),
      '| version :', rec.get('metadata', {}).get('version'),
      '| record id :', rec.get('id'))
REC_URL = f"https://zenodo.org/api/records/{rec['id']}"

# 1) brouillon de nouvelle version (le point /versions s'ouvre sur l'ENREGISTREMENT
#     concret de la dernière version, pas sur le concept)
code, resp = etape('nouvelle version', call, f'{REC_URL}/versions', 'POST',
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
    'title': 'Backyard Worlds: Planet 9 — analyse des donnees publiques (tour 15 : suites des empilements)',
    'publication_date': '2026-12-16',
    'description': (
        '<p>Analyse secondaire du catalogue Schneider et al. 2026 (3 006 '
        'candidates naines L/T a mouvement confirme). Cette 15e session '
        'execute les suites inscrites au journal du 14e tour : re-sondage des '
        'portes et veille. (1) Re-sondage par vraies requetes ADQL : IRSA '
        'reste injoignable depuis l environnement d analyse (DNS resolu, TCP '
        'filtre), l archive Euclid ESA a migre vers le portail COSMOS et '
        'l Euclid Data Space — mais les produits attendus sont desormais '
        'PUBLICS sur IRSA : Euclid DR1 MER Wide (10.26131/IRSA673) et MER '
        'Deep (10.26131/IRSA675), spectres SPHEREx DR1+QR3 au niveau des '
        'trames (10.26131/IRSA678 et 662), catalogue unTimely 2010-2020 '
        '(10.26131/IRSA580). (2) Veille : le depot independant Essai (2026, '
        'DOI 10.5281/zenodo.25244354, publie le 15/12/2026) livre six UCD '
        'Euclid DR1 x CatWISE2020 x SPHEREx ; recoupement rejouable : 0/6 '
        'dans nos 3 086 candidates et 0/6 dans Cepeda (976 et 596), SUDA '
        '(1 675) et l UltracoolSheet v2.1.0 (3 890) — plus proche entree '
        '229,4 arcsec : aucune de nos cibles n est preemptee, et la preuve '
        'est faite que la fenetre de nouveaute (W2 16,4-17,2 ; pm 80-236 '
        'mas/an) est deja activement minee — argument DDT renforce par un '
        'exemple date. (3) Dominguez-Tagle+ 2026 : catalogue spectroscopique '
        'DR1 toujours non depose (VizieR/Zenodo/arXiv verifies). Rapport 38 '
        'pages avec la nouvelle section 10.12 et la figure 19 ; legendes des '
        'figures 16-18 reparees (double numerotage herite du 12e tour) ; '
        'journal journal_suites_empilements_2026-12-16.pdf ; scripts '
        'tour15_*.py, CSV et JSON. Cap maintenu : seule la spectroscopie '
        'type.</p>'),
    'creators': [{'person_or_org': {'type': 'personal', 'family_name': 'Lopez',
                                    'given_name': 'Alexis'},
                  'affiliations': [{'name': 'Independent analysis'}]}],
    'resource_type': {'id': 'dataset'},
    'access_right': 'open',
    'access': {'record': 'public', 'files': 'public'},
    'version': '15.0',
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
        {'identifier': '10.5281/zenodo.25244354', 'scheme': 'doi',
         'relation_type': {'id': 'cites'}},
        {'identifier': '10.5281/zenodo.25265099', 'scheme': 'doi',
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
