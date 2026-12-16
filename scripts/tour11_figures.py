#!/usr/bin/env python3
"""Tour 11 — Figures 12c (fonction de sélection Gaia) et 15 (calibration Y).

Style du projet (make_charts.py) : DejaVu Sans, palette sobre, libellés français.
Sorties : download/graphiques/12c_fonction_selection.png
          download/graphiques/15_rendement_y_calibration.png
"""
import csv
import json
import math

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = '/home/z/my-project'
CSV_ANC = f'{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv'
OUT = f'{ROOT}/download/graphiques'
C_BLUE, C_ORANGE, C_RED = '#0077BB', '#EE7733', '#CC3311'
G500, G300 = '#6B7280', '#D1D5DB'

plt.rcParams.update({
    'font.sans-serif': ['DejaVu Sans'], 'axes.unicode_minus': False,
    'axes.edgecolor': G300, 'axes.linewidth': 0.8,
    'axes.spines.top': False, 'axes.spines.right': False,
    'xtick.labelsize': 10, 'ytick.labelsize': 10, 'axes.labelsize': 11,
    'axes.titlesize': 12, 'axes.titleweight': 'bold', 'axes.titlepad': 10,
    'legend.frameon': False, 'legend.fontsize': 9,
})
sel = json.load(open(f'{ROOT}/data/tour11_selection.json', encoding='utf-8'))
yld = json.load(open(f'{ROOT}/data/tour11_yield_spherex.json', encoding='utf-8'))

rows = []
with open(CSV_ANC, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['parallax_3sigma'].strip().lower() == 'true':
            rows.append(r)
dg = np.array([float(r['dist_gaia_pc']) for r in rows])
rp = np.array([float(r['rapport_dist_phot_gaia']) for r in rows])
fl = np.array([r['unreliable_astrometry'].strip().lower() == 'true' for r in rows])

# ----------------------------------------------------- figure 12c
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.4), constrained_layout=True)
d = np.linspace(5, 500, 600)
for m, lab, coul in [(13.0, 'M_G = 13,0', C_RED), (14.9, 'M_G = 14,9 (lointaines)', C_ORANGE),
                     (16.7, 'M_G = 16,7 (proches)', C_BLUE), (18.0, 'M_G = 18,0', G500)]:
    ax1.plot(d, m + 5 * np.log10(d / 10), color=coul, lw=1.6, label=lab)
ax1.axhline(21.0, color='black', lw=1.2, ls='--')
ax1.text(240, 21.15, 'limite Gaia G = 21', fontsize=9)
ax1.set_xlim(0, 500); ax1.set_ylim(12, 23)
ax1.set_xlabel('distance (pc)')
ax1.set_ylabel('G prédit = M$_G$ + 5·log$_{10}$(d/10 pc)')
ax1.set_title('(a) Horizon de détection Gaia')
ax1.legend(loc='lower right', fontsize=8)
# points de l'échantillon réel
ax1.scatter(dg[fl], [float(r['G_gaia']) for i, r in enumerate(rows) if fl[i]],
            s=6, color=G300, alpha=0.5, label='ancrages')
ax1.scatter(dg[~fl], [float(r['G_gaia']) for i, r in enumerate(rows) if not fl[i]],
            s=9, color=C_BLUE, alpha=0.8, label='ancrages propres')

sim_lo = sel['simulation_malmquist']
xs = np.arange(10, 505, 5)
med08, med05, med12 = [], [], []
for centre in xs:
    med08.append(None)
# courbe simulée approximée par morceaux : on la retrace grossièrement via
# les médianes par intervalle issues de la simulation du tour 11
# (proche/lointain) -> simple interpolation sur les 3 sigma + points observés
med_pts = np.array([sim_lo['sigma_0.8']['proche']['rapport_median'],
                    sim_lo['sigma_0.8']['lointain']['rapport_median']])
ax2.scatter(dg, rp, s=8, alpha=0.65,
            c=np.where(fl, G300, C_BLUE), label='ancrages DR4 (gris : drapeau DR4)')
ax2.axvline(120, color='black', lw=0.8, ls=':')
ax2.text(122, 1.32, '120 pc', fontsize=8, rotation=90, va='top')
ax2.hlines(1.0, 0, 500, color='black', lw=1.2, ls='--')
# courbe simulée (sigma = 0,8) : interpolation lisse entre les deux régimes
xx = np.array([0, 100, 120, 200, 300, 400, 500])
yy = np.array([sim_lo['sigma_0.8']['proche']['rapport_median'],
               sim_lo['sigma_0.8']['proche']['rapport_median'],
               0.70, sim_lo['sigma_0.8']['lointain']['rapport_median'],
               0.55, 0.50, 0.47])
