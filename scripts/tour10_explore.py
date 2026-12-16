"""Exploration rapide pour calibrer les analyses du tour 10."""
import csv
import json

import numpy as np

ROOT = '/home/z/my-project'
CSV = f'{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv'

with open(CSV, encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))

def fl(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None

# ancres >= 3 sigma
a3 = [r for r in rows if r['parallax_3sigma'] == 'True']
a5 = [r for r in rows if r['parallax_5sigma'] == 'True']
print('total lignes:', len(rows), '| >=3σ:', len(a3), '| >=5σ:', len(a5))

near = [r for r in a3 if fl(r['dist_gaia_pc']) <= 120]
far = [r for r in a3 if fl(r['dist_gaia_pc']) > 120]
print('proches (d_gaia<=120):', len(near), '| lointaines:', len(far))
near_ph = [r for r in a3 if fl(r['dist_est_pc']) <= 120]
far_ph = [r for r in a3 if fl(r['dist_est_pc']) > 120]
print('proches (d_phot<=120):', len(near_ph), '| lointaines(d_phot):', len(far_ph))

def med(x):
    return float(np.median(x))

rn = [fl(r['rapport_dist_phot_gaia']) for r in near]
rf = [fl(r['rapport_dist_phot_gaia']) for r in far]
print('rapport médian proche: %.3f  [68%%: %.3f-%.3f]' % (
    med(rn), np.percentile(rn, 16), np.percentile(rn, 84)))
print('rapport médian lointain: %.3f  [68%%: %.3f-%.3f]' % (
    med(rf), np.percentile(rf, 16), np.percentile(rf, 84)))

# sous-échantillon propre (sans drapeau unreliable)
clean = [r for r in a3 if r['unreliable_astrometry'] == 'False']
cn = [r for r in clean if fl(r['dist_est_pc']) <= 120]
cf = [r for r in clean if fl(r['dist_est_pc']) > 120]
print('sans drapeau:', len(clean), '| dont proches:', len(cn), '| lointaines:', len(cf))
rcn = [fl(r['rapport_dist_phot_gaia']) for r in cn]
rcf = [fl(r['rapport_dist_phot_gaia']) for r in cf]
if rcn:
    print('  propre proche: %.3f [%.3f-%.3f] n=%d' % (
        med(rcn), np.percentile(rcn, 16), np.percentile(rcn, 84), len(rcn)))
if rcf:
    print('  propre lointain: %.3f [%.3f-%.3f] n=%d' % (
        med(rcf), np.percentile(rcf, 16), np.percentile(rcf, 84), len(rcf)))
    print('  noms lointaines propres:', [r['nom'] for r in cf])

# avec drapeau
flagged = [r for r in a3 if r['unreliable_astrometry'] == 'True']
print('avec drapeau:', len(flagged), '=>', round(100*len(flagged)/len(a3)), '%')

# file chaude DR4
hot = [r for r in a3 if (fl(r['vtan_gaia_km_s']) or 0) > 100]
print('\nvtan > 100 km/s (>=3σ):', len(hot))
hot.sort(key=lambda r: -(fl(r['vtan_gaia_km_s']) or 0))
for r in hot:
    print('  %-28s %-6s G=%.2f d_phot=%5.0f d_gaia=%5.1f rap=%.2f vt=%5.1f ruwe=%.2f flag=%s' % (
        r['nom'], r['type_spectral'], fl(r['G_gaia']) or -1, fl(r['dist_est_pc']) or -1,
        fl(r['dist_gaia_pc']) or -1, fl(r['rapport_dist_phot_gaia']) or -1,
        fl(r['vtan_gaia_km_s']) or -1, fl(r['ruwe']) or -1, r['unreliable_astrometry']))

# les 7 de la file métallicité
import csv as _c
with open(f'{ROOT}/download/donnees/byw_metallicite_7_candidates.csv', encoding='utf-8-sig') as f:
    m7 = list(_c.DictReader(f))
n7 = {r['nom'] for r in m7}
print('\nles 7 dans la liste chaude ?', {r['nom']: any(r['nom'] == h['nom'] for h in hot) for r in m7})
print('nouveaux chauds DR4:', [h['nom'] for h in hot if h['nom'] not in n7])

# biais parallaxe appliqué ?
print('\nparallax_bias_mas exemples:', [r['parallax_bias_mas'] for r in a3[:3]])

# sélection : types spectraux des ancrages vs catalogue
with open(f'{ROOT}/download/donnees/byw_candidates_LT_2026.csv', encoding='utf-8-sig') as f:
    cat = list(_c.DictReader(f))
spt_all = [fl(r['spt_num']) if 'spt_num' in r else None for r in cat]
print('colonnes catalogue:', list(cat[0].keys())[:8], '...')
