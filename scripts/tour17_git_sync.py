#!/usr/bin/env python3
"""Tour 17 — Synchronisation GitHub (commit « 17e session — réponse à la
5e évaluation »).

Même protocole que les tours 15-16 : clonage jeton en main (jamais affiché
ni commité), remplacement de download/ et scripts/, JSON data/ choisis,
README = REPRISE_PROJET.md, commit, push, nettoyage du jeton.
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
tmp = tempfile.mkdtemp(prefix='bywgit17')
r = subprocess.run(['git', 'clone', '--depth', '1', repo_url, tmp],
                   capture_output=True, text=True)
if r.returncode != 0:
    print('clone failed:', r.stderr.replace(tok, '***')[-500:])
    sys.exit(1)
print('cloned to', tmp)
# le jeton reste dans .git/config du clone temporaire le temps du push ;
# le repertoire est detruit a la fin (shutil.rmtree) — jamais affiche.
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
          'tour14_vizier_tables.json', 'tour14_decouverte.json',
          'tour14_empilement_spherex.json', 'tour14_empilement_euclid.json',
          'tour14_empilement_neowise.json',
          'tour15_probe_archives.json', 'tour15_probe_archives2.json',
          'tour15_veille_catalogues.json', 'tour15_zenodo_inspections.json',
          'tour15_essai_recoupement.json',
          'tour17_programme.json', 'tour17_hierarchique_171.json',
          'tour17_comobiles.json', 'tour17_spherex_couleur.json',
          'tour17_spherex_completude.json', 'tour17_ifu_alternative.json',
          'tour17_gaia_primaires_cache.json']:
    p = f'{ROOT}/data/{f}'
    if os.path.exists(p):
        shutil.copy2(p, f'{tmp}/data/{f}')
shutil.copy2(f'{ROOT}/download/REPRISE_PROJET.md', f'{tmp}/README.md')
subprocess.run(['git', '-C', tmp, 'add', '-A'], check=True)
msg = ("17e session (16/12/2026) : reponse a la 5e evaluation\n\n"
       "- directive A : bareme GO Cycle 6 re-source (JDox 20/07/2026 :\n"
       "  Medium > 50-130 h, 12 mois, 5 pages) -> voie A retablie a 21 cibles,\n"
       "  budget 91,9 h (95,5 +MIRI) ; propositions FR/EN, rapport, phase1,\n"
       "  couvertures regenerees (73,3/72,6 h -> traces historiques datees)\n"
       "- directive D2 : BUG d'alignement d'index pandas dans tour9_classement_\n"
       "  dr4.py corrig a la source (substitution par nom) : les chiffres 94/23/3\n"
       "  publies etaient des artefacts (le calcul bogu les reproduit a 120/120) ;\n"
       "  corrige : 86 reculent / 33 progressent / 1 stable, mediane 225, max\n"
       "  1756, top 100 : 6 -> 11 ; 9,2 reattribu a J213116 (J011705 = 20,1 sig)\n"
       "- directive D1 : fit hierarchique sans coupure (133 mesures DR4 reelles,\n"
       "  38 sans mesure documentees) : facteur proche 1,246 -> 1,198 [1,14-1,25]\n"
       "  - le biais de selection a 3 sig est confirme ; note RNAAS mise a jour\n"
       "  (1 495 mots <= 1 500 au compteur PDF)\n"
       "- directive D3 : 28 primaires K/M requetees a l'archive Gaia ESA -> 25\n"
       "  nouveaux ancrages dont 7 naines T (T3,5-T7,5) : sequence M_W2 etendue\n"
       "  L0-T7,5, caveat 'aucune ancre T' leve ; binaires rouge-rouge honnetes\n"
       "  (17/18 sans parallaxe)\n"
       "- directive D4 : couleur F444W-W2 empirique sur 123 spectres SPHEREx\n"
       "  (zero-point 3,43 +- 0,32, hypothese +3,34 validee) + profondeur CH4\n"
       "  3,3 um par type + S/N de typage 7-11/element (10-31 sig combines) ;\n"
       "  +/-0,6 mag devient scatter mesure 0,32\n"
       "- directive D5 : 12 candidates dans le domaine SPHEREx non retrouvees\n"
       "  -> P(Y) J194046 0,228 -> 0,160, rendement 2,5 -> 2,1 (completude =\n"
       "  hypothese documentee)\n"
       "- directive F : IFU chiffree aux chiffres OFFICIELS ETC v6.0 (x2,09 en\n"
       "  flux = 0,80 mag, P champ mediane 0,80) : total ~260 h vs 91,9 -> la\n"
       "  fente S200A1 + snapshots reste la reference\n"
       "- directive B : 7 derives purgees (72,6 h, 11-Hour, three-epoch, tableau\n"
       "  FR/EN desynchronise, phrase dupliquee S2, 22 ancrages/parallaxes)\n"
       "- directive C : 'coordination engagee' -> courriel prepare non envoye ;\n"
       "  'pre-enregistrement' -> horodatage\n"
       "- rapport : nouvelle section 10.13, conclusion repositionnee apres\n"
       "  10.12, 39 pages ; reponse_evaluation_2026-12-16_tour17.pdf avec\n"
       "  tableau affirmation -> preuve -> statut et liste du NON verifie\n"
       "- QA : verify_stats.py PASS, pdf_qa.py PASS, coherence croisee etendue\n"
       "  43 controles PASS, parite FR/EN PASS, controle geometrique 12 PDF PASS\n"
       "- fichiers nouveaux : byw_cycle7_liste_tour17.csv, byw_comobiles_\n"
       "  parallaxes.csv, byw_spherex_couleur_type.csv, byw_spherex_completude_\n"
       "  PY.csv + 6 JSON tour17 ; scripts tour17_*.py")
r = subprocess.run(['git', '-C', tmp, 'commit', '-m', msg],
                   capture_output=True, text=True)
print(r.stdout[-400:] or r.stderr[-400:])
r = subprocess.run(['git', '-C', tmp, 'push'], capture_output=True, text=True)
if r.returncode != 0:
    print('push failed:', r.stderr.replace(tok, '***')[-500:])
    sys.exit(1)
print('push OK')
shutil.rmtree(tmp, ignore_errors=True)
print('nettoyé :', tmp)
