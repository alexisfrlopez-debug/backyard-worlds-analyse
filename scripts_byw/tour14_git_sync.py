#!/usr/bin/env python3
"""Tour 14 — Synchronisation GitHub (commit « Tour 14 — empilements P4 »).

Même protocole que le tour 13 : clonage jeton en main (jamais affiché ni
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
tmp = tempfile.mkdtemp(prefix='bywgit14')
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
          'tour14_empilement_euclid.json', 'tour14_empilement_neowise.json']:
    p = f'{ROOT}/data/{f}'
    if os.path.exists(p):
        shutil.copy2(p, f'{tmp}/data/{f}')
shutil.copy2(f'{ROOT}/download/REPRISE_PROJET.md', f'{tmp}/README.md')
subprocess.run(['git', '-C', tmp, 'add', '-A'], check=True)
msg = ("Tour 14 (16/12/2026) : empilements science gratuite (P4 differee)\n\n"
       "- action differee au 13e tour, inscrite au journal, declenchee par\n"
       "  l'auteur : recoupement des cibles dans les produits publics\n"
       "- acces sondes (tour14_probe_archives.py) : IRSA (SPHEREx DR1,\n"
       "  NEOWISE single-exposure), archive Euclid ESA et unwise.me muets ;\n"
       "  VizieR CfA + Zenodo operationnels\n"
       "- SPHEREx DR1 (produits derives, Cepeda-Arroita & Rebolo 2026 +\n"
       "  SUDA) : 251/3 086 candidates recoupees, dont 123 types spectraux\n"
       "  gratuits T4-Y1 (12 Y0/Y1), 123 spectres 102 canaux livres ;\n"
       "  zero doublon externe ; phototypage W2 valide sur n=123\n"
       "  (mediane +0,5 sous-type, 108/123 dans +/-2)\n"
       "- Euclid base Q1 : 62 candidates dans l'empreinte, 0/62 dans\n"
       "  Zerjal+ 2026 et Mohandasan+ 2026 (pipelines UCD aveugles a nos\n"
       "  movers) ; contrepartie ponctuelle de J181011 a 0,76 de la\n"
       "  position predite 2024 (Y conforme au gabarit Y0-Y1 a +0,08 mag,\n"
       "  J/H en exces 0,7-0,9, residu trajectoire 0,73, epoque implicite\n"
       "  2023,3 = visites Q1, fortuit ~7 %) : PISTE sans statut de preuve\n"
       "- NEOWISE deux epoques (AllWISE 2010,66 x CatWISE 2015,40) sur 163\n"
       "  cibles prioritaires : 129 matches fiables, 8 W2-only ancrees\n"
       "  (dont J181011), delta_W2 median -0,03 (flux stables) ; PM AllWISE\n"
       "  non fiables pour mobiles faibles — test = coherence position/PM\n"
       "- rapport 36 p. + section 10.11 + figure 18, restampe tour n. 14 ;\n"
       "  journal_empilements_science_gratuite_2026-12-16.pdf ; 3 CSV +\n"
       "  123 spectres ; verify_stats + pdf_qa + audit placeholders PASS\n"
       "- cap maintenu : le trio DDT n'a pas de spectre public, la voie A\n"
       "  reste intacte, seule la spectroscopie type")
subprocess.run(['git', '-C', tmp, 'commit', '-m', msg], check=True)
r = subprocess.run(['git', '-C', tmp, 'push'], capture_output=True, text=True)
if r.returncode != 0:
    print('push failed:', r.stderr.replace(tok, '***')[-500:])
    sys.exit(1)
h = subprocess.run(['git', '-C', tmp, 'rev-parse', '--short', 'HEAD'],
                   capture_output=True, text=True).stdout.strip()
print('push OK, commit', h)
shutil.rmtree(tmp, ignore_errors=True)
