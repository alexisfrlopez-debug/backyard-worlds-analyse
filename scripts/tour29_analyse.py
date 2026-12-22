#!/usr/bin/env python3
"""Tour 29 (v29) — analyse consolidée : binarité, rendement, réconciliation.

Prompt 4 :
  - intervalle d'amplitude unique réconciliant les estimateurs (130
    ancrages) et comparaison à la prescription publiée ;
  - test « binarité non résolue » pour l'excès de M_G des ancrages
    lointains : décalage maximal (≤ 0,75 mag pour des binaires égales),
    fraction de binaires nécessaire pour 1,6 mag observés — conclusion
    honnête ;
  - sensibilité du rendement Y à la complétude c(W2) extrapolée
    (scénarios bas/haut) et propagation dans les P(Y) publiées.

Sorties :
  data/tour29_modele130.json          (synthèse consolidée)
  download/donnees/byw_spherex_completude_PY_v29.csv  (P(Y) propagées)
"""
import json

import numpy as np
import pandas as pd

ROOT = '/home/z/my-project'
DL = f'{ROOT}/download'
SEED = 20261216

fit_main = json.load(open(f'{ROOT}/data/tour29_fit_main130.json'))
fit_toutes = json.load(open(f'{ROOT}/data/tour29_fit_toutes149.json'))
fit_133 = json.load(open(f'{ROOT}/data/tour29_fit_croisement133.json'))

# ------------------------------------------------- données 130 ancrages
g = pd.read_csv(f'{DL}/donnees/byw_gaia_dr4_parallaxes.csv',
                encoding='utf-8-sig')
ok120 = g[g['parallax_3sigma'] == True].reset_index(drop=True)  # noqa: E712
b = pd.read_csv(f'{DL}/donnees/byw_gaia_dr4_balayage_complet.csv',
                encoding='utf-8-sig')
av3 = b[(b['ancre_validee'] == True)  # noqa: E712
        & ((b['parallax_mas'].abs() / b['e_parallax_mas']) >= 3.0)]
cols = ['dist_gaia_pc', 'dist_est_pc', 'rapport_dist_phot_gaia',
        'unreliable_astrometry']
part1 = ok120[cols].copy()
part2 = pd.DataFrame({
    'dist_gaia_pc': av3['dist_gaia_pc'],
    'dist_est_pc': av3['dist_est_pc'],
    'rapport_dist_phot_gaia': av3['dist_est_pc'] / av3['dist_gaia_pc'],
    'unreliable_astrometry': av3['unreliable_astrometry'],
})
a130 = pd.concat([part1, part2], ignore_index=True)
assert len(a130) == 130

# --------------------------------------------- estimateurs réconciliés
plein = 1.0 / float(a130[a130['dist_gaia_pc'] < 120]
                    ['rapport_dist_phot_gaia'].median())
propres = 1.0 / float(a130[(a130['dist_gaia_pc'] < 120)
                           & (~a130['unreliable_astrometry'])
                           ]['rapport_dist_phot_gaia'].median())
LK = 1.28
hier = fit_main['facteur_proche_hierarchique']['mediane']
vals = {'plein_echantillon_120pc': round(plein, 3),
        'propres_120pc': round(propres, 3),
        'lutz_kelker': LK,
        'hierarchique_130': hier}
intervalle = [round(min(vals.values()), 2), round(max(vals.values()), 2)]
publie = [1.12, 1.28]
inchangé = intervalle == publie

# --------------------------------------------- test binarité non résolue
EXCES_OBS = 1.6          # mag : médiane des ancrages lointains AU-DESSUS de
                         # la séquence M_G = 0,34×spt + 12,8 (surbrillance)
DMAX_EQ = 2.5 * np.log10(2.0)     # binaires égales : 0,752 mag de surbrillance
N_DIST, N_MC = 18, 200_000
rng = np.random.default_rng(SEED)


def mediane_exces(f, q_lo=1.0, q_hi=1.0):
    """Médiane de la surbrillance pour une fraction f de binaires (rapport de
    flux q ~ U[q_lo, q_hi], q = 1 pour des égales)."""
    q = rng.uniform(q_lo, q_hi, (N_MC, N_DIST))
    binaires = rng.random((N_MC, N_DIST)) < f
    dm = np.where(binaires, 2.5 * np.log10(1.0 + q * q), 0.0)
    return np.median(dm, axis=1)


grid = np.linspace(0.0, 1.0, 21)
med_eq = {round(f, 2): float(np.mean(mediane_exces(f))) for f in grid}
# fraction nécessaire : excès médian de 1,6 mag exigé, 0,752 par binaire égale
f_req_egales = EXCES_OBS / DMAX_EQ
# binaires inégales (q ~ U[0.3, 1]) : surbrillance individuelle ≤ 0,752
med_ineg_sat = float(np.mean(mediane_exces(1.0, 0.3, 1.0)))
binarité_suffit = bool(med_eq[1.0] >= EXCES_OBS)
conclusion_binarite = (
    'La binarité non résolue seule ne peut pas expliquer les 1,6 mag : le '
    'décalage maximal d\'une binaire égale est 0,752 mag (2× flux), donc '
    'même 100 % de binaires égales plafonnent l\'excès médian à 0,75 mag '
    '(0,38 mag pour des binaires inégales q ~ U[0,3-1]). Il faudrait une '
    'fraction effective de '
    f'{f_req_egales:.2f} ({f_req_egales*100:.0f} %) pour atteindre 1,6 mag '
    '— impossible (> 100 %). L\'excès exige la physique (métallicité/'
    'sous-naines) ou les systématiques astrométriques, pas la binarité.'
)

