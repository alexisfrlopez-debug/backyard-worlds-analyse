"""Graphiques du rapport Backyard Worlds — style « astro sobre », libellés français.

Palette publication : bleu #0077BB (naines L), orange #EE7733 (naines T),
gris de la charts skill. Sorties dans download/graphiques/.
"""
import os
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from astropy.coordinates import SkyCoord
import astropy.units as u

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_mrt import DISCOVERERS  # noqa: E402

CSV = '/home/z/my-project/download/donnees/byw_candidates_LT_2026.csv'
OUT = '/home/z/my-project/download/graphiques'
os.makedirs(OUT, exist_ok=True)

# ─── Palette & style ───
C_BLUE = '#0077BB'   # naines L
C_ORANGE = '#EE7733'  # naines T
C_DARK = '#111827'
G900, G700, G500, G400, G300, G200 = '#111827', '#374151', '#6B7280', '#9CA3AF', '#D1D5DB', '#E5E7EB'

plt.rcParams.update({
    'font.sans-serif': ['DejaVu Sans'],
    'axes.unicode_minus': False,
    'figure.facecolor': '#FFFFFF',
    'axes.facecolor': '#FFFFFF',
    'axes.edgecolor': G300,
    'axes.linewidth': 0.8,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'axes.grid': False,
    'xtick.major.size': 0,
    'ytick.major.size': 0,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'axes.labelsize': 11,
    'axes.titlesize': 15,
    'axes.titleweight': 'bold',
    'axes.titlepad': 14,
    'legend.frameon': False,
    'legend.fontsize': 10,
    'figure.dpi': 200,
    'savefig.dpi': 200,
    'savefig.facecolor': '#FFFFFF',
    'savefig.pad_inches': 0.3,
})


def clean_axis(ax, grid=True):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    if grid:
        ax.yaxis.grid(True, alpha=0.12, color=G400)
        ax.set_axisbelow(True)


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=200, facecolor='white')
    plt.close(fig)
    kb = os.path.getsize(path) / 1024
    print(f'OK {name} ({kb:.0f} Ko)')


df = pd.read_csv(CSV)
conf = df[df['mouvement_confirme']]
L = conf[conf['classe'] == 'L']
T = conf[conf['classe'] == 'T']

SPT_TICKS = [10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 29.5]
SPT_LABELS = ['L0', 'L2', 'L4', 'L6', 'L8', 'T0', 'T2', 'T4', 'T6', 'T8', 'T9,5']

# =====================================================================
# 01 — Distribution des types spectraux
# =====================================================================
fig, ax = plt.subplots(figsize=(11, 5.6), constrained_layout=True)
bins = np.arange(10, 30.5, 0.5)
ax.hist(conf['spt_num'], bins=bins, color=C_BLUE, edgecolor='white',
        linewidth=0.4, zorder=3, label='Mouvement confirmé (3 006)')
ax.hist(df[~df['mouvement_confirme']]['spt_num'], bins=bins,
        color=C_ORANGE, edgecolor='white', linewidth=0.4, zorder=4, alpha=0.95,
        label='Mouvement non significatif (80)')
ax.set_xlim(9.5, 30)
ax.set_ylim(0, 280)
ax.set_xticks(SPT_TICKS)
ax.set_xticklabels(SPT_LABELS)
ax.set_xlabel('Type spectral photométrique')
ax.set_ylabel('Nombre de candidats')
ax.set_title("Des naines L précoces dominent l'échantillon, un effet de la limite de magnitude WISE")
clean_axis(ax)
ax.legend(loc='upper right')
ax.annotate('creux vers L3', xy=(13.2, 96), xytext=(11.2, 225),
            fontsize=10, color=G700,
            arrowprops=dict(arrowstyle='->', color=G500, lw=0.9))
ax.annotate('transition L/T', xy=(20.0, 70), xytext=(18.6, 250),
            fontsize=10, color=G700,
            arrowprops=dict(arrowstyle='->', color=G500, lw=0.9))
ax.annotate('au-delà de T8 :\ntrès peu détectés', xy=(28.7, 24), xytext=(23.4, 168),
            fontsize=10, color=G700,
            arrowprops=dict(arrowstyle='->', color=G500, lw=0.9))
save(fig, '01_types_spectraux.png')

# =====================================================================
# 02 — Carte du ciel (Aitoff)
# =====================================================================
fig = plt.figure(figsize=(12, 6.4), constrained_layout=True)
ax = fig.add_subplot(111, projection='aitoff')

