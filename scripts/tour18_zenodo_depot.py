#!/usr/bin/env python3
"""Tour 18 — Dépôt Zenodo v17 : nouvelle version du concept 10.5281/zenodo.25227975.

Ce script dépose la 18e session (exécution des consignes différées du 17e
tour : J133928 arbitré, balayage DR4 des 2 915 restantes, 130 ancrages) comme
version 17.0. À n'exécuter qu'APRÈS tour17_zenodo_depot.py (v16) si les deux
sont encore en attente d'un réseau non filtré.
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
ZIP = f'{ROOT}/backyard_worlds_analyse_tour18.zip'
tok = open(f'{ROOT}/upload/zenodo.txt', encoding='utf-8').read().strip()
CTX = ssl.create_default_context()
BASE_RECORD = 'https://zenodo.org/api/records/25227975'   # concept
KEY = 'backyard_worlds_analyse_tour18.zip'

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
             "tour17_gaia_primaires_cache.json",
             "tour18_probe_reseau.json", "tour18_j133928_arbitrage.json",
             "tour18_dr4_balayage.json", "tour18_classement_130.json",
             "tour18_veille.json"]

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
              '(tour 18 : execution des consignes differrees)'),
    'publication_date': '2026-12-16',
    'description': (
        '<p>Analyse secondaire du catalogue Schneider et al. 2026 (3 006 '
        'candidates naines L/T a mouvement confirme). Cette 18e session '
        'execute les consignes differes inscrites au journal de la 17e '
        '(liste du NON verifie), sur les generateurs et avec preuve '
        'rejouable. (1) Anomalie J133928 ARBITREE : le couple '
        '(mu = 1882 +/- 174 mas/an a 11 sigma, d_J = 102 pc) donne '
        'v_tan = 910 km/s, superieur a la vitesse de liberation locale '
        '(environ 550 km/s ; P = 0,974 au Monte-Carlo) : incompatibilite '
        'distance-photometrie, pas une vitesse ; borne physique d <= 61,6 pc '
        'ou M_J = 15,5 (sous-lumineux) et couleur W1-W2 = 1,30 bleue : '
        'candidate sous-naine T du halo probable, rejoint la file '
        'metallicite ; SIMBAD et Gaia DR4 ne voient pas l objet. '
        '(2) Balayage Gaia DR4 des 2 915 candidates non requetees au '
        'tour 9 : 96 contreparties dans 2 arcsec, dont 16 seulement '
        'partagent le mouvement du candidat — 78 fortuites rejetees par '
        'incoherence de mouvement propre (dont 6 a parallaxe apparente '
        '>= 3 sigma : bruit d astrometrie de quiescents — le controle de '
        'coherence du mouvement devient obligatoire) ; 10 nouvelles '
        'parallaxes >= 3 sigma (6 >= 5), toutes L0-L4,5 <= 120 pc, toutes '
        'drapelees unreliable (G ~ 21) : le catalogue passe de 120 a 130 '
        'ancrages DR4. (3) Classement consolide sur les 130 ancrages '
        '(substitution par nom) : 91 progressent, 38 reculent, 1 stable, '
        'mediane 228 ; J213116 remonte de la 2431e a la 248e place ; '
        'top 100 : 14 vers 23 ancrages ; figures 13 regeneree et 20 '
        'nouvelle. (4) Veille : Schneider+2026 toujours non ingere dans '
        'VizieR ; depot v16 du tour 17 toujours bloque par le reseau '
        '(403 unusual traffic) — ce depot v17 est a envoyer apres v16 '
        'depuis un reseau non filtre. Rapport 42 pages avec la nouvelle '
        'section 10.14 ; reponse_evaluation_2026-12-16_tour18.pdf avec '
        'tableau consigne-preuve-statut. QA : verify_stats, pdf_qa '
        '(13 documents + porte RNAAS), verification visuelle — PASS.</p>'),
    'creators': [{'person_or_org': {'type': 'personal', 'family_name': 'Lopez',
                                    'given_name': 'Alexis'},
                  'affiliations': [{'name': 'Independent analysis'}]}],
    'resource_type': {'id': 'dataset'},
    'access_right': 'open',
    'access': {'record': 'public', 'files': 'public'},
    'version': '17.0',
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
