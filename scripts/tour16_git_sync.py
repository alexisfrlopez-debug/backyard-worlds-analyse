#!/usr/bin/env python3
"""Tour 16 — Synchronisation GitHub (commit « 16e session — dossier
d'évaluation en 5 documents »).

Même protocole que le tour 15 : clonage jeton en main (jamais affiché ni
commité), remplacement de download/ et scripts/, JSON data/, README =
REPRISE_PROJET.md, commit, push.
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
tmp = tempfile.mkdtemp(prefix='bywgit16')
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
shutil.copy2(f'{ROOT}/work/repo/download/REPRISE_PROJET.md', f'{tmp}/README.md')
subprocess.run(['git', '-C', tmp, 'add', '-A'], check=True)
msg = ("16e session (16/12/2026) : dossier d'évaluation regroupé en 5 documents\n\n"
       "- demande de l'auteur : seulement 5 documents a donner a l'evaluateur\n"
       "- les 15 PDF du dossier Drive d'evaluation + le courriel BYW (txt)\n"
       "  regroupes en 5 documents A4 avec couverture et sommaire pagine\n"
       "  (generateur tour16_fusion_dossier.py, style Playfair/Inter des\n"
       "  couvertures du projet) :\n"
       "  01_reponses_evaluations_journaux_execution.pdf (32 p. — reponse\n"
       "    externe t7-8, chaine t9-t13, journaux empilements + suites)\n"
       "  02_rapport_analyse_note_rnaas.pdf (43 p.)\n"
       "  03_proposition_jwst_cycle7_fr_en.pdf (25 p. — FR 11 p. + EN 12 p.)\n"
       "  04_demandes_temps_ddt_2027_plan_sol.pdf (13 p.)\n"
       "  05_preparation_phase1_coordination.pdf (11 p. — phase 1 + courriel\n"
       "    BYW compose en annexe PDF, 2 p.)\n"
       "- reponse_evaluation_externe.pdf (t7-8) rapatrie de Drive vers\n"
       "  download/ pour la fusion ; LISEZMOI reecrit (structure 5 documents\n"
       "  + correspondance d'origine) ; REPRISE restampée 16e session\n"
       "- dossier Drive d'evaluation reduit aux 5 PDF + LISEZMOI : les\n"
       "  originaux et les doublons (ancien t9 76,7 Ko, LISEZMOI stub\n"
       "  1,2 Ko, stub REPRISE 9,7 Ko) sont mis a la corbeille dans ce\n"
       "  dossier uniquement ; le dossier parent, GitHub et Zenodo v15\n"
       "  conservent tout (pas de nouvelle version Zenodo : la fusion\n"
       "  n'ajoute pas de contenu scientifique)\n"
       "- QA : decompte des pages, 1re page de chaque partie comparee a\n"
       "  l'original (pdftotext), audit placeholders, QA visuelle VLM PASS\n"
       "  (couvertures, sommaires, annexe courriel)")
subprocess.run(['git', '-C', tmp, 'commit', '-m', msg], check=True)
r = subprocess.run(['git', '-C', tmp, 'push'], capture_output=True, text=True)
if r.returncode != 0:
    print('push failed:', r.stderr.replace(tok, '***')[-500:])
    sys.exit(1)
h = subprocess.run(['git', '-C', tmp, 'rev-parse', '--short', 'HEAD'],
                   capture_output=True, text=True).stdout.strip()
print('push OK, commit', h)
shutil.rmtree(tmp, ignore_errors=True)