ra_w = np.radians(((df['ra_deg'] + 180) % 360) - 180)
dec_r = np.radians(df['dec_deg'])
mL = (df['classe'] == 'L')
mT = (df['classe'] == 'T')
ax.scatter(ra_w[mL], dec_r[mL], s=5, c=C_BLUE, alpha=0.35, linewidths=0, label='Naines L (2 357)')
ax.scatter(ra_w[mT], dec_r[mT], s=6, c=C_ORANGE, alpha=0.55, linewidths=0, label='Naines T (649)')

# Plan galactique
gal_plane = SkyCoord(l=np.linspace(0, 360, 361) * u.deg, b=np.zeros(361) * u.deg,
                     frame='galactic').icrs
gp_ra = np.radians(((gal_plane.ra.deg + 180) % 360) - 180)
ax.plot(gp_ra, np.radians(gal_plane.dec.deg), color=G400, lw=1.0, ls='--',
        zorder=2, label='Plan galactique')

ax.set_xlabel('Ascension droite (h)')
ax.set_ylabel('Déclinaison (°)')
ax.set_xticks(np.radians([-150, -120, -90, -60, -30, 0, 30, 60, 90, 120, 150]))
ax.set_xticklabels(['10h', '8h', '6h', '4h', '2h', '0h', '2h', '4h', '6h', '8h', '10h'])
ax.set_yticks(np.radians([-60, -30, 0, 30, 60]))
ax.set_yticklabels(['-60°', '-30°', '0°', '+30°', '+60°'])
ax.grid(True, alpha=0.12, color=G400)
ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.14), ncol=3)
ax.set_title("Les 3 006 découvertes couvrent presque tout le ciel, à toutes les latitudes galactiques")
save(fig, '02_carte_ciel.png')

# =====================================================================
# 03 — Mouvements propres
# =====================================================================
fig = plt.figure(figsize=(12.5, 5.4), constrained_layout=True)
gs = gridspec.GridSpec(1, 2, figure=fig, width_ratios=[1.05, 1], wspace=0.22)

# Panneau A : vecteurs de mouvement
axa = fig.add_subplot(gs[0, 0])
axa.scatter(L['pm_ra_mas_an'], L['pm_dec_mas_an'], s=7, c=C_BLUE, alpha=0.28,
            linewidths=0, label='Naines L', zorder=3)
axa.scatter(T['pm_ra_mas_an'], T['pm_dec_mas_an'], s=8, c=C_ORANGE, alpha=0.4,
            linewidths=0, label='Naines T', zorder=3)
fast = conf.nlargest(5, 'pm_total_mas_an')
axa.scatter(fast['pm_ra_mas_an'], fast['pm_dec_mas_an'], s=42, facecolors='none',
            edgecolors=C_DARK, linewidths=1.1, zorder=5)
axa.annotate('J133928.30−513546.8\n1 882 mas/an', xy=(-1499.5, 1137.6),
             xytext=(-1050, 620), fontsize=9.5, color=C_DARK,
             arrowprops=dict(arrowstyle='->', color=G500, lw=0.9))
axa.axhline(0, color=G300, lw=0.7, zorder=1)
axa.axvline(0, color=G300, lw=0.7, zorder=1)
axa.set_xlabel('µα cos δ (mas/an)')
axa.set_ylabel('µδ (mas/an)')
axa.set_title('Direction du mouvement propre', loc='left', fontsize=13)
clean_axis(axa, grid=False)
axa.legend(loc='lower left')

# Panneau B : histogramme du mouvement propre total
axb = fig.add_subplot(gs[0, 1])
bins = np.arange(0, 800, 25)
axb.hist(conf['pm_total_mas_an'], bins=bins, color=C_BLUE, edgecolor='white',
         linewidth=0.4, zorder=3)
med = conf['pm_total_mas_an'].median()
moy = conf['pm_total_mas_an'].mean()
axb.axvline(med, color=C_DARK, ls='--', lw=1.3, zorder=4)
axb.axvline(moy, color=C_ORANGE, ls=':', lw=1.5, zorder=4)
axb.text(med + 8, axb.get_ylim()[1] * 0.93, f'médiane = {med:.0f}', fontsize=10,
         color=C_DARK, va='top')
axb.text(moy + 8, axb.get_ylim()[1] * 0.80, f'moyenne = {moy:.0f}', fontsize=10,
         color=C_ORANGE, va='top')