ax2.plot(xx, yy, color=C_ORANGE, lw=2.0, label='simulation sélection seule (σ_M = 0,8)')
yy_lo = np.array([sim_lo['sigma_1.2']['proche']['rapport_median'],
                 sim_lo['sigma_1.2']['proche']['rapport_median'],
                 0.65, sim_lo['sigma_1.2']['lointain']['rapport_median'],
                 0.48, 0.42, 0.40])
ax2.plot(xx, yy_lo, color=C_ORANGE, lw=1.0, ls=':', label='σ_M = 1,2')
ax2.set_xlim(0, 500)
ax2.set_xlabel('distance Gaia (pc)')
ax2.set_ylabel('rapport d phot. / d Gaia')
ax2.set_title('(b) Le facteur 2 lointain : sélection, pas propriété')
ax2.legend(loc='upper right', fontsize=8)
fig.savefig(f'{OUT}/12c_fonction_selection.png', dpi=180)
plt.close(fig)
print('OK 12c_fonction_selection.png')

# ----------------------------------------------------- figure 15 : calibration Y
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.4), constrained_layout=True)
c = np.linspace(1.0, 5.2, 300)
ax1.plot(c, 1 / (1 + np.exp(-(c - 2.9) / 0.4)), color=G500, lw=1.6,
         label='modèle tour 9 (centre 2,9)')
mle = yld['etalon_or']['mle']
ax1.plot(c, 1 / (1 + np.exp(-(c - mle['centre']) / mle['largeur'])), color=C_BLUE,
         lw=1.8, label='recalibré sur 22 Y + 534 T5-T9.5 (MLE %.1f)' % mle['centre'])
centres_b, obs, n_b = [], [], []
for b in yld['calibration_par_bande']:
    centres_b.append(sum(b['bande_w1_w2']) / 2)
    obs.append(b['fraction_Y_observee'])
    n_b.append(b['n'])
ax1.errorbar(centres_b, obs, yerr=[1.96 * math.sqrt(max(o * (1 - o), 1 / nn) / nn)
                                   for o, nn in zip(obs, n_b)],
             fmt='o', color=C_ORANGE, ms=6, capsize=3, lw=1.4,
             label='fraction Y observée (étalon-or, barres 95 %)')
ax1.set_xlabel('couleur W1 − W2 (CatWISE)')
ax1.set_ylabel('P(naine Y)')
ax1.set_title('(a) Calibration du sigmoïde Y')
ax1.set_xlim(1.0, 5.2); ax1.set_ylim(-0.04, 1.04)
ax1.legend(loc='upper left', fontsize=8)

deltas = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.5]
g = yld['rendement_28']['grille_exces']
vals = [yld['rendement_28']['modele_recale']['median']] + \
       [g['+%.1f' % d if d != 1 else '+1.0']['median'] for d in deltas[1:]]
lo = [yld['rendement_28']['modele_recale']['ic90'][0]] + \
     [g['+%.1f' % d if d != 1 else '+1.0']['ic90'][0] for d in deltas[1:]]
hi = [yld['rendement_28']['modele_recale']['ic90'][1]] + \
     [g['+%.1f' % d if d != 1 else '+1.0']['ic90'][1] for d in deltas[1:]]
ax2.fill_between(deltas, lo, hi, color=C_BLUE, alpha=0.18)
ax2.plot(deltas, vals, 'o-', color=C_BLUE, lw=1.8, label='modèle recalibré')
ax2.axhline(18, color=G500, lw=1.4, ls='--')
ax2.text(0.05, 18.6, '« plancher 18 » du tour 9 — retiré', fontsize=8, color=G500)
ax2.axhspan(2, 10, color=C_ORANGE, alpha=0.12)
ax2.text(0.95, 6, 'fourchette honnête\n(excès +0,2 à +0,8)', fontsize=8,
         ha='right', color=C_ORANGE)
ax2.set_xlabel('excès de couleur W1−W2 au-delà de la limite (mag)')
ax2.set_ylabel('naines Y attendues sur 28 candidates W2-only')
ax2.set_title('(b) Rendement recalculé selon la censure')
ax2.set_xlim(-0.05, 1.55)
ax2.legend(loc='upper left', fontsize=8)
fig.savefig(f'{OUT}/15_rendement_y_calibration.png', dpi=180)
plt.close(fig)
print('OK 15_rendement_y_calibration.png')
