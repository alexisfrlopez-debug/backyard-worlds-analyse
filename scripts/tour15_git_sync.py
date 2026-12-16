#!/usr/bin/env python3
"""Tour 15 — Synchronisation GitHub (commit « Tour 15 — suites des empilements »).

Même protocole que le tour 14 : clonage jeton en main (jamais affiché ni
commité), remplacement de download/ et scripts/, JSON data/, README =
REPRISE_PROJET.md, commit, push. Les 123 spectres SPHEREx livrés sont inclus.
"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = '/home/z/my-project'
tok = open(f'{ROOT}/upload/token_git (1).txt', encoding='utf-8').read().strip()
if not tok:
    sys.exit('no token')
repo_url = f'https://x-access-token:{tok}@github.com/alexisfrlopez-debug/backyard-worlds-analyse.git'
tmp = tempfile.mkdtemp(prefix='bywgit15')
r = subprocess.run(['git', 'clone', '--depth', '1', repo_url, tmp],
                   capture_output=True, text=True)
if r.returncode != 0:
    print('clone failed:', r.stderr.replace(tok, '***')[-500:])
    sys.exit(1)
print('cloned to', tmp)
src = os.path.join(ROOT, 'download')
dst = os.path.join(tmp, 'download')
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(src, dst, ignore=shutil.ignore_patterns('README.md'))
shutil.copytree(f'{ROOT}/scripts', f'{tmp}/scripts', dirs_exist_ok=True,
                ignore=shutil.ignore_patterns('__pycache__'))
os.makedirs(f'{tmp}/data', exist_ok=True)
for f in ['stats_byw.json', 'mc_summary.json', 'mc_biais_2026.json',
          'recalibration_2026.json', 'yield_bayes_2026.json', 'gaia_dr4_2026.json',
          'mast_pending_t8.json',
          'tour10_systematiques.json', 'tour10_etc_coherence.json',
          'tour10_gnirs_dr4.json', 'tour10_yield_censure.json',
          'tour11_selection.json', 'tour11_yield_spherex.json',
          'tour11_honaker.json',
          'tour12_hierarchical.json', 'tour12_parallax_epochs.json',
          'tour12_programme.json', 'tour12_etc_reconcile.json',
          'tour12_yield_calibration.json', 'tour12_yield_regen.json',
          'tour12_champs_references.json',
          'tour14_probe_archives.json', 'tour14_decouverte.json',
          'tour14_vizier_tables.json', 'tour14_empilement_spherex.json',
          'tour14_empilement_euclid.json', 'tour14_empilement_neowise.json',
          'tour15_probe_archives.json', 'tour15_probe_archives2.json',
          'tour15_veille_catalogues.json',
          'tour15_zenodo_inspections.json',
          'tour15_essai_recoupement.json']:
    p = f'{ROOT}/data/{f}'
    if os.path.exists(p):
        shutil.copy2(p, f'{tmp}/data/{f}')
shutil.copy2(f'{ROOT}/download/REPRISE_PROJET.md', f'{tmp}/README.md')
subprocess.run(['git', '-C', tmp, 'add', '-A'], check=True)
msg = ("Tour 15 (16/12/2026) : suites des empilements — re-sondage et veille\n\n"
       "- execution des \"limites inscrites au journal\" du 14e tour\n"
       "- re-sondage par vraies requetes ADQL POST : IRSA toujours filtre\n"
       "  par l'environnement (DNS resolu, TCP timeout) ; l'archive Euclid\n"
       "  ESA a migre (COSMOS + Euclid Data Space sur compte) ; VizieR CfA\n"
       "  operationnel, aucun nouveau catalogue UCD\n"
       "- decouverte : les produits attendus sont desormais PUBLICS sur\n"
       "  IRSA — Euclid DR1 MER Wide 10.26131/IRSA673 / MER Deep\n"
       "  10.26131/IRSA675, spectres SPHEREx DR1+QR3 (IRSA678, IRSA662),\n"
       "  unTimely 2010-2020 (IRSA580) — contrainte = environnement seul\n"
       "- veille : depot independant Essai (2026), Zenodo\n"
       "  10.5281/zenodo.25244354 (15/12/2026) — six UCD Euclid DR1 x\n"
       "  CatWISE2020 x SPHEREx ; recoupement rejouable : 0/6 dans nos\n"
       "  3 086 et 0/6 dans Cepeda (976/596), SUDA (1 675), UltracoolSheet\n"
       "  v2.1.0 (re-telechargee) — plus proche entree 229,4 arcsec :\n"
       "  aucune preemption, fenetre W2 16,4-17,2 x pm 80-236 mas/an\n"
       "  deja activement minee (argument DDT renforce par un exemple date)\n"
       "- Dominguez-Tagle+ 2026 : catalogue spectroscopique toujours non\n"
       "  depose (VizieR/Zenodo/arXiv verifies) ; depots adjacents Tsilia+\n"
       "  23/11 et Sedighi+ 08/06 sans catalogues ; table SIR d'IRSA =\n"
       "  voie de reconstitution\n"
       "- reparation : double numerotage des legendes des figures 16-18 du\n"
       "  rapport depuis le 12e tour corrige sur le generateur\n"
       "- rapport 38 p. + section 10.12 + figure 19, restampe 15e session ;\n"
       "  journal_suites_empilements_2026-12-16.pdf ; byw_essai2026_recoupement.csv ;\n"
       "  verify_stats + pdf_qa (12 documents) + audit placeholders PASS ;\n"
       "  QA visuelle VLM PASS (protocole 60/110 dpi du 8e tour)\n"
       "- Zenodo v15 publiee : 10.5281/zenodo.25277692 (concept\n"
       "  10.5281/zenodo.25227975, 378 fichiers, 13,1 Mo)\n"
       "- cap maintenu : seule la spectroscopie type")
subprocess.run(['git', '-C', tmp, 'commit', '-m', msg], check=True)
r = subprocess.run(['git', '-C', tmp, 'push'], capture_output=True, text=True)
if r.returncode != 0:
    print('push failed:', r.stderr.replace(tok, '***')[-500:])
    sys.exit(1)
h = subprocess.run(['git', '-C', tmp, 'rev-parse', '--short', 'HEAD'],
                   capture_output=True, text=True).stdout.strip()
print('push OK, commit', h)
shutil.rmtree(tmp, ignore_errors=True)
