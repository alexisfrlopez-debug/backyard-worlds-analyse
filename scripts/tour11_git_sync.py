import os, shutil, subprocess, sys, tempfile

ROOT = '/home/z/my-project'
tok = open(f'{ROOT}/upload/token_git (1).txt', encoding='utf-8').read().strip()
if not tok:
    sys.exit('no token')
repo_url = f'https://x-access-token:{tok}@github.com/alexisfrlopez-debug/backyard-worlds-analyse.git'
tmp = tempfile.mkdtemp(prefix='bywgit11')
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
          'tour10_systematiques.json', 'tour10_etc_coherence.json',
          'tour10_gnirs_dr4.json', 'tour10_yield_censure.json',
          'tour11_selection.json', 'tour11_yield_spherex.json',
          'tour11_honaker.json']:
    p = f'{ROOT}/data/{f}'
    if os.path.exists(p):
        shutil.copy2(p, f'{tmp}/data/{f}')
shutil.copy2(f'{ROOT}/download/REPRISE_PROJET.md', f'{tmp}/README.md')
subprocess.run(['git', '-C', tmp, 'add', '-A'], check=True)
msg = ("Tour 11 (15/12/2026) : reponse a la 2e evaluation independante + correction du doublon Zenodo\n\n"
       "- headline proche : x1,27 [1,19-1,30] restreint aux L0-L3 ; gap 0,89/0,79\n"
       "  explique par le drapeau DR4 (0,95 drapelees vs 0,786 propres)\n"
       "- fonction de selection Gaia G<=21 modelisee (posterior bayesien +\n"
       "  simulation Malmquist) : le facteur 2 lointain est un artefact de\n"
       "  selection -> recalibration x2 RETIREE, distances Gaia font foi\n"
       "- rendement Y recalibre sur l'etalon-or SPHEREx (22 Y litterature +\n"
       "  534 T5-T9.5) : centre 2,9 -> 4,07 ; plancher 18 retire ;\n"
       "  2 [0-6] a la limite, 4-12 en censure W1 realiste (fig. 15)\n"
       "- calendrier ESO corrige : cycles annuels, P118 cloture 22/09/2026,\n"
       "  FTC 117B 16/12/2026, premiere echeance FTC 118A (appel fevrier 2027)\n"
       "- cross-match Honaker 2026b : 1/200, aucune cible cle touchee ;\n"
       "  UCS Main+In-Progress : 1/3086 (PSO J213.3-027.3) -> 99,97 % neuf\n"
       "- J011705 (187 km/s) et J213116 (L6 a 224 pc) cibles n.1 du plan sol\n"
       "- feuille de saisie ETC JDox (42 calculs) + S/N planchers\n"
       "- Zenodo : record v9 complete et republie (version 9.0,\n"
       "  isPreviousVersionOf -> v10) ; tour 11 depose en VRAIE nouvelle\n"
       "  version du concept 10.5281/zenodo.25227975 (record 25239335) ;\n"
       "  courriel d'assistance prepare pour le concept 25224682 (410)\n"
       "- rapport 32 p. (figures 12c et 15), note RNAAS 1 499 mots,\n"
       "  propositions FR/EN + DDT reecrits, pdf_qa/verify_stats PASS")
r = subprocess.run(['git', '-C', tmp, '-c', 'user.name=Alexis Lopez',
                    '-c', 'user.email=alexis@example.org', 'commit', '-m', msg],
                   capture_output=True, text=True)
print(r.stdout[-400:] if r.stdout else '', r.stderr.replace(tok, '***')[-300:] if r.stderr else '')
r = subprocess.run(['git', '-C', tmp, 'push', 'origin', 'HEAD'], capture_output=True, text=True)
if r.returncode != 0:
    print('push failed:', r.stderr.replace(tok, '***')[-600:])
else:
    print('push OK')
