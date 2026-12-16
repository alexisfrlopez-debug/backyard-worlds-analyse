"""Tour 10 — Réconciliation du plan sol avec Gaia DR4 (suggestion n°4).

Le plan GNIRS du 9ᵉ tour parlait encore de 22 parallaxes DR3 (7 chaudes) et
de « Gaia DR4 dont la publication est annoncée pour décembre 2026 ». Ce script
reconstruit la file « métallicité » à partir de DR4 (120 ancres, 15 chaudes à
v_tan > 100 km/s), la joint au catalogue pour les magnitudes J, et sépare :
  - noyau 2027B : les 7 candidates DR3 historiques (J ≤ 17,2, RUWE sain) ;
  - extension DR4 : les 8 nouvelles chaudes DR4 (fenêtre 2028A).

Sorties :
  download/donnees/byw_metallicite_file_dr4.csv  (15 chaudes, noyau+extension)
  data/tour10_gnirs_dr4.json                     (chiffres pour le générateur)
"""
import csv
import math
import json

import numpy as np

ROOT = '/home/z/my-project'
CSV = f'{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv'
CAT = f'{ROOT}/download/donnees/byw_candidates_LT_2026.csv'
CSV7 = f'{ROOT}/download/donnees/byw_metallicite_7_candidates.csv'
OUT_CSV = f'{ROOT}/download/donnees/byw_metallicite_file_dr4.csv'
OUT_JSON = f'{ROOT}/data/tour10_gnirs_dr4.json'


def fl(x, default=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


with open(CSV, encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))
with open(CAT, encoding='utf-8-sig') as f:
    cat = {r['nom']: r for r in csv.DictReader(f)}
with open(CSV7, encoding='utf-8-sig') as f:
    m7 = [r['nom'] for r in csv.DictReader(f)]

a3 = [r for r in rows if r['parallax_3sigma'] == 'True']
hot = [r for r in a3 if (fl(r['vtan_gaia_km_s']) or 0) > 100]
hot.sort(key=lambda r: -fl(r['vtan_gaia_km_s']))

out_rows = []
for r in hot:
    c = cat.get(r['nom'], {})
    ra0, dec0 = fl(r['ra_deg']), fl(r['dec_deg'])
    pmra, pmdec = fl(r['gaia_pmra_mas_an']) or 0.0, fl(r['gaia_pmdec_mas_an']) or 0.0
    epochs = {}
    for yr in (2026.5, 2027.5, 2028.5):
        dt = yr - 2016.0
        # propagation linéaire : RA en tenant compte de cos(dec), Dec linéaire
        ra_t = ra0 + (pmra / 3.6e6) / math.cos(math.radians(dec0)) * dt
        dec_t = dec0 + (pmdec / 3.6e6) * dt
        epochs['%.1f' % yr] = (ra_t, dec_t)
    d = {
        'nom': r['nom'],
        'file': 'noyau 2027B' if r['nom'] in m7 else 'extension DR4 (2028A)',
        'type_spectral': r['type_spectral'],
        'spt_num': fl(r['spt_num']),
        'ra_deg': fl(r['ra_deg']),
        'dec_deg': fl(r['dec_deg']),
        'dec_deg_txt': ('%+.1f' % fl(r['dec_deg'])),
        'G_gaia': fl(r['G_gaia']),
        'J': fl(c.get('J'), '') if c.get('J') else None,
        'W2': fl(c.get('W2'), '') if c.get('W2') else None,
        'decouvreurs_noms': c.get('decouvreurs_noms', ''),
        'gaia_pmra_mas_an': fl(r['gaia_pmra_mas_an']),
        'gaia_pmdec_mas_an': fl(r['gaia_pmdec_mas_an']),
        'parallax_corr_mas': fl(r['parallax_corr_mas']),
        'e_parallax_mas': fl(r['e_parallax_mas']),
        'snr_parallax': fl(r['snr_parallax']),
        'dist_gaia_pc': fl(r['dist_gaia_pc']),
        'e_dist_gaia_pc': fl(r['e_dist_gaia_pc']),
        'dist_est_pc': fl(r['dist_est_pc']),
        'rapport_dist_phot_gaia': fl(r['rapport_dist_phot_gaia']),
        'vtan_gaia_km_s': fl(r['vtan_gaia_km_s']),
        'pm_total_mas_an': fl(r['pm_total_mas_an']),
        'ruwe': fl(r['ruwe']),
        'unreliable_astrometry': r['unreliable_astrometry'],
        'ra_deg_ep2026_5': epochs['2026.5'][0],
        'dec_deg_ep2026_5': epochs['2026.5'][1],
        'ra_deg_ep2027_5': epochs['2027.5'][0],
        'dec_deg_ep2027_5': epochs['2027.5'][1],
        'ra_deg_ep2028_5': epochs['2028.5'][0],
        'dec_deg_ep2028_5': epochs['2028.5'][1],
    }
    out_rows.append(d)

