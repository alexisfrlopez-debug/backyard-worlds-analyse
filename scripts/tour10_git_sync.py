import os, shutil, subprocess, sys, tempfile

ROOT = '/home/z/my-project'
tok = open(f'{ROOT}/upload/token_git (1).txt', encoding='utf-8').read().strip()
if not tok:
    sys.exit('no token')
repo_url = f'https://x-access-token:{tok}@github.com/alexisfrlopez-debug/backyard-worlds-analyse.git'
tmp = tempfile.mkdtemp(prefix='bywgit10')
r = subprocess.run(['git', 'clone', '--depth', '1', repo_url, tmp], capture_output=True, text=True)
if r.returncode != 0:
    print('clone failed:', r.stderr.replace(tok, '***')[-500:])
    sys.exit(1)
print('cloned to', tmp)
# livrables
src = os.path.join(ROOT, 'download')
dst = os.path.join(tmp, 'download')
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(src, dst, ignore=shutil.ignore_patterns('README.md'))
shutil.copytree(f'{ROOT}/scripts', f'{tmp}/scripts', dirs_exist_ok=True)
os.makedirs(f'{tmp}/data', exist_ok=True)
for f in ['stats_byw.json', 'mc_summary.json', 'mc_biais_2026.json',
          'recalibration_2026.json', 'yield_bayes_2026.json', 'gaia_dr4_2026.json',
          'tour10_systematiques.json', 'tour10_etc_coherence.json',
          'tour10_gnirs_dr4.json', 'tour10_yield_censure.json']:
    p = f'{ROOT}/data/{f}'
    if os.path.exists(p):
        shutil.copy2(p, f'{tmp}/data/{f}')
shutil.copy2(f'{ROOT}/download/REPRISE_PROJET.md', f'{tmp}/README.md')
subprocess.run(['git', '-C', tmp, 'add', '-A'], check=True)
msg = ("Tour 10 (15/12/2026) : reponse a l'evaluation independante du 15/12 (Qwen)\n\n"
       "- 75 h = frontiere Medium/Large (pas un plafond) : budget honnete 72,6 h\n"
       "  (A 52,5 + B 12,6 + C 7,5 - trois suivis, C taillonne 9,9 supprime)\n"
       "- controle de coherence ETC repare : modele ~2 mag sous JDox, S/N = planchers\n"
       "- resultats DR4 durcis : sous-echillon propre 0,79/0,48 (les regimes survivent),\n"
       "  Lutz-Kelker 0,78/0,41, point zero +/-0,02 mas <= 0,001, selection L0-L3 87,5 %\n"
       "- plan sol reconcilie DR4 : 15 chaudes = noyau 2027B (7) + extension 2028A (8)\n"
       "- 'inedites' retire : 3 spectres SPHEREx existants (Cepeda-Arroita & Rebolo 2026)\n"
       "- argument DDT recentre sur SPHEREx 3-5 um ; Euclid/LSST aveugles aux W2-only\n"
       "- rendement Y censure traitee (plancher 18 [12-23], scenarios 21-23) +\n"
       "  validation empirique sur les 3 candidates SPHEREx-typées\n"
       "- titre RNAAS adouci (Real retire), 1 496 mots, decoupage dGaia\n"
       "- references ajoutees : arXiv 2611.37777, 2611.35138, 2612.08216\n"
       "- rapport restampe tour 10 ; rapport 30 p., QA pdf_qa/verify_stats/audit PASS\n")
r = subprocess.run(['git', '-C', tmp, '-c', 'user.name=Alexis Lopez',
                    '-c', 'user.email=alexis@example.org', 'commit', '-m', msg],
                   capture_output=True, text=True)
print(r.stdout[-500:] if r.stdout else '', r.stderr.replace(tok, '***')[-300:] if r.stderr else '')
r = subprocess.run(['git', '-C', tmp, 'push', 'origin', 'HEAD'], capture_output=True, text=True)
if r.returncode != 0:
    print('push failed:', r.stderr.replace(tok, '***')[-600:])
else:
    print('push OK')