# --------------------------------------------- sensibilité c(W2) du rendement
comp = pd.read_csv(f'{DL}/donnees/byw_spherex_completude_PY.csv')
f_bas, f_haut = 0.85, 1.15


def update_py(p_y, p_t, p_c, c):
    nd = 1.0 - c
    return p_y * nd / (p_y * nd + p_t * nd + p_c)


rows = []
for _, r in comp.iterrows():
    c = r['c_T_W2']
    c_lo, c_hi = c * f_bas, min(c * f_haut, 0.995)
    upd = (r['dans_domaine'] == 'oui') and (r['retrouvee_spherex'] == 'non')
    p_av = r['P_Y_avant']
    py_c = update_py(p_av, r['P_T_avant'], r['P_cont_avant'], c) if upd else p_av
    py_l = update_py(p_av, r['P_T_avant'], r['P_cont_avant'], c_lo) if upd else p_av
    py_h = update_py(p_av, r['P_T_avant'], r['P_cont_avant'], c_hi) if upd else p_av
    rows.append({
        'nom_catwise': r['nom_catwise'], 'W2_mag': r['W2_mag'],
        'dans_domaine': r['dans_domaine'],
        'retrouvee_spherex': r['retrouvee_spherex'],
        'c_W2_central': round(c, 3), 'c_W2_bas': round(c_lo, 3),
        'c_W2_haut': round(c_hi, 3),
        'mise_a_jour': 'oui' if upd else 'non',
        'P_Y_avant': round(p_av, 3),
        'P_Y_apres_central': round(py_c, 3),
        'P_Y_apres_bas_c': round(py_l, 3),
        'P_Y_apres_haut_c': round(py_h, 3),
    })
prop = pd.DataFrame(rows)
Y_avant = float(comp['P_Y_avant'].sum())
Y_central = float(prop['P_Y_apres_central'].sum())
Y_bas_c = float(prop['P_Y_apres_bas_c'].sum())
Y_haut_c = float(prop['P_Y_apres_haut_c'].sum())
prop.to_csv(f'{DL}/donnees/byw_spherex_completude_PY_v29.csv',
            index=False, encoding='utf-8')

# le rendement publié avant mise à jour (2,5) vs après neutre (2,1)
Y_publie_avant, Y_publie_apres = 2.5, 2.1

res = {
    'ajustement_main130': fit_main,
    'variante_sans_coupure_149': fit_toutes,
    'controle_croisement_133': fit_133,
    'estimateurs_reconcilies_130': vals,
    'intervalle_publie_v29': intervalle,
    'intervalle_v26': publie,
    'intervalle_inchange': inchangé,
    'cassure_main130': fit_main['cassure_db_pc'],
    'cassure_v26_publiee': {'mediane': 112.0, 'ic68': [100.0, 124.0]},
    'binarite': {
        'exces_observe_mag': EXCES_OBS,
        'decalage_max_egales': round(DMAX_EQ, 3),
        'fraction_necessaire_egales': round(f_req_egales, 2),
        'mediane_excens_100pct_egales': round(med_eq[1.0], 3),
        'mediane_exces_100pct_inegales_q03_1': round(med_ineg_sat, 3),
        'binarite_seule_suffit': binarité_suffit,
        'conclusion': conclusion_binarite,
    },
    'rendement_Y': {
        'somme_P_Y_avant': round(Y_avant, 2),
        'somme_P_Y_apres_central': round(Y_central, 2),
        'somme_P_Y_scenarios': {
            'c_bas_0.85': round(Y_bas_c, 2),
            'c_haut_1.15': round(Y_haut_c, 2)},
        'intervalle_publie': [round(min(Y_central, Y_bas_c, Y_haut_c), 2),
                              round(max(Y_central, Y_bas_c, Y_haut_c), 2)],
        'concordance_valeurs_publiees': {
            'avant': Y_publie_avant, 'apres_neutre': Y_publie_apres,
            'recalcule_avant': round(Y_avant, 2),
            'recalcule_apres': round(Y_central, 2)},
        'csv': 'download/donnees/byw_spherex_completude_PY_v29.csv',
    },
}
with open(f'{ROOT}/data/tour29_modele130.json', 'w', encoding='utf-8') as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in res.items()
                  if k not in ('ajustement_main130', 'variante_sans_coupure_149',
                               'controle_croisement_133')},
                 indent=1, ensure_ascii=False))
print('OK : data/tour29_modele130.json + '
      'download/donnees/byw_spherex_completude_PY_v29.csv')
