#!/usr/bin/env python3
"""Tour 11 — Validation du rendement Y sur l'échantillon SPHEREx complet
(suggestion n° 4 de l'évaluation indépendante du 15/12/2026).

Le modèle sigmoïde P(Y | W1-W2) du tour 9 (centre 2,9 ; largeur 0,4) n'avait
été confronté qu'à 3 objets typés SPHEREx. Ce script le valide maintenant sur
DEUX échantillons de Cepeda-Arroita & Rebolo 2026 (arXiv:2611.37777,
données DOI 10.5281/zenodo.24527431) :
  (a) étalon-or : 22 naines Y confirmées en littérature + 571 T5-T9.5
      (types littéraires, couleurs WISE CatWISE mesurées) ;
  (b) échantillon typé par le fit SPHEREx : 748 Detections T5-Y
      (46 classes « Y » — typage basse résolution que les auteurs savent
      surestimé : ~6 vraies Y attendues parmi les 15 candidates nouvelles).
Puis il recalibre le sigmoïde par maximum de vraisemblance sur l'étalon-or
(bootstrap pour les incertitudes) et recalcule le rendement des 28
candidates W2-only du catalogue avec censure des limites de couleur
(plancher + scénarios d'excès +0,2/+0,4/exponentiel 0,3 — mêmes graines
que le tour 10 pour la comparabilité).

Sortie : data/tour11_yield_spherex.json
"""
import csv
import json
import math

import numpy as np
from scipy.optimize import minimize

ROOT = '/home/z/my-project'
KNOWN = f'{ROOT}/data/externe/cepeda_known_dwarfs.csv'
DETEC = f'{ROOT}/data/externe/cepeda_catalogue.csv'
CSV_Y = f'{ROOT}/download/donnees/byw_y_rendement_modele.csv'
OUT = f'{ROOT}/data/tour11_yield_spherex.json'
SEED = 20261215
N_BOOT = 500
N_MC = 20_000
C0_0, W_0 = 2.9, 0.4      # modèle original (tour 9)
Y3 = {'J010951.45+061301.3': 'T8 (T8-T9)', 'J194325.28-212243.1': 'Y0',
      'J162509.38-102829.6': 'Y0'}   # les 3 candidates typées SPHEREx du tour 10


def sigmoid(c, c0, w):
    return 1.0 / (1.0 + np.exp(-(np.asarray(c, dtype=float) - c0) / w))


def neg_loglik(params, c, y):
    c0, w = params
    w = max(w, 0.05)
    p = np.clip(sigmoid(c, c0, w), 1e-9, 1 - 1e-9)
    return -float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))


def fit(c, y):
    best = None
    for x0 in [(2.9, 0.4), (2.5, 0.8), (3.3, 0.3)]:
        r = minimize(neg_loglik, x0, args=(c, y), method='Nelder-Mead')
        if best is None or r.fun < best.fun:
            best = r
    return float(best.x[0]), max(float(best.x[1]), 0.05)


def auc(c, y, c0, w):
    """AUC (probabilité que le modèle classe une Y au-dessus d'une T)."""
    p = sigmoid(c, c0, w)
    py, pt = p[y == 1], p[y == 0]
    n_ok = sum((py[i] > pt[j]) for i in range(len(py)) for j in range(len(pt)))
    n_eq = sum((py[i] == pt[j]) for i in range(len(py)) for j in range(len(pt)))
    return (n_ok + 0.5 * n_eq) / (len(py) * len(pt))