fields = list(out_rows[0].keys())
with open(OUT_CSV, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(out_rows)

noyau = [d for d in out_rows if d['file'].startswith('noyau')]
ext = [d for d in out_rows if d['file'].startswith('extension')]
J_noyau = [d['J'] for d in noyau if d['J']]
J_ext = [d['J'] for d in ext if d['J']]

res = {
    'n_chaudes_dr4': len(hot),
    'noyau_2027B': {
        'n': len(noyau),
        'noms': [d['nom'] for d in noyau],
        'J_min': min(J_noyau), 'J_max': max(J_noyau), 'J_median': float(np.median(J_noyau)),
        'vtan_min': min(d['vtan_gaia_km_s'] for d in noyau),
        'vtan_max': max(d['vtan_gaia_km_s'] for d in noyau),
        'drapelees': sum(1 for d in noyau if d['unreliable_astrometry'] == 'True'),
    },
    'extension_dr4': {
        'n': len(ext),
        'noms': [d['nom'] for d in ext],
        'J_min': min(J_ext), 'J_max': max(J_ext), 'J_median': float(np.median(J_ext)),
        'vtan_min': min(d['vtan_gaia_km_s'] for d in ext),
        'vtan_max': max(d['vtan_gaia_km_s'] for d in ext),
        'drapelees': sum(1 for d in ext if d['unreliable_astrometry'] == 'True'),
        'dec': [d['dec_deg_txt'] for d in ext],
    },
    'changement_vtan_noyau': {},
    'note': (
        'Noyau 2027B = les 7 candidates déjà sélectionnées sur DR3 (J ≤ 17,2, '
        'RUWE ≤ 1,17, accessibles au sol) — toutes chaudes en DR4 aussi. '
        'Extension = 8 nouvelles chaudes DR4, J plus faible ou sud profond : '
        'fenêtre 2028A après validation des 7 premières. Toutes les '
        'lointaines chaudes restent candidates sous-naines ; 74 % des 120 '
        'ancres portent le drapeau DR4, la spectroscopie reste l\'arbitre.'
    ),
}

# comparaison vtan DR3 (plan sol tableau 1) vs DR4 pour le noyau
dr3_vtan = {
    'J011705.60-482856.9': 201.3, 'J001137.13+373036.2': 198.2,
    'J060710.36+234210.9': 182.9, 'J182341.71+631525.0': 173.1,
    'J192528.53-883931.7': 156.0, 'J144531.27+304107.3': 138.6,
    'J213116.50-125010.1': 117.3,
}
dr4_dist = {d['nom']: d['dist_gaia_pc'] for d in noyau}
res['noyau_vtan_dr3_vs_dr4'] = {
    k: {'dr3': v, 'dr4': next(x['vtan_gaia_km_s'] for x in noyau if x['nom'] == k)}
    for k, v in dr3_vtan.items()}
res['noyau_dist_dr3_vs_dr4'] = {
    'J011705.60-482856.9': {'dr3': 188.4, 'dr4': dr4_dist['J011705.60-482856.9']},
    'J001137.13+373036.2': {'dr3': 163.8, 'dr4': dr4_dist['J001137.13+373036.2']},
    'J060710.36+234210.9': {'dr3': 146.0, 'dr4': dr4_dist['J060710.36+234210.9']},
    'J182341.71+631525.0': {'dr3': 196.0, 'dr4': dr4_dist['J182341.71+631525.0']},
    'J192528.53-883931.7': {'dr3': 192.4, 'dr4': dr4_dist['J192528.53-883931.7']},
    'J144531.27+304107.3': {'dr3': 197.0, 'dr4': dr4_dist['J144531.27+304107.3']},
    'J213116.50-125010.1': {'dr3': 181.2, 'dr4': dr4_dist['J213116.50-125010.1']},
}

with open(OUT_JSON, 'w', encoding='utf-8') as f:
    json.dump(res, f, indent=1, ensure_ascii=False)

print('File DR4 (15 chaudes) ->', OUT_CSV)
for d in out_rows:
    print('  %-28s %-22s %-5s J=%-6s d_Gaia=%6.1f vt=%5.1f rap=%.2f ruwe=%.2f flag=%s' % (
        d['nom'], d['file'], d['type_spectral'], ('%.2f' % d['J']) if d['J'] else '  —  ',
        d['dist_gaia_pc'] or -1, d['vtan_gaia_km_s'] or -1,
        d['rapport_dist_phot_gaia'] or -1, d['ruwe'] or -1, d['unreliable_astrometry']))
print()
print('noyau: J médian %.2f [%.2f-%.2f] | extension: J médian %.2f [%.2f-%.2f]' % (
    res['noyau_2027B']['J_median'], res['noyau_2027B']['J_min'], res['noyau_2027B']['J_max'],
    res['extension_dr4']['J_median'], res['extension_dr4']['J_min'], res['extension_dr4']['J_max']))
print('extension déc:', res['extension_dr4']['dec'])
print('drapeautées noyau/extension: %d/%d' % (res['noyau_2027B']['drapelees'], res['extension_dr4']['drapelees']))
