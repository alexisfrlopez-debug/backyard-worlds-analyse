#!/usr/bin/env python3
"""Tour 29 (v29) — Réajustement du modèle hiérarchique bayésien d_phot/d_Gaia.

Prompt 4 de l'évaluation : mêmes spécifications que tour12_hierarchical.py
(distances latentes, erreurs DR4 propagées, cassure ajustée a priori
U[60,200], décalage des ancrages drapeautés, graine fixée 20261216) sur :

  main130      : les 130 ancrages consolidés (120 du croisement principal
                 à π/σ ≥ 3 + 10 du balayage à π/σ ≥ 3)
  toutes149    : la variante sans coupure de sélection — TOUTES les
                 parallaxes mesurées (133 appariements du fichier des 171
                 + 16 ancrages validés du balayage, 3σ ou non)
  croisement133: sous-variante de contrôle — les 133 parallaxes mesurées
                 du seul croisement des 171 (comparaison tour 18 : facteur
                 1,20 [1,14-1,25], cassure 107 pc)

Chaînes longues (40 000 itérations réelles) : stockage éclairci
(thin_by=40) pour tenir en mémoire ; convergence contrôlée par R-hat
(split Gelman-Rubin) et ESS.

Usage : python3 tour29_modele130.py <main130|toutes149|croisement133>
Sortie : data/tour29_fit_<nom>.json (posteriors + diagnostics R-hat/ESS/PPC)
"""
import json
import sys

import numpy as np
import pandas as pd

ROOT = '/home/z/my-project'
CSV_GAIA = f'{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv'
CSV_BAL = f'{ROOT}/download/donnees/byw_gaia_dr4_balayage_complet.csv'
SEED = 20261216
N_WALK = 320
N_STORED = int(__import__('os').environ.get('V29_STORED', '1000'))   # pas stockés
THIN_BY = int(__import__('os').environ.get('V29_THIN', '40'))         # itérations réelles par pas stocké
N_BURN_STORED = int(__import__('os').environ.get('V29_BURN', '125'))  # burn-in stocké

FIT = sys.argv[1] if len(sys.argv) > 1 else 'main130'


# ------------------------------------------------------------------ données
def load_anchors():
    """(croisement_3sigma_120, balayage_3sigma_10, croisement_mesurees_133,
    balayage_mesurees_16)."""
    g = pd.read_csv(CSV_GAIA, encoding='utf-8-sig')
    ok120 = g[g['parallax_3sigma'] == True].reset_index(drop=True)  # noqa: E712
    assert len(ok120) == 120, len(ok120)
    mes133 = g[g['parallax_mas'].notna()].reset_index(drop=True)
    assert len(mes133) == 133, len(mes133)

    b = pd.read_csv(CSV_BAL, encoding='utf-8-sig')
    av = b[b['ancre_validee'] == True].reset_index(drop=True)  # noqa: E712
    assert len(av) == 16, len(av)
    av3 = av[(av['parallax_mas'].abs() / av['e_parallax_mas']) >= 3.0] \
        .reset_index(drop=True)
    assert len(av3) == 10, len(av3)
    return ok120, av3, mes133, av


def frame_arrays(df):
    return (df['parallax_corr_mas'].to_numpy(float),
            df['e_parallax_mas'].to_numpy(float),
            df['dist_est_pc'].to_numpy(float),
            df['unreliable_astrometry'].to_numpy(bool),
            df['dist_gaia_pc'].to_numpy(float))


ok120, av10, mes133, av16 = load_anchors()
if FIT == 'main130':
    parts = [frame_arrays(ok120), frame_arrays(av10)]
elif FIT == 'toutes149':
    parts = [frame_arrays(mes133), frame_arrays(av16)]
elif FIT == 'croisement133':
    parts = [frame_arrays(mes133)]
elif FIT == 'diag120':
    parts = [frame_arrays(ok120)]          # diagnostic : 120 ancrages seuls
else:
    sys.exit(f'fit inconnu : {FIT}')

W = np.concatenate([p[0] for p in parts])
S_ = np.concatenate([p[1] for p in parts])
DPHOT = np.concatenate([p[2] for p in parts])
FLAG = np.concatenate([p[3] for p in parts])
DGAIA = np.concatenate([p[4] for p in parts])
N = len(W)
LOG_DPHOT = np.log(DPHOT)
near_mask = DGAIA < 120
print(f'fit {FIT} : {N} ancrages ({FLAG.sum()} drapeautés, '
      f'{near_mask.sum()} à d < 120 pc)', flush=True)


