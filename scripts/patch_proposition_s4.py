#!/usr/bin/env python3
"""Patch chirurgical de generate_proposition.py (§4 cibles, deux voies).
Remplace les lignes 347-358 (para §4) et le bloc c_rows/data_table (359-382)."""
import re

P = '/home/z/my-project/scripts/generate_proposition.py'
src = open(P, encoding='utf-8').read()

# --- §4 : nouveau paragraphe ---
new_para = '''para(story,
     f"Les 28 candidates proviennent exclusivement du catalogue Backyard Worlds 2026 "
     f"(table W2-only) ; elles sont classées par le score composite corrigé du plan "
     f"d'observation — mouvement confirmé (0,35) + couleur W1−W2 (0,35) + "
     f"brillance W2 (0,30). Toutes figurent dans la Table 1 avec un mouvement propre "
     f"mesuré (150 à 1 202 mas/an) : {n_conf} — dont la 2ᵉ source la plus rapide du "
     f"catalogue, CWISE J205435.40+582143.6 (1 202 mas/an à 12,6σ) — sont à mouvement "
     f"confirmé (≥ 3σ, voie A) et {n_faible} de faible significativité (< 3σ, voie "
     f"B) : pour ces dernières seules, l'imagerie à deux époques précède toute "
     f"spectroscopie. Aucune n'est connue de l'UltraCoolSheet ni de SIMBAD "
     f"(cônes de 8 secondes d'arc) : le risque de duplication avec des programmes "
     f"existants est minimal, et l'écran MAST — repassé en tenant compte des "
     f"mouvements propres, les positions CatWISE2020 datant de mai 2015 — ne trouve "
     f"aucune observation JWST ou HST pointée. Le tableau 2 détaille les huit premières, "
     f"toutes sur la voie A ; la liste complète des 28, avec mouvements propres, "
     f"significativités et fenêtres de visibilité, est livrée dans "
     f"<i>byw_y_jwst_cycle7_plan.csv</i>.")
'''
start = src.index('para(story,\n     f"Les 28 candidates')
end = src.index('c_rows = []')
src = src[:start] + new_para + '\n' + src[end:]

# --- bloc table cibles ---
new_table = '''c_rows = []
for _, r in jw.head(8).iterrows():
    prem = str(r['fenetres_go_cycle7']).split(' ; ')[0]
    prem = prem.split(' (')[0]
    col = str(r['couleur_W1_W2_limite_mag']).replace('.', ',')
    c_rows.append([
        str(int(r['rang'])),
        str(r['nom_catwise']),
        fr(r['W2_mag']),
        col,
        f"{r['pm_total_mas_an']:.0f}",
        f"{r['pm_signif_sigma']:.1f}",
        'A' if bool(r['mouvement_confirme']) else 'B',
        f"{int(r['jours_go_cycle7'])} j",
        prem,
    ])
data_table(story,
           ['N°', 'Désignation CatWISE', 'W2', 'W1−W2', 'µ (mas/an)', 'σ',
            'Voie', 'Jours C7', 'Première fenêtre GO'],
           c_rows, [0.05, 0.225, 0.085, 0.10, 0.10, 0.06, 0.06, 0.08, 0.24],
           caption="Huit premières candidates du classement (toutes à mouvement "
                   "confirmé — voie A) et leur première fenêtre de visibilité dans "
                   "la période GO du cycle 7 (élongation solaire 85°–135°). "
                   "Mouvements propres et significativités : Table 1 de Schneider "
                   "et al. 2026.",
           aligns=['c', 'l', 'c', 'c', 'c', 'c', 'c', 'c', 'c'])
'''
start = src.index('c_rows = []')
end = src.index('# ---------------------------------------------------------------- 5')
src = src[:start] + new_table + '\n' + src[end:]

open(P, 'w', encoding='utf-8').write(src)
print('OK : §4 remplacé')
print(src[src.index('para(story,\n     f"Les 28 candidates'):src.index('# ---------------------------------------------------------------- 5')][-500:])
