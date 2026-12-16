"""Tour 10 — Rendement Y : censure des limites W1−W2 et validation empirique
(suggestion n°7 de l'évaluation du 15/12/2026).

Le modèle sigmoïde (centre 2,9 ± 0,15 ; largeur 0,4 ± 0,08) est calé sur la
limite INFÉRIEURE de couleur W1−W2 (W1 non détecté) : le rendement « 18
[12-23] » est donc un plancher. Ce script :
  1. recalcule le plancher (scénario « à la limite ») ;
  2. traite la censure par scénarios d'excès de couleur (décalage uniforme
     +0,2 / +0,4 ; excès exponentiel d'échelle 0,3) — Monte-Carlo 20 000
     tirages, graines fixées ;
  3. valide le modèle sur les 3 candidates W2-only déjà typées par
     spectroscopie SPHEREx (Cepeda-Arroita & Rebolo 2026) : attendu vs réel.

Sortie : data/tour10_yield_censure.json
"""
import csv
import json
import math

import numpy as np

ROOT = '/home/z/my-project'
CSV_Y = f'{ROOT}/download/donnees/byw_y_rendement_modele.csv'
OUT = f'{ROOT}/data/tour10_yield_censure.json'
SEED = 20261215
N = 20000
CENTRE, SIGMA_C = 2.9, 0.15
LARGEUR, SIGMA_L = 0.4, 0.08


def sigmoid(c, centre, largeur):
    return 1.0 / (1.0 + math.exp(-(c - centre) / largeur))


with open(CSV_Y, encoding='utf-8-sig') as f:
    cands = list(csv.DictReader(f))
lims = [float(r['couleur_W1_W2_limite_mag'].lstrip('>')) for r in cands]
print('n candidates:', len(cands), '| limites: %.2f à %.2f' % (min(lims), max(lims)))

rng = np.random.default_rng(SEED)

def mc(excess_draws=None, seed=SEED):
    """Rendement médian + IC 90 % ; excess_draws=None -> plancher (à la limite)."""
    rng = np.random.default_rng(seed)
    centres = rng.normal(CENTRE, SIGMA_C, N)
    largeurs = np.clip(rng.normal(LARGEUR, SIGMA_L, N), 0.05, None)
    totals = np.zeros(N)
    for i in range(N):
        if excess_draws is None:
            p = np.array([sigmoid(c, centres[i], largeurs[i]) for c in lims])
        else:
            exc = excess_draws(rng, len(lims))
            p = np.array([sigmoid(c + e, centres[i], largeurs[i])
                          for c, e in zip(lims, exc)])
        totals[i] = rng.binomial(1, p).sum()
    med = float(np.median(totals))
    return med, float(np.percentile(totals, 5)), float(np.percentile(totals, 95))

res = {'graine': SEED, 'n_tirages': N}

# 1) plancher : couleur = limite (reproduit le tour 9)
med, lo, hi = mc(None, SEED)
res['plancher'] = {'median': med, 'ic90': [lo, hi]}

# 2) scénarios de censure
med2, lo2, hi2 = mc(lambda r, n: np.full(n, 0.2), SEED + 1)
res['decalage_plus_0.2'] = {'median': med2, 'ic90': [lo2, hi2]}
med3, lo3, hi3 = mc(lambda r, n: np.full(n, 0.4), SEED + 2)
res['decalage_plus_0.4'] = {'median': med3, 'ic90': [lo3, hi3]}
med4, lo4, hi4 = mc(lambda r, n: r.exponential(0.3, n), SEED + 3)
res['exces_exponentiel_0.3'] = {'median': med4, 'ic90': [lo4, hi4]}

# 3) validation : les 3 candidates W2-only déjà typées par SPHEREx
connus = {
    'J010951.45+061301.3': {'type': 'T8 (T8-T9)', 'est_Y': False, 'P_modele': 0.825},
    'J194325.28-212243.1': {'type': 'Y0', 'est_Y': True, 'P_modele': 0.63},
    'J162509.38-102829.6': {'type': 'Y0', 'est_Y': True, 'P_modele': 0.437},
}
p_sum = sum(v['P_modele'] for v in connus.values())
res['validation_spherex'] = {
    'source': 'Cepeda-Arroita & Rebolo 2026 (arXiv:2611.37777)',
    'detail': connus,
    'attendu_Y_sur_3': round(p_sum, 2),
    'reel_Y_sur_3': 2,
    'lecture': (
        'Sur les 3 candidates W2-only déjà typées : 1 surestimée (T8 prédite Y '
        'à 83 %), 1 sous-estimée (Y0 prédite T à 44 %), 1 dans l\'intervalle '
        '(Y0 à 63 %). Le rendement agrégé tient (1,89 Y attendu vs 2 réel), '
        'mais la couleur limite ne type pas individuellement : le modèle est '
        'une aide au rendement et à la priorisation, pas un typage.'
    ),
}
res['conclusion'] = (
    'Le rendement 18 [12-23] est un plancher (couleur = borne inférieure). '
    'Sous scénarios de censure plausibles (+0,2 à +0,4 mag, ou excès '
    'exponentiel d\'échelle 0,3), le rendement médian monte à %d-%d : '
    'l\'estimation prudente du tour 9 est conservée, et la spectroscopie '
    'demandée reste le seul typage.' % (round(med2), round(med4))
)

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print(json.dumps({k: res[k] for k in ('plancher', 'decalage_plus_0.2', 'decalage_plus_0.4',
                                      'exces_exponentiel_0.3')}, indent=1))
print()
print('validation:', res['validation_spherex']['lecture'])
print()
print(res['conclusion'])
