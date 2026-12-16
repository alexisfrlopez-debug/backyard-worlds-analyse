#!/usr/bin/env python3
"""Tour 13 — Dépôt Zenodo v13 : nouvelle version du concept 10.5281/zenodo.25227975.

La v12 (tour 12) vient d'être publiée (record 25254331) ; ce script dépose le
13ᵉ tour comme version 13.0 : création du brouillon de nouvelle version,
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
ZIP = f'{ROOT}/backyard_worlds_analyse_tour13.zip'
tok = open(f'{ROOT}/upload/zenodo.txt', encoding='utf-8').read().strip()
CTX = ssl.create_default_context()
BASE_RECORD = 'https://zenodo.org/api/records/25254331'   # v12 (dernière du concept)
KEY = 'backyard_worlds_analyse_tour13.zip'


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
    """Dépose un gros corps via curl ; le token passe par un fichier de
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


# 0) état de la v12 (dernière publiée du concept)
code, rec = call(BASE_RECORD)
if code != 200:
    sys.exit('record v12 introuvable')
print('v12 :', rec.get('doi'), '| concept :', rec.get('conceptdoi'),
      '| version :', rec.get('metadata', {}).get('version'))

# 1) brouillon de nouvelle version — créé au premier passage (id 25262439) ;
#    le service est instable (incident 15-16/12 partiellement résolu : le
#    même point d'API répond 200 puis 500), donc on REPREND le brouillon
#    directement, sans GET préalable ni création d'une seconde version
#    (interdite tant qu'un brouillon est ouvert → 500).
DRAFT = 'https://zenodo.org/api/records/25262439/draft'
print('  reprise du brouillon 25262439 (concept 10.5281/zenodo.25227975)')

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

# 5) métadonnées v13
meta = {
    'title': 'Backyard Worlds: Planet 9 — analyse des donnees publiques (tour 13)',
    'publication_date': '2026-12-16',
    'description': (
        '<p>Analyse secondaire du catalogue Schneider et al. 2026 (3 006 '
        'candidates naines L/T a mouvement confirme). Ce 13e tour repond a la '
        '4e evaluation independante du 16/12/2026 : les quatre faiblesses '
        'restees ouvertes sont corrigees a la source — RUWE median du noyau 7 '
        'recalcule (1,04), erreur de parallaxe DR3 de J192402 corrigee d apres '
        'l archive Gaia ESA (DR3 16,941 ± 3,355 mas ; DR4 2,468 ± 2,721 mas), '
        'direction du biais W2 redressee (l ancien decalage +3,0 surestimait '
        'les flux d environ 37 %), figure 1 graduee jusqu a T9,5 (limite du '
        'dictionnaire, aucun objet au-dela). Passe de coherence croisee des '
        'sept documents (tour13_coherence.py, 23 controles) ; journal des '
        'corrections tour 13 ; section 10.10 du rapport. Le reste du corpus '
        'est celui du 12e tour : modele hierarchique bayesien (cassure '
        'ajustee 112 pc, intervalle x1,12-1,28), note RNAAS conditionnelle a '
        'un spectre test, plan JWST Cycle 7 a 15 cibles (73,3 h, snapshots '
        'd acquisition + pointage aveugle reference, voie B a quatre epoques '
        'phasees parallaxe), DDT refondue (pilote de validation du modele), '
        'calibration du rendement publiee, plan de reduction, coordination '
        'Backyard Worlds engagee. Scripts Python, CSV, figures et PDF.</p>'
        '<p>Le depot v12 (10.5281/zenodo.25254331), prepare au tour 12 et '
        'bloque par l incident de service Zenodo des 15-16/12/2026, est '
        'publie ce meme jour.</p>'),
    'creators': [{'person_or_org': {'type': 'personal', 'family_name': 'Lopez',
                                    'given_name': 'Alexis'},
                  'affiliations': [{'name': 'Independent analysis'}]}],
    'resource_type': {'id': 'dataset'},
    'access_right': 'open',
    'access': {'record': 'public', 'files': 'public'},
    'version': '13.0',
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
        {'identifier': '10.5281/zenodo.25254331', 'scheme': 'doi',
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
