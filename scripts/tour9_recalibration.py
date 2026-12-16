#!/usr/bin/env python3
"""Tour 9 — Recalibration en deux régimes des distances photométriques,
version Gaia DR4 (remplace suivi14_recalibration.py, qui travaillait sur DR3).

Depuis les 120 ancrages DR4 (>= 3 sigma) :
  - bootstrap (10 000 tirages) des médianes de rapport d_phot/d_Gaia pour les
    deux régimes (<= 120 pc et > 120 pc) ;
  - régression pondérée M_G = a * spt_num + b sur les ancrages proches de type
    L0-L2.5 (séquence du disque à la limite Gaia) + dispersion RMS ;
  - résidus M_G des ancrages lointains par rapport à cette séquence ;
  - population concernée : candidates confirmées à distance photométrique
    > 120 pc (à ne PAS rescaler globalement) et ancrages DR4 lointains
    (18, dont 11 cinétiquement chaudes) qui seuls motivent une correction.

Sortie : data/recalibration_2026.json (consommé par generate_note_rnaas.py).
"""
import json

import numpy as np
import pandas as pd

ROOT = '/home/z/my-project'
CSV_ANC = f'{ROOT}/download/donnees/byw_parallaxes_classement_spt.csv'
CSV_CAT = f'{ROOT}/download/donnees/byw_candidates_LT_2026.csv'
OUT = f'{ROOT}/data/recalibration_2026.json'

N_BOOT = 10_000
RNG = np.random.default_rng(20261215)

p = pd.read_csv(CSV_ANC, encoding='utf-8-sig')
near = p[p['dist_gaia_pc'] <= 120]
far = p[p['dist_gaia_pc'] > 120]


def boot_median(x, n=N_BOOT):
    x = np.asarray(x, dtype=float)
    draws = np.median(RNG.choice(x, size=(n, len(x)), replace=True), axis=1)
    return float(np.median(x)), float(np.percentile(draws, 16)), float(np.percentile(draws, 84))


r_near_med, r_near_p16, r_near_p84 = boot_median(near['rapport_dist_phot_gaia'])
r_far_med, r_far_p16, r_far_p84 = boot_median(far['rapport_dist_phot_gaia'])

# --- séquence M_G(spt) sur les ancrages proches L0-L2.5 -------------------
fit = near[(near['spt_num'] >= 10.0) & (near['spt_num'] <= 12.5)]
x = fit['spt_num'].to_numpy(dtype=float)
y = fit['M_G'].to_numpy(dtype=float)
w = 1.0 / fit['e_M_G'].to_numpy(dtype=float)
a_fit, b_fit = np.polyfit(x, y, 1, w=w)
resid_near = y - (a_fit * x + b_fit)
rms_near = float(np.std(resid_near, ddof=1))

xf = far['spt_num'].to_numpy(dtype=float)
yf = far['M_G'].to_numpy(dtype=float)
resid_far = yf - (a_fit * xf + b_fit)
res_far_med = float(np.median(resid_far))

cat = pd.read_csv(CSV_CAT, encoding='utf-8-sig')
mc = cat[cat['mouvement_confirme'] == True]                       # noqa: E712
n_aff = int((mc['dist_est_pc'] > 120).sum())
pct_aff = 100.0 * n_aff / len(mc)

n_hot_far = int((far['vtan_gaia_km_s'] > 100).sum())
n_far_hi = int((far['snr_parallax'] >= 5).sum()) if 'snr_parallax' in far else 0

out = {
    'n_ancrages': int(len(p)),
    'n_proches': int(len(near)),
    'n_lointaines': int(len(far)),
    'rapport_proches': {'mediane': r_near_med, 'p16': r_near_p16, 'p84': r_near_p84},
    'rapport_lointaines': {'mediane': r_far_med, 'p16': r_far_p16, 'p84': r_far_p84},
    'facteur_lointain': 1.0 / r_far_med,
    'facteur_lointain_p16': 1.0 / r_far_p84,
    'facteur_lointain_p84': 1.0 / r_far_p16,
    'facteur_proche': 1.0 / r_near_med,
    'facteur_proche_p16': 1.0 / r_near_p84,
    'facteur_proche_p84': 1.0 / r_near_p16,
    'sequence_MG_proches': {'pente_mag_par_sous_type': float(a_fit),
                            'intercept_MG': float(b_fit), 'rms_mag': rms_near,
                            'n_fit': int(len(x)),
                            'types': 'L0-L2.5 (spt_num 10-12.5)'},
    'residus_MG_lointaines': {'mediane': res_far_med,
                              'min': float(resid_far.min()), 'max': float(resid_far.max())},
    'population_affectee': {'confirmes': int(len(mc)), 'dist_sup_120pc': n_aff,
                            'pourcent': pct_aff},
    'ancrages_lointains_chauds': n_hot_far,
    'ancrages_lointains_snr5': n_far_hi,
    'graine': 20261215, 'n_boot': N_BOOT,
}
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print(f"proches  : n={len(near)} rapport {r_near_med:.2f} [{r_near_p16:.2f}-{r_near_p84:.2f}] "
      f"-> facteur {1/r_near_med:.2f}")
print(f"lointains: n={len(far)} rapport {r_far_med:.2f} [{r_far_p16:.2f}-{r_far_p84:.2f}] "
      f"-> facteur {1/r_far_med:.2f} ; chauds {n_hot_far}/{len(far)}")
print(f"séquence M_G : M_G = {a_fit:.3f}*spt + {b_fit:.2f} (RMS {rms_near:.2f} mag, n={len(x)})")
print(f"résidus lointaines : médiane {res_far_med:+.2f} mag")
print(f"population phot > 120 pc : {n_aff}/{len(mc)} ({pct_aff:.1f} %)")
print('OK ->', OUT)