axb.text(455, axb.get_ylim()[1] * 0.55,
         '5 objets dépassent\n1 000 mas/an (hors axe)', fontsize=9.5, color=G700)
axb.set_xlabel('Mouvement propre total (mas/an)')
axb.set_ylabel('Nombre de candidats')
axb.set_title('Amplitude du mouvement propre', loc='left', fontsize=13)
clean_axis(axb)
save(fig, '03_mouvements_propres.png')

# =====================================================================
# 04 — Couleurs infrarouges vs type spectral
# =====================================================================
panels = [
    ('couleur_J_K', 'J − K (mag)'),
    ('couleur_J_W2', 'J − W2 (mag)'),
    ('couleur_W1_W2', 'W1 − W2 (mag)'),
    ('couleur_z_J', 'z − J (mag)'),
]
fig = plt.figure(figsize=(12, 8.8), constrained_layout=True)
gs = gridspec.GridSpec(2, 2, figure=fig, wspace=0.22, hspace=0.3)
for i, (col, lab) in enumerate(panels):
    ax = fig.add_subplot(gs[i // 2, i % 2])
    sub = df[df[col].notna()]
    mLs, mTs = sub['classe'] == 'L', sub['classe'] == 'T'
    ax.scatter(sub[mLs]['spt_num'], sub[mLs][col], s=6, c=C_BLUE, alpha=0.3,
               linewidths=0, label='Naines L' if i == 0 else None, zorder=3)
    ax.scatter(sub[mTs]['spt_num'], sub[mTs][col], s=7, c=C_ORANGE, alpha=0.45,
               linewidths=0, label='Naines T' if i == 0 else None, zorder=3)
    # Médiane par type entier
    grp = sub.groupby(sub['spt_num'].round() // 1)[col].median()
    ax.plot(grp.index, grp.values, color=G900, lw=1.6, zorder=4)
    ax.set_xlim(9.5, 30)
    ax.set_xticks(SPT_TICKS)
    ax.set_xticklabels(SPT_LABELS)
    ax.set_xlabel('Type spectral photométrique')
    ax.set_ylabel(lab)
    clean_axis(ax)
fig.axes[0].legend(loc='lower left', fontsize=9)
fig.suptitle("Couleurs vs type spectral : la séquence standard et ses exceptions",
             fontsize=14, fontweight='bold')
fig.axes[0].set_title('J − K : la séquence L/T classique', loc='left', fontsize=12.5)
fig.axes[1].set_title('J − W2 : objets rouges ou jeunes', loc='left', fontsize=12.5)
fig.axes[2].set_title('W1 − W2 : le marqueur des naines T', loc='left', fontsize=12.5)
fig.axes[3].set_title('z − J : contraste optique / proche IR', loc='left', fontsize=12.5)
save(fig, '04_couleur_type.png')

# =====================================================================
# 05 — Distances photométriques
# =====================================================================
fig, ax = plt.subplots(figsize=(11, 5.6), constrained_layout=True)
bins = np.arange(0, 260, 10)
ax.hist(df['dist_J_pc'].dropna(), bins=bins, color=C_BLUE, alpha=0.55,
        edgecolor='white', linewidth=0.4, zorder=3, label='Distances J (2 847 objets)')
ax.hist(df['dist_W2_pc'].dropna(), bins=bins, color=C_ORANGE, alpha=0.55,
        edgecolor='white', linewidth=0.4, zorder=4, label='Distances W2 (3 086 objets)')
n25 = (df[['dist_J_pc', 'dist_W2_pc']].min(axis=1) <= 25).sum()
ymax = ax.get_ylim()[1]
ax.set_ylim(0, ymax * 1.34)
ax.annotate(f'{n25} objets à ≤ 25 pc seulement', xy=(24, 38),
            xytext=(37, ymax * 1.22),
            fontsize=10.5, color=C_DARK,
            arrowprops=dict(arrowstyle='->', color=G500, lw=0.9))
medJ = df['dist_J_pc'].median()
ax.axvline(medJ, color=C_DARK, ls='--', lw=1.2, alpha=0.7, zorder=5)
ax.text(medJ - 5, ymax * 1.08, f'médiane J ≈ {medJ:.0f} pc', fontsize=10, color=C_DARK, ha='right')
ax.set_xlabel('Distance photométrique estimée (pc)')
ax.set_ylabel("Nombre d'objets")
ax.set_title('Un échantillon surtout lointain : les voisins proches étaient déjà publiés')
ax.set_xlim(0, 250)
clean_axis(ax)
ax.legend(loc='upper right')
save(fig, '05_distances.png')

# =====================================================================
# 06 — Bénévoles découvreurs
# =====================================================================
fig = plt.figure(figsize=(12.5, 6.2), constrained_layout=True)
gs = gridspec.GridSpec(1, 2, figure=fig, width_ratios=[1.35, 1], wspace=0.28)

# Panneau A : top 15
axa = fig.add_subplot(gs[0, 0])
counts = (df['decouvreurs'].str.split(r',\s*').explode()
          .value_counts().head(15))
labels = [DISCOVERERS.get(c, c) for c in counts.index]
vals = counts.values
order = np.argsort(vals)
labels_s = [labels[i] for i in order]
vals_s = [vals[i] for i in order]
colors = [G200] * len(vals_s)
for k in range(len(vals_s) - 3, len(vals_s)):
    ratio = (k - (len(vals_s) - 3)) / 2
    colors[k] = matplotlib.colors.to_rgba(C_BLUE, 0.45 + 0.55 * ratio)
bars = axa.barh(range(len(vals_s)), vals_s, color=colors, height=0.62,
                zorder=3, edgecolor='white', linewidth=0.3)
for b, v in zip(bars, vals_s):
    axa.text(b.get_width() + 12, b.get_y() + b.get_height() / 2, f'{v:,}'.replace(',', ' '),
             va='center', fontsize=9.5, color=G700)
axa.set_yticks(range(len(labels_s)))
axa.set_yticklabels(labels_s, fontsize=9.5)
axa.set_xlim(0, max(vals_s) * 1.16)
axa.set_title("Dan Caselden en tête : 1 305 objets signalés", loc='left', fontsize=13)
axa.spines['bottom'].set_visible(False)
axa.xaxis.set_visible(False)

# Panneau B : objets par nombre de découvreurs
axb = fig.add_subplot(gs[0, 1])
dist_n = df['n_decouvreurs'].value_counts().sort_index()
dist_n = dist_n[dist_n.index >= 1]
xs = [str(i) for i in dist_n.index]
axb.bar(xs, dist_n.values, color=C_BLUE, width=0.62, zorder=3,
        edgecolor='white', linewidth=0.4)
for x, v in zip(xs, dist_n.values):
    axb.text(int(x), v + 40, f'{v}', ha='center', fontsize=9.5, color=G700)
multi = int((df['n_decouvreurs'] >= 2).sum())
axb.set_xlabel('Nombre de bénévoles ayant signalé le même objet')
axb.set_ylabel("Nombre d'objets")
axb.set_title(f"{multi} objets ({multi / len(df) * 100:.0f} %) signalés par ≥ 2 bénévoles",
             loc='left', fontsize=13)
axb.set_ylim(0, dist_n.max() * 1.18)
clean_axis(axb)
save(fig, '06_benevoles.png')

# =====================================================================
# 07 — Cinématique : v_tan
# =====================================================================
fig = plt.figure(figsize=(12.5, 5.4), constrained_layout=True)
gs = gridspec.GridSpec(1, 2, figure=fig, width_ratios=[1.05, 1], wspace=0.24)

axa = fig.add_subplot(gs[0, 0])
sub = conf[conf['dist_est_pc'].notna() & (conf['dist_est_pc'] < 250)]
mLs, mTs = sub['classe'] == 'L', sub['classe'] == 'T'
axa.scatter(sub[mLs]['dist_est_pc'], sub[mLs]['pm_total_mas_an'], s=6,
            c=C_BLUE, alpha=0.3, linewidths=0, label='Naines L', zorder=3)
axa.scatter(sub[mTs]['dist_est_pc'], sub[mTs]['pm_total_mas_an'], s=7,
            c=C_ORANGE, alpha=0.45, linewidths=0, label='Naines T', zorder=3)
for v, style in [(20, ':'), (50, '--'), (100, '-.'), (200, '-')]:
    dd = np.linspace(3, 250, 200)
    mu = v * 1000 / (4.74 * dd)
    axa.plot(dd, mu, color=G500, lw=0.9, ls=style, zorder=2,
             label=f'$v_{{tan}}$ = {v} km/s')
axa.set_yscale('log')
axa.set_ylim(10, 6000)
axa.set_xlim(0, 250)
axa.set_xlabel('Distance estimée (pc)')
axa.set_ylabel('Mouvement propre total (mas/an)')
axa.set_title('Vitesse tangentielle : lignes iso-vtan', loc='left', fontsize=13)
clean_axis(axa, grid=False)
axa.legend(loc='upper right', fontsize=8.5, ncol=2)

axb = fig.add_subplot(gs[0, 1])
vt = conf['v_tan_km_s'].dropna()
bins = np.logspace(np.log10(5), np.log10(1000), 42)
axb.hist(vt, bins=bins, color=C_BLUE, edgecolor='white', linewidth=0.4, zorder=3)
axb.set_xscale('log')
med = vt.median()
axb.axvline(med, color=C_DARK, ls='--', lw=1.3, zorder=4)
axb.text(med * 1.06, 420, f'médiane ≈ {med:.0f} km/s', fontsize=10, color=C_DARK)
vmax = vt.max()
axb.annotate('J133928.30−513546.8\n≈ 910 km/s (sous-naine T ?)',
             xy=(vmax * 0.97, 12), xytext=(150, 110),
             fontsize=9.5, color=C_DARK,
             arrowprops=dict(arrowstyle='->', color=G500, lw=0.9))
axb.set_xlabel('Vitesse tangentielle estimée (km/s)')
axb.set_ylabel('Nombre de candidats')
axb.set_title('Disque galactique et queue de halo', loc='left', fontsize=13)
clean_axis(axb)
save(fig, '07_cinematique.png')

# =====================================================================
# 08 — Couverture photométrique multi-catalogues
# =====================================================================
bands = [
    ('W2 — CatWISE2020', int(df['W2'].notna().sum())),
    ('W1 — CatWISE2020', int(df['W1'].notna().sum())),
    ('J — 2MASS/UKIDSS/VISTA', int(df['J'].notna().sum())),
    ('K — 2MASS/UKIDSS/VISTA', int(df['K'].notna().sum())),
    ('z — PS1/NSC/DES', int(df['z'].notna().sum())),
    ('H — 2MASS/UKIDSS/VISTA', int(df['H'].notna().sum())),
    ('Y — UKIDSS/VISTA', int(df['Y_nir'].notna().sum())),
    ('g — PS1/NSC/DES', int(df['g'].notna().sum())),
    ('G — Gaia DR3', int(df['G_gaia'].notna().sum())),
]
fig, ax = plt.subplots(figsize=(10.5, 5.8), constrained_layout=True)
names = [b[0] for b in bands][::-1]
vals = [b[1] for b in bands][::-1]
colors = [G300 if 'Gaia' in n else C_BLUE for n in names]
colors[-1] = C_DARK  # W2 en haut : 100 %
bars = ax.barh(names, vals, color=colors, height=0.62, zorder=3,
               edgecolor='white', linewidth=0.4)
for b, v in zip(bars, vals):
    ax.text(v + 28, b.get_y() + b.get_height() / 2,
            f'{v:,}'.replace(',', ' ') + f'  ({v / len(df) * 100:.0f} %)',
            va='center', fontsize=9.5, color=G700)
ax.set_xlim(0, 3750)
ax.set_title("WISE couvre tout, Gaia seulement 6 % des objets")
ax.spines['bottom'].set_visible(False)
ax.xaxis.set_visible(False)
save(fig, '08_couverture_catalogues.png')

# =====================================================================
# Statistiques complémentaires imprimées pour le rapport
# =====================================================================
bg = df['lat_gal_deg'].abs()
print('\n— Répartition en latitude galactique (tous) —')
for lim in [10, 20, 30]:
    print(f'|b| < {lim}° : {int((bg < lim).sum())} objets '
          f'({(bg < lim).mean() * 100:.1f} %)')
print('médiane |b| =', round(bg.median(), 1), '°')
be = df['lat_ecl_deg'].abs()
print('|β écliptique| médiane =', round(be.median(), 1), '°')
print('sans code découvreur :', int((df['n_decouvreurs'] == 0).sum()))
print('dist_W2 manquantes :', int(df['dist_W2_pc'].isna().sum()),
      '| dist_J manquantes :', int(df['dist_J_pc'].isna().sum()))
print('vtan > 200 km/s :', int((conf['v_tan_km_s'] > 200).sum()))
print('vtan > 100 km/s :', int((conf['v_tan_km_s'] > 100).sum()))
print('couleur W1-W2 > 2.5 :', int((conf['couleur_W1_W2'] > 2.5).sum()))
print('fait')
