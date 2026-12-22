#!/usr/bin/env python3
"""Figures du pack d'évaluation v26 (régénérées depuis les sources).

- fig 1 : phases du projet sur les 26 tours (largeurs ∝ nombre de tours) ;
- fig 2 : détection SNR ≥ 5 et SNR médian empilé par bande
  (resume_empilement.json) ;
- fig 3 : complétude des cinq couleurs consécutives (croisement_complet.csv).

Sortie : download/graphiques/pack_fig{1,2,3}_v26.png
"""
import json

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

matplotlib.use('Agg')
import matplotlib.font_manager as fm  # noqa: E402

fm.fontManager.addfont('/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf')
plt.rcParams['font.sans-serif'] = ['Noto Sans SC', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

D = '/home/z/my-project/download/donnees'
G = '/home/z/my-project/download/graphiques'
C1, C2, C3 = '#2d7ab3', '#4da8da', '#7a9bb8'

# ------------------------------------------------------------ fig 1
phases = [('Analyse préliminaire (tours 1-11)', 11, C3),
          ('Empilements reproductibles + paquet 0-clic (12-15)', 4, C2),
          ('Run SPHEREx + consolidation (16-26)', 11, C1)]
fig, ax = plt.subplots(figsize=(8.4, 2.6), dpi=200, constrained_layout=True)
left = 0
for label, w, col in phases:
    ax.barh([0], [w], left=left, color=col, height=0.45, edgecolor='white')
    ax.text(left + w / 2, 0, f'{label}\n{w} tours', ha='center', va='center',
            fontsize=7.5, color='white', weight='bold')
    left += w
ax.set_xlim(0, 26)
ax.set_yticks([])
ax.set_xlabel('tours')
ax.set_title("Phases du projet Backyard Worlds × SPHEREx sur les 26 tours",
             fontsize=9.5, weight='bold')
for s in ('top', 'right', 'left'):
    ax.spines[s].set_visible(False)
fig.savefig(f'{G}/pack_fig1_v26.png')
plt.close(fig)

# ------------------------------------------------------------ fig 2
emp = json.load(open(f'{D}/resume_empilement.json'))
bandes = [f'D{i}' for i in range(1, 7)]
det5 = [emp['par_bande'][f'SPHEREx-{b}']['det5'] for b in bandes]
snr = [emp['par_bande'][f'SPHEREx-{b}']['snr_median'] for b in bandes]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8.4, 2.7), dpi=200,
                              constrained_layout=True)
a1.bar(bandes, det5, color=C1)
a1.axhline(163, color=C3, ls='--', lw=1)
a1.text(0.1, 158, '163 cibles', fontsize=7, color=C3)
a1.set_ylim(0, 175)
a1.set_ylabel('cibles détectées (SNR ≥ 5)')
a1.set_title('Détection par bande', fontsize=9, weight='bold')
a2.bar(bandes, snr, color=C2)
a2.set_ylabel('SNR médian empilé')
a2.set_title('SNR médian par bande', fontsize=9, weight='bold')
for a in (a1, a2):
    for s in ('top', 'right'):
        a.spines[s].set_visible(False)
fig.savefig(f'{G}/pack_fig2_v26.png')
plt.close(fig)

# ------------------------------------------------------------ fig 3
cr = pd.read_csv(f'{D}/croisement_complet.csv')
pairs = [('D1–D2', 'c_D1_D2'), ('D2–D3', 'c_D2_D3'), ('D3–D4', 'c_D3_D4'),
         ('D4–D5', 'c_D4_D5'), ('D5–D6', 'c_D5_D6')]
manq = [int(cr[c].isna().sum()) for _, c in pairs]
fig, ax = plt.subplots(figsize=(8.4, 2.5), dpi=200, constrained_layout=True)
ax.bar([p for p, _ in pairs], manq, color=C1)
for i, m in enumerate(manq):
    ax.text(i, m + 0.6, str(m), ha='center', fontsize=8)
ax.set_ylabel('cibles sans la couleur')
ax.set_ylim(0, max(manq) + 6)
ax.set_title('Complétude des cinq couleurs SPHEREx consécutives '
             '(115/163 complètes)', fontsize=9.5, weight='bold')
for s in ('top', 'right'):
    ax.spines[s].set_visible(False)
fig.savefig(f'{G}/pack_fig3_v26.png')
plt.close(fig)
print('figures pack v26 écrites (pack_fig1/2/3_v26.png)')