# ------------------------------------------------------------------ modèle
def log_prior(theta):
    u = theta[:N]
    mu_n, mu_f, delta, ltau, db = theta[N:]
    if not (60.0 <= db <= 200.0):
        return -np.inf
    if np.any(u < np.log(10.0)) or np.any(u > np.log(1000.0)):
        return -np.inf
    return float(-0.5 * (mu_n / 0.5) ** 2 - 0.5 * (mu_f / 0.5) ** 2
                 - 0.5 * (delta / 0.3) ** 2
                 - 0.5 * ((ltau - np.log(0.25)) / 0.7) ** 2)


def log_like(theta):
    u = theta[:N]
    mu_n, mu_f, delta, ltau, db = theta[N:]
    d = np.exp(u)
    tau = np.exp(ltau)
    lp1 = -0.5 * ((W - 1000.0 / d) / S_) ** 2
    logr = LOG_DPHOT - u
    mu = np.where(d < db, mu_n, mu_f) + delta * FLAG
    lp2 = -0.5 * ((logr - mu) / tau) ** 2 - ltau
    return float(lp1.sum() + lp2.sum())


def log_prob(theta):
    lp = log_prior(theta)
    if not np.isfinite(lp):
        return -np.inf
    ll = log_like(theta)
    return lp + ll if np.isfinite(ll) else -np.inf


import emcee  # noqa: E402

rng = np.random.default_rng(SEED)
p0 = []
for _ in range(N_WALK):
    d0 = np.clip(1000.0 / W * rng.normal(1.0, 0.08, N), 12.0, 900.0)
    p0.append(np.concatenate([
        np.log(d0),
        [rng.normal(-0.24, 0.05),
         rng.normal(-0.70, 0.08),
         rng.normal(0.18, 0.05),
         rng.normal(np.log(0.25), 0.08),
         rng.normal(120.0, 6.0)],
    ]))
p0 = np.array(p0)

sampler = emcee.EnsembleSampler(N_WALK, N + 5, log_prob)
sampler.run_mcmc(p0, N_STORED, thin_by=THIN_BY, progress=False)
frac = float(np.mean(sampler.acceptance_fraction))
print(f'emcee : acceptation {frac:.3f}, {N_STORED} pas stockés '
      f'(thin_by {THIN_BY}, {N_STORED * THIN_BY} itérations réelles)',
      flush=True)

# ------------------------------------------- diagnostics : R-hat et ESS
raw = sampler.get_chain(discard=N_BURN_STORED)   # (stockés, marcheurs, params)
NAMES = ['mu_proche', 'mu_lointain', 'delta_drapeaux', 'log_tau', 'cassure_db']


def gelman_rubin(chains):
    """chains : (m, n) — m chaînes (moitiés de marcheurs), n pas."""
    m, n = chains.shape
    means = chains.mean(axis=1)
    W_ = chains.var(axis=1, ddof=1).mean()
    B_ = n * means.var(ddof=1)
    var_plus = (n - 1) / n * W_ + B_ / n
    return float(np.sqrt(var_plus / W_)) if W_ > 0 else float('nan')


rhats, esses = {}, {}
try:
    taus = sampler.get_autocorr_time(quiet=True) * THIN_BY  # temps réels
except Exception:
    taus = None
for k, nm in enumerate(NAMES):
    post = raw[:, :, N + k]                     # (stockés, marcheurs)
    half = post.shape[0] // 2
    chains = np.concatenate([post[:half], post[half:2 * half]],
                             axis=1).T           # (2×marcheurs, demi)
    rhats[nm] = round(gelman_rubin(chains), 4)
    if taus is not None and np.isfinite(taus[N + k]):
        esses[nm] = int(N_WALK * (N_STORED - N_BURN_STORED) * THIN_BY
                       / max(taus[N + k], 1.0))
    else:
        esses[nm] = None
tau_med = float(np.median(taus)) if taus is not None else float('nan')