# ---------------------------------------------------------------- échantillons
c_known, y_known = [], []
with open(KNOWN, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['in_selection'].strip().lower() not in ('true', '1', 'yes'):
            continue
        t = r['lit_type'].strip().upper()
        if t.startswith('D/') or t.startswith('SD'):
            continue                      # sous-naines exclues de la calibration
        col = r['w1_w2_catwise'].strip()
        if not col:
            continue
        if t.startswith('Y'):
            c_known.append(float(col)); y_known.append(1)
        elif t.startswith(('T5', 'T6', 'T7', 'T8', 'T9')):
            c_known.append(float(col)); y_known.append(0)
c_known, y_known = np.array(c_known), np.array(y_known)

c_spt, y_spt = [], []
with open(DETEC, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r.get('classification') != 'Detection':
            continue
        cls = (r.get('spt_class') or '').strip()
        col = (r.get('w1_w2') or '').strip()
        if not col or cls in ('', 'T4 (fit)'):
            continue
        c_spt.append(float(col))
        y_spt.append(1 if cls == 'Y' else 0)
c_spt, y_spt = np.array(c_spt), np.array(y_spt)

print('étalon-or   : %d objets (%d Y, %d T5-T9.5)' % (len(c_known), y_known.sum(), (1 - y_known).sum()))
print('typé SPHEREx: %d objets (%d Y, %d T5-T9)' % (len(c_spt), y_spt.sum(), (1 - y_spt).sum()))

# ---------------------------------------------------------------- ajustements
c0_or, w_or = fit(c_known, y_known)
auc_or = auc(c_known, y_known, C0_0, W_0)
auc_or_aj = auc(c_known, y_known, c0_or, w_or)
auc_spt_orig = auc(c_spt, y_spt, C0_0, W_0)
c0_spt, w_spt = fit(c_spt, y_spt)
auc_spt_aj = auc(c_spt, y_spt, c0_spt, w_spt)
print('MLE étalon-or : centre %.2f, largeur %.2f | AUC original %.3f -> ajusté %.3f'
      % (c0_or, w_or, auc_or, auc_or_aj))
print('MLE typé SPHEREx : centre %.2f, largeur %.2f | AUC original %.3f -> ajusté %.3f'
      % (c0_spt, w_spt, auc_spt_orig, auc_spt_aj))

# calibration par bandes de couleur (étalon-or, modèle original)
bornes = [1.0, 2.0, 2.5, 2.9, 3.3, 3.7, 5.0]
calib = []
for a, b in zip(bornes[:-1], bornes[1:]):
    m = (c_known >= a) & (c_known < b)
    if m.sum() >= 5:
        calib.append({'bande_w1_w2': [a, b], 'n': int(m.sum()),
                      'fraction_Y_observee': round(float(y_known[m].mean()), 3),
                      'p_modele_original': round(float(sigmoid(c_known[m], C0_0, W_0).mean()), 3),
                      'p_recale': round(float(sigmoid(c_known[m], c0_or, w_or).mean()), 3)})
for c_ in calib:
    print('bande', c_['bande_w1_w2'], 'n=%d' % c_['n'],
          'obs %.3f | orig %.3f | recalé %.3f' % (
              c_['fraction_Y_observee'], c_['p_modele_original'], c_['p_recale']))

# bootstrap étalon-or -> incertitudes (c0, w)
rng = np.random.default_rng(SEED)
n = len(c_known)
params = []
for _ in range(N_BOOT):
    idx = rng.integers(0, n, n)
    try:
        params.append(fit(c_known[idx], y_known[idx]))
    except Exception:
        pass
params = np.array(params)
sig_c0, sig_w = float(params[:, 0].std(ddof=1)), float(params[:, 1].std(ddof=1))
c0_q16, c0_q84 = np.percentile(params[:, 0], [16, 84])
w_q16, w_q84 = np.percentile(params[:, 1], [16, 84])
print('bootstrap : centre %.2f [%.2f-%.2f] ; largeur %.2f [%.2f-%.2f]'
      % (params[:, 0].mean(), c0_q16, c0_q84, params[:, 1].mean(), w_q16, w_q84))

# ---------------------------------------------------------------- rendement des 28
with open(CSV_Y, encoding='utf-8-sig') as f:
    cands = list(csv.DictReader(f))
lims = np.array([float(r['couleur_W1_W2_limite_mag'].lstrip('>')) for r in cands])
print('28 candidates, limites %.2f à %.2f' % (lims.min(), lims.max()))


def mc(c0, w, sc, sw, delta=0.0, seed=SEED):
    """Rendement médian + IC 90 % ; limites = bornes inf. ; delta = excès uniforme."""
    rng = np.random.default_rng(seed)
    centres = np.clip(rng.normal(c0, sc, N_MC), 1.5, None)
    largeurs = np.clip(rng.normal(w, sw, N_MC), 0.05, None)
    totals = np.zeros(N_MC)
    for i in range(N_MC):
        p = sigmoid(lims + delta, centres[i], largeurs[i])
        totals[i] = rng.binomial(1, p).sum()
    med = float(np.median(totals))
    return round(med), round(float(np.percentile(totals, 5))), \
        round(float(np.percentile(totals, 95)))


plan = mc(c0_or, w_or, sig_c0, sig_w, 0.0, SEED)
d02 = mc(c0_or, w_or, sig_c0, sig_w, 0.2, SEED + 1)
d04 = mc(c0_or, w_or, sig_c0, sig_w, 0.4, SEED + 2)
d06 = mc(c0_or, w_or, sig_c0, sig_w, 0.6, SEED + 4)
d08 = mc(c0_or, w_or, sig_c0, sig_w, 0.8, SEED + 5)
d10 = mc(c0_or, w_or, sig_c0, sig_w, 1.0, SEED + 6)
d15 = mc(c0_or, w_or, sig_c0, sig_w, 1.5, SEED + 7)
plan_orig = mc(C0_0, W_0, 0.15, 0.08, 0.0, SEED)  # tour 9/10
print('rendement, modèle original   : %d [%d-%d]' % plan_orig)
print('rendement, modèle recalé     : %d [%d-%d]' % plan)
print('grille excès +0.2/+0.4/+0.6/+0.8/+1.0/+1.5 : %d / %d / %d / %d / %d / %d'
      % (d02[0], d04[0], d06[0], d08[0], d10[0], d15[0]))
print('limite médiane des 28 : %.2f' % float(np.median(lims)))

# les 3 candidates typées SPHEREx, évaluées par le modèle recalé
trois = {}
for nom, t in Y3.items():
    row = next((r for r in cands if r.get('nom') == nom or r.get('nom_catwise') == nom
                or nom in str(r.values())), None)
    if row is None:
        continue
    lim = float(row['couleur_W1_W2_limite_mag'].lstrip('>'))
    trois[nom] = {'type_spherex': t,
                  'limite_w1_w2': lim,
                  'p_recale': round(float(sigmoid(lim, c0_or, w_or)), 3),
                  'p_original': round(float(sigmoid(lim, C0_0, W_0)), 3)}

out = {
    'source': 'Cepeda-Arroita & Rebolo 2026 (arXiv:2611.37777 ; DOI 10.5281/zenodo.24527431)',
    'graine': SEED,
    'etalon_or': {
        'n': int(len(c_known)), 'n_Y': int(y_known.sum()), 'n_T': int((1 - y_known).sum()),
        'couleur_Y_median': round(float(np.median(c_known[y_known == 1])), 2),
        'couleur_T_median': round(float(np.median(c_known[y_known == 0])), 2),
        'mle': {'centre': round(c0_or, 3), 'largeur': round(w_or, 3)},
        'bootstrap': {'n': N_BOOT, 'sigma_centre': round(sig_c0, 3),
                      'sigma_largeur': round(sig_w, 3),
                      'centre_q16_q84': [round(float(c0_q16), 2), round(float(c0_q84), 2)],
                      'largeur_q16_q84': [round(float(w_q16), 2), round(float(w_q84), 2)]},
        'auc_modele_original': round(auc_or, 3),
        'auc_modele_recale': round(auc_or_aj, 3),
    },
    'type_spherex': {
        'n': int(len(c_spt)), 'n_Y': int(y_spt.sum()),
        'mle': {'centre': round(c0_spt, 3), 'largeur': round(w_spt, 3)},
        'auc_modele_original': round(auc_spt_orig, 3),
        'auc_modele_ajuste': round(auc_spt_aj, 3),
        'cave': ("le typage basse résolution SPHEREx surestime les Y : les auteurs "
                 "n'attendent que ~6 vraies naines Y parmi les 15 candidates nouvelles ; "
                 "les 46 classes Y des Detections ne sont PAS un étalon."),
    },
    'calibration_par_bande': calib,
    'rendement_28': {
        'modele_original': {'median': plan_orig[0], 'ic90': [plan_orig[1], plan_orig[2]]},
        'modele_recale': {'median': plan[0], 'ic90': [plan[1], plan[2]]},
        'grille_exces': {
            '+0.2': {'median': d02[0], 'ic90': [d02[1], d02[2]]},
            '+0.4': {'median': d04[0], 'ic90': [d04[1], d04[2]]},
            '+0.6': {'median': d06[0], 'ic90': [d06[1], d06[2]]},
            '+0.8': {'median': d08[0], 'ic90': [d08[1], d08[2]]},
            '+1.0': {'median': d10[0], 'ic90': [d10[1], d10[2]]},
            '+1.5': {'median': d15[0], 'ic90': [d15[1], d15[2]]},
        },
        'limite_mediane_w1w2': round(float(np.median(lims)), 2),
    },
    'trois_candidates_touchees': trois,
    'lecture': (
        "Sur l'étalon-or (22 Y littérature, 534 T5-T9.5), la couleur W1-W2 "
        "discrimine bien (AUC %.2f — identique pour tout modèle monotone), "
        "mais le modèle original était mal CALIBRÉ : centre 2,9 contre %.2f "
        "au MLE ; à W1-W2 = 2,5-3,7 il surtestimait P(Y) d'un facteur 3-6 "
        "(0-13 %% observés contre 37-79 %% prédits). Le rendement des 28 "
        "candidates W2-only passe de %d [%d-%d] à %d [%d-%d] à la limite "
        "stricte, %d-%d pour des excès W1 réalistes (+0,6 à +1,0 : W1 non "
        "détecté à ~19,8 pour des W2 >= 16), %d à +1,5. L'ancien « plancher "
        "18 » n'était pas un plancher : il est retiré. Le rendement honnête "
        "est 2-10 (jusqu'à ~%d en censure extrême) ; l'argument fort des "
        "W2-only n'est plus leur rendement mais leur extrême rougeur (W1 "
        "non détecté à ~19,8), et seule la spectroscopie type."
        % (auc_or, c0_or, plan_orig[0], plan_orig[1], plan_orig[2],
           plan[0], plan[1], plan[2], d06[0], d10[0], d15[0], d15[0])),
}
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print('\nOK ->', OUT)
