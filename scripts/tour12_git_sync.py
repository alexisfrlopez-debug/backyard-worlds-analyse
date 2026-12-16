import os, shutil, subprocess, sys, tempfile

ROOT = '/home/z/my-project'
tok = open(f'{ROOT}/upload/token_git (1).txt', encoding='utf-8').read().strip()
if not tok:
    sys.exit('no token')
repo_url = f'https://x-access-token:{tok}@github.com/alexisfrlopez-debug/backyard-worlds-analyse.git'
tmp = tempfile.mkdtemp(prefix='bywgit12')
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
shutil.copy2(f'{ROOT}/work/REPRISE_PROJET.md', f'{tmp}/README.md')
subprocess.run(['git', '-C', tmp, 'add', '-A'], check=True)
msg = ("Tour 12 (16/12/2026) : reponse a la 3e evaluation independante\n\n"
       "- modele hierarchique bayesien du rapport d_phot/d_Gaia (emcee,\n"
       "  erreurs de parallaxe DR4 propagees, cassure AJUSTEE 112 pc\n"
       "  [100-124], le seuil fixe 120 pc valide a posteriori) ; amplitude\n"
       "  reconciliee x1,25 [1,19-1,31], intervalle publie x1,12-1,28 ;\n"
       "  decalage des ancrages drapeautes quantifie x1,18 (fig. 16)\n"
       "- note RNAAS reecrite et CONDITIONNELLE a un spectre test\n"
       "  (GNIRS 2027B J011705/J213116 ou archives BYW) ; anecdote Honaker\n"
       "  J110428 (L3 au spectre contre L6 en phototype) citee\n"
       "- acquisition W2-only resolue : snapshot NIRCam F444W + pointage\n"
       "  aveugle reference (67 mas Sohn 2026, >= 93 % de capture,\n"
       "  contingence budgetee) ; WATA-CLEAR en alternative (precedent\n"
       "  WISE 0855) ; champs de reference Gaia verifies 28/28\n"
       "  (mediane 32 etoiles G<=21,5)\n"
       "- voie B : 4 epoques phasees sur le facteur de parallaxe\n"
       "  (sigma_pi = 8 mas, 5 ddl, parallaxe 4-12 sigma a 10-30 pc)\n"
       "- liste spectroscopique resserree aux 15 premieres du modele\n"
       "  recalibre (exception J162509 Y0-SPHEREx ; symetrique J010951 T8\n"
       "  exclue) ; budget 73,3 h <= 75 h avec snapshots et contingence\n"
       "- ETC : ancre du tour 10 REPAREE (AB 24,5 = repere JDox ; l'erreur\n"
       "  etait la loi S/N ~ F.racine(t) hors regime limite par la source) ;\n"
       "  budget de bruit par cible publie ; DDT corrigee 28,5-50,1 uJy ;\n"
       "  feuille JDox 73 lignes (15 spectro + 43 imagerie + 15 TA)\n"
       "- rendement : calibration publiee (fiabilite 6 bandes + validation\n"
       "  croisee 5-folds, AUC out 0,916 ; fig. 17) ; P(Y) par candidate\n"
       "  REGENERES (le CSV portait les valeurs du 9e tour)\n"
       "- DDT refondee : pilote de validation du modele de rendement\n"
       "  (1 [0-3] Y attendues), argument priorite retire, ~12 h\n"
       "- plan de reduction/retrieval ajoute ; protocole d'anonymisation ;\n"
       "  derives corrigees (3->1 champ en attente, LISEZMOI, Drive)\n"
       "- courriel de coordination BYW (EN) livre ; rapport 34 p. (S 10.9,\n"
       "  figures 16-17) ; propositions FR 11 p. / EN 12 p. ; pdf_qa et\n"
       "  verify_stats PASS (sections tour 12)")
r = subprocess.run(['git', '-C', tmp, '-c', 'user.name=Alexis Lopez',
                    '-c', 'user.email=alexis@example.org', 'commit', '-m', msg],
                   capture_output=True, text=True)
print(r.stdout[-400:] if r.stdout else '', r.stderr.replace(tok, '***')[-300:] if r.stderr else '')
r = subprocess.run(['git', '-C', tmp, 'push', 'origin', 'HEAD'], capture_output=True, text=True)
if r.returncode != 0:
    print('push failed:', r.stderr.replace(tok, '***')[-600:])
else:
    print('poussé :', subprocess.run(['git', '-C', tmp, 'log', '-1', '--oneline'],
                                     capture_output=True, text=True).stdout.strip())
shutil.rmtree(tmp, ignore_errors=True)