# ------------------------------------------- postérieurs (chaîne éclaircie)
thin2 = max(1, int(np.median(taus[N:]) // 2 // THIN_BY)) if taus is not None else 5
chain = sampler.get_chain(discard=N_BURN_STORED, thin=thin2, flat=True)
print(f'chaîne postérieure : {len(chain)} échantillons (thin {thin2})',
      flush=True)

mu_n_s, mu_f_s, delta_s, ltau_s, db_s = (chain[:, N + k] for k in range(5))
fact_near = 1.0 / np.exp(mu_n_s)
fact_far = 1.0 / np.exp(mu_f_s)
delta_ratio = np.exp(delta_s)
tau_s = np.exp(ltau_s)


def q(x, p):
    return float(np.percentile(x, p))


# ------------- postérieur prédictif : couverture des log-rapports observés
idx = np.random.default_rng(SEED).choice(len(chain),
                                          size=min(4000, len(chain)),
                                          replace=False)
rng_ppc = np.random.default_rng(SEED + 1)
mu_arr = np.empty((len(idx), N))
tau_arr = np.empty(len(idx))
for j, i in enumerate(idx):
    d_i = np.exp(chain[i, :N])
    mu_arr[j] = np.where(d_i < chain[i, N + 4], chain[i, N],
                         chain[i, N + 1]) + chain[i, N + 2] * FLAG
    tau_arr[j] = np.exp(chain[i, N + 3])
pred = mu_arr + tau_arr[:, None] * rng_ppc.standard_normal(mu_arr.shape)
pred_lo = np.percentile(pred, 16, axis=0)
pred_hi = np.percentile(pred, 84, axis=0)
R_OBS = DPHOT / DGAIA
LOGR = np.log(R_OBS)
cov = float(np.mean((LOGR >= pred_lo) & (LOGR <= pred_hi)))
t_obs = float(np.median(LOGR[near_mask]))
t_rep = np.array([np.nanmedian(np.where(near_mask, pred[j], np.nan))
                  for j in range(len(pred))])
ppp = float(np.mean(t_rep <= t_obs))

res = {
    'fit': FIT, 'n_ancrages': int(N),
    'n_drapeautes': int(FLAG.sum()), 'n_proches_120pc': int(near_mask.sum()),
    'graine': SEED,
    'emcee': {'marcheurs': N_WALK, 'iterations_reelles': N_STORED * THIN_BY,
              'stockes': N_STORED, 'thin_by': THIN_BY,
              'burn_in_reel': N_BURN_STORED * THIN_BY,
              'acceptation': round(frac, 3),
              'autocorr_mediane_pas': (round(tau_med, 1)
                                       if tau_med == tau_med else None),
              'echantillons': int(len(chain))},
    'r_hat': rhats, 'ess': esses,
    'ppc': {'couverture_68pct_logratio': round(cov, 3),
            'ppp_mediane_proche': round(ppp, 3)},
    'facteur_proche_hierarchique': {
        'mediane': round(q(fact_near, 50), 3),
        'ic68': [round(q(fact_near, 16), 3), round(q(fact_near, 84), 3)],
        'ic95': [round(q(fact_near, 2.5), 3), round(q(fact_near, 97.5), 3)],
    },
    'facteur_lointain_hierarchique': {
        'mediane': round(q(fact_far, 50), 3),
        'ic68': [round(q(fact_far, 16), 3), round(q(fact_far, 84), 3)],
    },
    'cassure_db_pc': {
        'mediane': round(q(db_s, 50), 1),
        'ic68': [round(q(db_s, 16), 1), round(q(db_s, 84), 1)],
        'ic95': [round(q(db_s, 2.5), 1), round(q(db_s, 97.5), 1)],
    },
    'decalage_drapeaux': {
        'rapport_x': round(q(delta_ratio, 50), 3),
        'ic68': [round(q(delta_ratio, 16), 3), round(q(delta_ratio, 84), 3)],
    },
    'dispersion_tau': {
        'mediane': round(q(tau_s, 50), 3),
        'ic68': [round(q(tau_s, 16), 3), round(q(tau_s, 84), 3)],
    },
}
with open(f'{ROOT}/data/tour29_fit_{FIT}.json', 'w', encoding='utf-8') as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
print('OK :', f'{ROOT}/data/tour29_fit_{FIT}.json')
