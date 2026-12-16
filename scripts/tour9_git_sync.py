import os, shutil, subprocess, sys, tempfile

ROOT = '/home/z/my-project'
tok = open(f'{ROOT}/upload/token_git (1).txt', encoding='utf-8').read().strip()
if not tok:
    sys.exit('no token')
repo_url = f'https://x-access-token:{tok}@github.com/alexisfrlopez-debug/backyard-worlds-analyse.git'
tmp = tempfile.mkdtemp(prefix='bywgit')
r = subprocess.run(['git', 'clone', '--depth', '1', repo_url, tmp], capture_output=True, text=True)
if r.returncode != 0:
    print('clone failed:', r.stderr.replace(tok, '***')[-500:])
    sys.exit(1)
print('cloned to', tmp)
# copie des livrables
for name in ['download']:
    src = os.path.join(ROOT, name)
    dst = os.path.join(tmp, name)
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('README.md'))
shutil.copytree(f'{ROOT}/scripts', f'{tmp}/scripts', dirs_exist_ok=True)
os.makedirs(f'{tmp}/data', exist_ok=True)
for f in ['stats_byw.json', 'mc_summary.json', 'mc_biais_2026.json',
          'recalibration_2026.json', 'yield_bayes_2026.json', 'gaia_dr4_2026.json']:
    p = f'{ROOT}/data/{f}'
    if os.path.exists(p):
        shutil.copy2(p, f'{tmp}/data/{f}')
shutil.copy2(f'{ROOT}/download/REPRISE_PROJET.md', f'{tmp}/README.md')
subprocess.run(['git', '-C', tmp, 'add', '-A'], check=True)
msg = ('Tour 9 (15/12/2026) : reponse a l\'evaluation externe du 14/12/2026\n\n'
       '- recoupement Gaia DR4 : 120 parallaxes >= 3 sigma, deux regimes 0,89/0,50\n'
       '- recalibration conditionnelle, classement revise avec les distances Gaia\n'
       '- reference Burgasser corrigee (ApJ 982, 79), audit bibliographique\n'
       '- decalage W2 +3,34, notation Monte-Carlo, rendement Y 18 [12-23]\n'
       '- 3e epoque NIRCam en baseline, budget 75 h, note RNAAS DR4\n')
r = subprocess.run(['git', '-C', tmp, '-c', 'user.name=Alexis Lopez',
                    '-c', 'user.email=alexis@example.org', 'commit', '-m', msg],
                   capture_output=True, text=True)
print(r.stdout[-800:] if r.stdout else '', r.stderr.replace(tok, '***')[-400:] if r.stderr else '')
r = subprocess.run(['git', '-C', tmp, 'push', 'origin', 'HEAD'], capture_output=True, text=True)
if r.returncode != 0:
    print('push failed:', r.stderr.replace(tok, '***')[-600:])
else:
    print('push OK')
