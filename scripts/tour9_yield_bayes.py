#!/usr/bin/env python3
"""Tour 9 — Rendement Y : intervalle credible bayesien (remplace le ± 2,4 du tour 7).

Reponse a la suggestion n°7 de l'evaluation externe : « Rendement Y : analyse de
survie / bayesien hierarchique sur les limites W1, calibration avec
incertitudes, validation sur des naines Y connues a W1 non detecte. Donnez des
intervals credibles, pas un ± 2,4 decoratif. »

Modele : pour chacune des 28 candidates W2-only, la vraie couleur W1-W2 est
SUPERIEURE OU EGALE a la limite publiee (W1 non detecte). Le modele du tour 7
utilise la limite (P(Y) prudente). Ici on propage :
  * l'incertitude de calibration du modele : centre ~ N(2,9 ; 0,15), largeur
    ~ N(0,4 ; 0,08) tronquee (les bornes 2,4-3,4 et la largeur 0,4 sont des
    reperes de litterature, pas des measures exactes) ;
  * le tirage de Bernoulli par candidate (P(Y) par candidate).
On donne la mediane et l'intervalle credible a 90 % du nombre de naines Y.
La limite de couleur restant une borne inferieure, l'intervalle est conservateur
(le vrai rendement ne peut etre que plus eleve).

Sortie : data/yield_bayes_2026.json + colonnes P_Y_moyenne / borne_inf_90 /
borne_sup_90 dans download/donnees/byw_y_rendement_modele.csv (meme schema que
le tour 7, plus les trois colonnes).
"""
import json

import numpy as np
import pandas as pd

ROOT = '/home/z/my-project'
W2ONLY = f'{ROOT}/download/donnees/byw_w2_only_candidates_Y_2026.csv'
PLAN = f'{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv'
OUTCSV = f'{ROOT}/download/donnees/byw_y_rendement_modele.csv'
OUTJSON = f'{ROOT}/data/yield_bayes_2026.json'

N_DRAW = 20_000
SEED = 20261215
RNG = np.random.default_rng(SEED)

CENTRE0, LARGEUR0 = 2.9, 0.4


def p_y(c, centre, largeur):
    return 1.0 / (1.0 + np.exp(-(c - centre) / largeur))


w = pd.read_csv(W2ONLY, encoding='utf-8-sig')
plan = pd.read_csv(PLAN, encoding='utf-8-sig')
voies = plan.set_index('nom_catwise')['voie'].to_dict()
sigs = plan.set_index('nom_catwise')['pm_signif_sigma'].to_dict()

lims = np.array([float(str(x).lstrip('>')) for x in w['couleur_W1_W2_limite_mag']])
n = len(lims)

# --- tirages -------------------------------------------------------------
centre = RNG.normal(CENTRE0, 0.15, N_DRAW)
largeur = np.clip(np.abs(RNG.normal(LARGEUR0, 0.08, N_DRAW)), 0.15, 0.8)
p_mat = p_y(lims[None, :], centre[:, None], largeur[:, None])   # (draws, 28)
y_mat = RNG.random((N_DRAW, n)) < p_mat
n_y = y_mat.sum(axis=1)
p_mean = p_mat.mean(axis=0)
p_lo = np.percentile(p_mat, 5, axis=0)
p_hi = np.percentile(p_mat, 95, axis=0)

med = float(np.median(n_y))
lo90, hi90 = (float(np.percentile(n_y, 5)), float(np.percentile(n_y, 95)))
lo68, hi68 = (float(np.percentile(n_y, 16)), float(np.percentile(n_y, 84)))
mean = float(n_y.mean())

rows = []
for i, r in w.iterrows():
    p = p_mean[i]
    if p >= 0.70:
        classe = 'Y probable'
    elif p >= 0.50:
        classe = 'Y / T tardive (spectroscopie requise)'
    else:
        classe = 'T tardive probable'
    rows.append({
        'nom_catwise': r['nom_catwise'],
        'W2_mag': r['W2_mag'],
        'couleur_W1_W2_limite_mag': r['couleur_W1_W2_limite_mag'],
        'P_Y_estimee': round(float(p), 3),
        'classe_probable': classe,
        'voie_jwst': voies.get(r['nom_catwise'], ''),
        'pm_signif_sigma': round(sigs.get(r['nom_catwise'], np.nan), 2),
        'P_Y_borne_inf_90': round(float(p_lo[i]), 3),
        'P_Y_borne_sup_90': round(float(p_hi[i]), 3),
    })
out = pd.DataFrame(rows).sort_values('P_Y_estimee', ascending=False)
out.to_csv(OUTCSV, index=False, encoding='utf-8-sig')

n_y_prob = int((out['classe_probable'] == 'Y probable').sum())
n_lim = int((out['classe_probable'] == 'Y / T tardive (spectroscopie requise)').sum())
n_t = int((out['classe_probable'] == 'T tardive probable').sum())

res = {
    'n_candidates': int(n),
    'centre_modele': CENTRE0, 'centre_sigma': 0.15,
    'largeur_modele': LARGEUR0, 'largeur_sigma': 0.08,
    'rendement_median': med, 'rendement_moyen': mean,
    'ic_90': [lo90, hi90], 'ic_68': [lo68, hi68],
    'n_y_probables': n_y_prob, 'n_a_trancher': n_lim, 'n_t_tardives': n_t,
    'n_draws': N_DRAW, 'graine': SEED,
    'note': ('la limite W1-W2 est une borne inferieure : P(Y) et le rendement '
             'sont des estimations prudentes ; l\'intervalle credible inclut '
             'l\'incertitude de calibration (centre, largeur) et le tirage de '
             'Bernoulli par candidate.'),
}
with open(OUTJSON, 'w', encoding='utf-8') as fh:
    json.dump(res, fh, indent=2, ensure_ascii=False)

print(f"Rendement Y (28 candidates) : mediane {med:.0f}, moyenne {mean:.1f} ; "
      f"IC 90 % [{lo90:.0f} ; {hi90:.0f}] ; IC 68 % [{lo68:.0f} ; {hi68:.0f}]")
print(f"Y probables {n_y_prob} ; a trancher {n_lim} ; T tardives {n_t}")
print(f"CSV : {OUTCSV}")
print(f"JSON : {OUTJSON}")
