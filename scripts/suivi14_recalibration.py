#!/usr/bin/env python3
"""Suivi 14 — Recalibration en deux régimes des distances photométriques
(« recalibration des relations magnitude-type au-delà de 120 pc », suggestion
n°2 de l'évaluation externe).

Calcule, depuis les 22 ancrages Gaia DR3 :
  - bootstrap (10 000 tirages) des médianes de rapport d_phot/d_gaia
    pour les deux régimes (≤ 120 pc et > 120 pc) -> intervalles 16-84 % ;
  - régression linéaire M_G = a * spt_num + b sur les 13 ancrages proches
    (séquence disque à la limite Gaia) + dispersion RMS ;
  - résidus M_G des 9 ancrages lointains par rapport à cette séquence
    (sur-brillance médiane, étendue) ;
  - population affectée dans le catalogue : candidates confirmées avec
    distance photométrique > 120 pc.

Sortie : data/recalibration_2026.json (consommé par generate_note_rnaas.py
et contrôlé par verify_stats.py, section tour 8).
"""
import json

import numpy as np
import pandas as pd

ROOT = '/home/z/my-project'
CSV_ANC = f'{ROOT}/download/donnees/byw_parallaxes_classement_spt.csv'
CSV_CAT = f'{ROOT}/download/donnees/byw_candidates_LT_2026.csv'
OUT = f'{ROOT}/data/recalibration_2026.json'

N_BOOT = 10_000
RNG = np.random.default_rng(20261214)

p = pd.read_csv(CSV_ANC, encoding='utf-8-sig')
near = p[p['dist_gaia_pc'] <= 120]
far = p[p['dist_gaia_pc'] > 120]


def boot_median(x, n=N_BOOT):
    x = np.asarray(x, dtype=float)
    draws = np.median(RNG.choice(x, size=(n, len(x)), replace=True), axis=1)
    return float(np.median(x)), float(np.percentile(draws, 16)), float(np.percentile(draws, 84))


r_near_med, r_near_p16, r_near_p84 = boot_median(near['rapport_dist_phot_gaia'])
r_far_med, r_far_p16, r_far_p84 = boot_median(far['rapport_dist_phot_gaia'])

# --- séquence M_G(spt) sur les ancrages proches -----------------------
x = near['spt_num'].values.astype(float)
y = near['M_G'].values.astype(float)
w = 1.0 / near['e_M_G'].values.astype(float)          # pondération par erreur
coef = np.polyfit(x, y, 1, w=w)
a_fit, b_fit = float(coef[0]), float(coef[1])
resid_near = y - (a_fit * x + b_fit)
rms_near = float(np.std(resid_near, ddof=1))

# résidus des lointaines par rapport à la séquence disque
xf = far['spt_num'].values.astype(float)
yf = far['M_G'].values.astype(float)
resid_far = yf - (a_fit * xf + b_fit)
res_far_med = float(np.median(resid_far))
res_far_min, res_far_max = float(resid_far.min()), float(resid_far.max())

# --- population affectée dans le catalogue -----------------------------
cat = pd.read_csv(CSV_CAT, encoding='utf-8-sig')
mc = cat[cat['mouvement_confirme'] == True]                       # noqa: E712
n_aff = int((mc['dist_est_pc'] > 120).sum())
pct_aff = 100.0 * n_aff / len(mc)

out = {
    'n_ancrages': int(len(p)),
    'n_proches': int(len(near)),
    'n_lointaines': int(len(far)),
    'rapport_proches': {'mediane': r_near_med, 'p16': r_near_p16, 'p84': r_near_p84},
    'rapport_lointaines': {'mediane': r_far_med, 'p16': r_far_p16, 'p84': r_far_p84},
    'facteur_lointain': 1.0 / r_far_med,
    'facteur_lointain_p16': 1.0 / r_far_p84,     # inversé : intervalle conservé
    'facteur_lointain_p84': 1.0 / r_far_p16,
    'sequence_MG_proches': {'pente_mag_par_sous_type': a_fit,
                             'intercept_MG': b_fit, 'rms_mag': rms_near,
                             'n_fit': int(len(x)),
                             'types': 'L0-L2.5 (spt_num 10-12.5)'},
    'residus_MG_lointaines': {'mediane': res_far_med, 'min': res_far_min,
                              'max': res_far_max},
    'population_affectee': {'confirmes': int(len(mc)), 'dist_sup_120pc': n_aff,
                            'pourcent': pct_aff},
    'graine': 20261214, 'n_boot': N_BOOT,
}
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print(f"ancrages proches   : {len(near)}  rapport median {r_near_med:.2f} "
      f"[{r_near_p16:.2f}-{r_near_p84:.2f}]")
print(f"ancrages lointains : {len(far)}  rapport median {r_far_med:.2f} "
      f"[{r_far_p16:.2f}-{r_far_p84:.2f}] -> facteur {1/r_far_med:.2f} "
      f"[{1/r_far_p84:.2f}-{1/r_far_p16:.2f}]")
print(f"sequence M_G(spt)  : M_G = {a_fit:.3f}*spt + {b_fit:.2f}  (RMS {rms_near:.2f} mag, "
      f"n={len(x)})")
print(f"residus lointaines : median {res_far_med:+.2f} mag "
      f"[{res_far_min:+.2f}..{res_far_max:+.2f}] (negatif = plus brillante)")
print(f"population affectee : {n_aff}/{len(mc)} candidates confirmees "
      f"({pct_aff:.1f} %)")
print('OK ->', OUT)
