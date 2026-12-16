import os, shutil, subprocess, sys, tempfile

ROOT = '/home/z/my-project'
tok = open(f'{ROOT}/upload/token_git (1).txt', encoding='utf-8').read().strip()
if not tok:
    sys.exit('no token')
repo_url = f'https://x-access-token:{tok}@github.com/alexisfrlopez-debug/backyard-worlds-analyse.git'
tmp = tempfile.mkdtemp(prefix='bywgit13')
r = subprocess.run(['git', 'clone', '--depth', '1', repo_url, tmp], capture_output=True, text=True)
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
          'tour12_champs_references.json']:
    p = f'{ROOT}/data/{f}'
    if os.path.exists(p):
        shutil.copy2(p, f'{tmp}/data/{f}')
shutil.copy2(f'{ROOT}/download/REPRISE_PROJET.md', f'{tmp}/README.md')
subprocess.run(['git', '-C', tmp, 'add', '-A'], check=True)
msg = ("Tour 13 (16/12/2026) : reponse a la 4e evaluation independante\n\n"
       "- corpus evalue dans son etat du 10e tour (decompte 'dix tours' du\n"
       "  LISEZMOI d'alors) : 7 faiblesses deja traitees aux tours 11-12,\n"
       "  4 restees ouvertes corrigees a la source (CSV + archive Gaia)\n"
       "- RUWE median du noyau 7 : recalcul 1,035 -> publie 1,04 (plan sol ;\n"
       "  l'enonce '1,07' divergeait, valeurs individuelles exactes)\n"
       "- J192402 : l'erreur DR3 (+-2,72) etait copiee depuis la DR4 ;\n"
       "  archive Gaia ESA (TAP) : DR3 16,941 +- 3,355 mas ; DR4 2,468 +-\n"
       "  2,721 mas ; corrige dans rapport, note RNAAS et reponse tour 9\n"
       "- direction du biais W2 redressee : l'ancien +3,0 surestimait les\n"
       "  flux de ~37 % (la correction les reduit de 27 %, rapport 0,73)\n"
       "- figure 1 : graduation jusqu'a 'T9,5', limite du dictionnaire\n"
       "  (38 objets T8,5-T9,5, aucun au-dela) — les 'bins T10/T11'\n"
       "  etaient un defaut d'etiquetage ; figures 1 et 4 regenerees\n"
       "- coherence croisee tour13_coherence.py : 23 controles sur les\n"
       "  7 PDF, PASS ; pdf_qa + verify_stats PASS ; rapport 34 p. +\n"
       "  section 10.10 ; journal reponse_evaluation_2026-12-16_tour13.pdf\n"
       "- Zenodo : v12 publiee apres l'incident de service\n"
       "  (10.5281/zenodo.25254331, md5 818cbc75fe6613a2767d57bb20291cb9)\n"
       "  et v13 publiee : 10.5281/zenodo.25262439 — concept a citer\n"
       "  10.5281/zenodo.25227975\n"
       "- science gratuite (empilements SPHEREx DR1/NEOWISE/Euclid DR1)\n"
       "  differree et inscrite au journal ; note RNAAS toujours\n"
       "  conditionnelle a un spectre test ; LISEZMOI + REPRISE restampes\n"
       "  13e tour ; dossier Drive resynchronise")
subprocess.run(['git', '-C', tmp, 'commit', '-m', msg], check=True)
r = subprocess.run(['git', '-C', tmp, 'push'], capture_output=True, text=True)
if r.returncode != 0:
    print('push failed:', r.stderr.replace(tok, '***')[-500:])
    sys.exit(1)
h = subprocess.run(['git', '-C', tmp, 'rev-parse', '--short', 'HEAD'],
                   capture_output=True, text=True).stdout.strip()
print('push OK, commit', h)
shutil.rmtree(tmp, ignore_errors=True)
