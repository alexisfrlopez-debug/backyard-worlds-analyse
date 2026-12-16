#!/usr/bin/env python3
"""Tour 18 — Synchronisation GitHub (commit « 18e session — exécution des
consignes différées »).

Même protocole que les tours 15-17 : clonage jeton en main (jamais affiché
ni commité), remplacement de download/ et scripts/, JSON data/ choisis,
README = REPRISE_PROJET.md, commit, push, nettoyage du jeton.
"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = '/home/z/my-project'
tok = open(f'{ROOT}/upload/token_git.txt', encoding='utf-8').read().strip()
if not tok:
    sys.exit('no token')
repo_url = f'https://x-access-token:{tok}@github.com/alexisfrlopez-debug/backyard-worlds-analyse.git'
tmp = tempfile.mkdtemp(prefix='bywgit18')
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
msg = ("18e session (16/12/2026) : execution des consignes differerees du 17e tour\n\n"
       "- anomalie J133928 ARBITREE : (mu 1882 +- 174 mas/an a 11 sig, d_J 102 pc)\n"
       "  donne v_tan = 910 km/s > v_lib (~550 ; P = 0,974 au MC) ; a d_W2 = 73 pc\n"
       "  : 651 km/s, encore exclu ; borne physique d <= 61,6 pc ; M_J = 15,5 a la\n"
       "  borne (sous-lumineux), couleur W1-W2 = 1,30 bleue ; SIMBAD vide, pas de\n"
       "  contrepartie Gaia DR4 (voisin quiescent a 9,98\") : incompatibilite\n"
       "  distance-photometrie, pas une vitesse ; sous-naine T du halo probable,\n"
       "  rejoint la file metallicite ; 4 passages du rapport corriges (renvoi 10.14)\n"
       "- balayage Gaia DR4 des 2 915 candidates non-requetees au tour 9 : 96\n"
       "  contreparties dans 2\", 16 ancrages PM-coherents seulement ; 78 fortuites\n"
       "  REJETEES par incoherence de mouvement propre (dont 6 a pi/sig >= 3 :\n"
       "  bruit d'astrometrie de quiescents) — le controle devient obligatoire ;\n"
       "  10 nouvelles parallaxes >= 3 sig (6 >= 5), toutes L0-L4,5 <= 120 pc,\n"
       "  toutes drapelees unreliable (G ~ 21) : catalogue 120 -> 130 ancrages\n"
       "- classement consolide sur 130 ancrages (substitution par nom) : 91/38/1,\n"
       "  mediane 228 ; J213116 remonte 2431e -> 248e ; top 100 : 14 -> 23 ancrages ;\n"
       "  figure 13 regeneree, figure 20 nouvelle ; CSV 130 lignes dedoublee-verifie\n"
       "- veille : Schneider+2026 toujours non ingere (VizieR CfA) ; Zenodo 403\n"
       "  persistant (re-teste 5+4 essais + sondes publiques) : archives v16 + v17\n"
       "  pretes avec scripts tour17/tour18_zenodo_depot.py ; IRSA TCP timeout\n"
       "- zero impact sur les listes operationnelles (28 Y, Cycle 7-21, plan sol,\n"
       "  trio DDT) — verifie\n"
       "- rapport 42 pages : nouvelle section 10.14 + figure 20 ;\n"
       "  reponse_evaluation_2026-12-16_tour18.pdf (tableau consigne-preuve-statut)\n"
       "- QA : verify_stats.py PASS (+ section tour 18), pdf_qa.py PASS (13\n"
       "  documents + porte RNAAS 1 495 mots), QA visuelle PASS (faux positif 60\n"
       "  dpi ecarte a 110 dpi, protocole du 8e tour)\n"
       "- fichiers nouveaux : byw_j133928_arbitrage.csv, byw_gaia_dr4_balayage_\n"
       "  complet.csv, 20_dr4_balayage_complet.png + 5 JSON tour18 ; scripts\n"
       "  tour18_*.py ; LISEZMOI + REPRISE restampes 18e session")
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
