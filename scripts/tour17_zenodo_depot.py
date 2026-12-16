#!/usr/bin/env python3
"""Tour 17 — Dépôt Zenodo v16 : nouvelle version du concept 10.5281/zenodo.25227975.

La v15 (tour 15) est publiée (10.5281/zenodo.25277692) ; ce script dépose la
17e session (réponse à la 5e évaluation : barème re-sourcé, voie A 21 cibles,
bug du classement corrigé, analyses D1-D5, IFU chiffrée) comme version 16.0.
Même protocole que les tours 14-15 (API /api/records, jeton par fichier de
configuration curl, jamais affiché).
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
import zipfile

ROOT = '/home/z/my-project'
ZIP = f'{ROOT}/backyard_worlds_analyse_tour17.zip'
tok = open(f'{ROOT}/upload/zenodo.txt', encoding='utf-8').read().strip()
CTX = ssl.create_default_context()
BASE_RECORD = 'https://zenodo.org/api/records/25227975'   # concept
KEY = 'backyard_worlds_analyse_tour17.zip'

DATA_JSON = ["stats_byw.json", "mc_summary.json", "mc_biais_2026.json",
             "recalibration_2026.json", "yield_bayes_2026.json",
             "gaia_dr4_2026.json", "mast_pending_t8.json",
             "tour10_systematiques.json", "tour10_etc_coherence.json",
             "tour10_gnirs_dr4.json", "tour10_yield_censure.json",
             "tour11_selection.json", "tour11_yield_spherex.json",
             "tour11_honaker.json",
             "tour12_hierarchical.json", "tour12_parallax_epochs.json",
             "tour12_programme.json", "tour12_etc_reconcile.json",
             "tour12_yield_calibration.json", "tour12_yield_regen.json",
             "tour12_champs_references.json",
             "tour14_vizier_tables.json", "tour14_decouverte.json",
             "tour14_empilement_spherex.json", "tour14_empilement_euclid.json",
             "tour14_empilement_neowise.json",
             "tour15_probe_archives.json", "tour15_probe_archives2.json",
             "tour15_veille_catalogues.json", "tour15_zenodo_inspections.json",
             "tour15_essai_recoupement.json",
             "tour17_programme.json", "tour17_hierarchique_171.json",
             "tour17_comobiles.json", "tour17_spherex_couleur.json",
             "tour17_spherex_completude.json", "tour17_ifu_alternative.json",
             "tour17_gaia_primaires_cache.json"]

# ------------------------------------------------------------- 0) archive
if not os.path.exists(ZIP) or '--rebuild' in sys.argv:
    with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
        n = 0
        for base, dirs, files in os.walk(f'{ROOT}/download', followlinks=True):
            dirs[:] = [d for d in dirs if d not in ('__pycache__', 'archives')]
            for f in sorted(files):
                p = os.path.join(base, f)
                arc = os.path.join('download', os.path.relpath(p, f'{ROOT}/download'))
                z.write(p, arc)
                n += 1
        for base, dirs, files in os.walk(f'{ROOT}/scripts', followlinks=True):
            dirs[:] = [d for d in dirs if d not in ('__pycache__',)]
            for f in sorted(files):
                if f.endswith(('.py', '.sh')):
                    p = os.path.join(base, f)
                    arc = os.path.join('scripts', os.path.relpath(p, f'{ROOT}/scripts'))
                    z.write(p, arc)
                    n += 1
        for f in DATA_JSON:
            p = f'{ROOT}/data/{f}'
            if os.path.exists(p):
                z.write(p, f'data/{f}')
                n += 1
        z.write(f'{ROOT}/download/REPRISE_PROJET.md', 'REPRISE_PROJET.md')
        z.write(f'{ROOT}/download/LISEZMOI-evaluation-projet.txt',
                'LISEZMOI-evaluation-projet.txt')
    print(f'archive : {ZIP} ({os.path.getsize(ZIP) / 1e6:.1f} Mo, {n} entrées)')
else:
    print(f'archive existante : {ZIP} ({os.path.getsize(ZIP) / 1e6:.1f} Mo)')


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


# 1) état du concept (dernière version publiée)
for _e in range(5):
    code, rec = call(BASE_RECORD)
    print(f'état du concept (essai {_e + 1}) -> {code}')
    if code == 200:
        break
    time.sleep(min(15 * (_e + 1), 60))
if code != 200:
    sys.exit('record concept introuvable')
print('dernière version :', rec.get('doi'),
      '| version :', rec.get('metadata', {}).get('version'),
      '| record id :', rec.get('id'))
REC_URL = f"https://zenodo.org/api/records/{rec['id']}"

# 2) brouillon de nouvelle version
code, resp = etape('nouvelle version', call, f'{REC_URL}/versions', 'POST',
                   codes_ok=(200, 201))
DRAFT = f'https://zenodo.org/api/records/{resp["id"]}/draft'
print('  brouillon :', resp['id'])

# 3-4-5) fichier : déclaration, contenu, commit
code, resp = etape('déclare fichier', call, f'{DRAFT}/files', 'POST',
                   payload=[{'key': KEY}], codes_ok=(200, 201, 400))
code, resp = etape('dépose contenu', curl_put_content,
                   f'{DRAFT}/files/{KEY}/content', ZIP)
print('  ', resp[:200])
code, resp = etape('commit', call, f'{DRAFT}/files/{KEY}/commit', 'POST')
fmeta = resp if isinstance(resp, dict) else {}
print('  status:', fmeta.get('status'), '| size:', fmeta.get('size'),
      '| checksum:', fmeta.get('checksum'))

# 6) métadonnées v16
prev_doi = rec.get('doi', '10.5281/zenodo.25277692')
meta = {
    'title': ('Backyard Worlds: Planet 9 — analyse des donnees publiques '
              '(tour 17 : reponse a la 5e evaluation)'),
    'publication_date': '2026-12-16',
    'description': (
        '<p>Analyse secondaire du catalogue Schneider et al. 2026 (3 006 '
        'candidates naines L/T a mouvement confirme). Cette 17e session '
        'execute les directives de la 5e evaluation independante du '
        '16/12/2026, sur les generateurs et avec verification obligatoire. '
        '(1) Bareme JWST GO Cycle 6 re-source (JDox, 20/07/2026) : Medium = '
        'plus de 50 a 130 h, acces exclusif 12 mois, 5 pages — la frontiere '
        'de 75 h datait des cycles 1-3 ; voie A retablie a ses 21 candidates '
        'confirmees, budget 91,9 h (95,5 h avec option MIRI). (2) Bug '
        'd alignement d index decouvert dans le croisement parallaxes x '
        'classement : les chiffres publies (94 progressent / 23 reculent, '
        'mediane 28) etaient des artefacts — le calcul bogu les reproduit a '
        '120/120 ; corrige par substitution par nom : 86 reculent / 33 '
        'progressent, mediane 225, maximum 1 756 ; le 9,2 sigma est '
        'reattribue (J213116 9,23 ; J011705 20,07). (3) Modele hierarchique '
        'ajuste sans coupure sur les 133 mesures DR4 reelles (38 des 171 '
        'appariements sont sans mesure) : facteur proche 1,246 vers 1,198 '
        '[1,14-1,25] — le biais de selection a 3 sigma est confirme. (4) '
        'Parallaxes DR4 des 28 primaires co-mobiles requetees a l archive '
        'ESA : 25 nouveaux ancrages dont 7 naines T (T3,5-T7,5) — sequence '
        'M_W2 etendue L0-T7,5, le caveat « aucune ancre T » est leve. (5) '
        'Couleur F444W-W2 empirique sur les 123 spectres SPHEREx recoupes '
        '(zero-point AB-Vega 3,43 plus ou moins 0,32 — hypothese +3,34 '
        'validee) et profondeur CH4 3,3 um par type : bande noire pour les Y ; '
        'S/N de typage 7-11 par element dans la bande (10-31 sigma combines '
        'a 2 h) contre environ 100 sur le continuum. (6) Mise a jour '
        'bayesienne par la non-detection SPHEREx : 12 candidates dans le '
        'domaine non retrouvees — P(Y) de J194046 passe de 0,228 a 0,160, '
        'rendement des 28 : 2,5 vers 2,1. (7) Alternative IFU NIRSpec '
        'chiffree aux courbes officielles ETC v6.0 : penalite x2,09 en flux '
        'soit 0,80 mag, probabilite dans le champ mediane 0,80 — total '
        'environ 260 h contre 91,9 : la fente S200A1 plus snapshots reste la '
        'reference. (8) Suraffirmations requalifiees : coordination = '
        'courriel prepare non envoye ; depot Zenodo = horodatage public, pas '
        'un pre-enregistrement. Rapport 39 pages avec la nouvelle section '
        '10.13 ; reponse_evaluation_2026-12-16_tour17.pdf avec tableau '
        '« affirmation, preuve, statut » et liste du non verifie ; QA : '
        'verify_stats, pdf_qa, coherence croisee 43 controles, parite FR/EN '
        '— PASS.</p>'),
    'creators': [{'person_or_org': {'type': 'personal', 'family_name': 'Lopez',
                                    'given_name': 'Alexis'},
                  'affiliations': [{'name': 'Independent analysis'}]}],
    'resource_type': {'id': 'dataset'},
    'access_right': 'open',
    'access': {'record': 'public', 'files': 'public'},
    'version': '16.0',
    'license': {'id': 'cc-by-4.0'},
    'keywords': [{'subject': 'brown dwarfs'}, {'subject': 'Backyard Worlds'},
                 {'subject': 'JWST'}, {'subject': 'Gaia DR4'},
                 {'subject': 'SPHEREx'}, {'subject': 'Y dwarfs'},
                 {'subject': 'ultracool dwarfs'}, {'subject': 'citizen science'},
                 {'subject': 'distance scale'}],
    'related_identifiers': [
        {'identifier': '10.48550/arXiv.2604.01323', 'scheme': 'doi',
         'relation_type': {'id': 'issupplementto'}},
        {'identifier': '10.5281/zenodo.24527431', 'scheme': 'doi',
         'relation_type': {'id': 'cites'}},
        {'identifier': '10.5281/zenodo.20659257', 'scheme': 'doi',
         'relation_type': {'id': 'cites'}},
        {'identifier': prev_doi, 'scheme': 'doi',
         'relation_type': {'id': 'isnewversionof'}},
    ],
    'publisher': 'Zenodo',
}
code, resp = etape('métadonnées', call, DRAFT, 'PUT', payload={'metadata': meta})
m = resp.get('metadata', {})
print('  version:', m.get('version'), '| title:', m.get('title', '')[:60])

# 7) publication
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
