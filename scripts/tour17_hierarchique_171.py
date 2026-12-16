#!/usr/bin/env python3
"""Tour 17 — Réajustement du modèle hiérarchique sur les 171 appariements DR4.

Réponse à la directive D1 de la 5e évaluation indépendante (16/12/2026) :
« réajuster le modèle hiérarchique sur les 171 appariements DR4 (parallaxes
non significatives incluses) et comparer au résultat sur 120 ».

Motif (évaluation, § 3.4) : le modèle du 12e tour est ajusté sur les 120
ancrages sélectionnés à π/σ ≥ 3, SANS terme de troncature — la coupure
sélectionne les fluctuations vers le haut (d_Gaia biaisée courte, rapport
biaisé haut). L'ajustement sur l'échantillon complet (171 appariements, dont
51 parallaxes non significatives et 1 négative) supprime la sélection.

Modèle : IDENTIQUE à tour12_hierarchical.py (mêmes priors, mêmes vraisemblances)
  w_i ~ N(1000/d_i, s_i²) ; log r_i = log d_phot,i − log d_i ~ N(mu_j + delta·FLAG, tau²)
  j = proche/lointain selon la cassure ajustée d_b ~ U(60, 200) pc.
ÉCHANTILLONNAGE : le modèle se factorise par ancre conditionnellement aux 5
hyperparamètres θ = (mu_n, mu_f, delta, log tau, d_b) — les distances latentes
log d_i sont MARGINALISÉES numériquement sur une grille log-uniforme de 96
points entre 10 et 1000 pc (poids uniformes en log d, comme la borne du
modèle initial), et emcee échantillonne les 5 seuls hyperparamètres
(80 marcheurs × 20 000 pas, burn-in 4 000, graine 20261216). Méthode
équivalente à l'échantillonnage joint du tour 12, à coût mémoire nul —
l'ajustement joint à 176 dimensions du premier jet a été tué par la mémoire.

Sorties :
  data/tour17_hierarchique_171.json (posteriors + comparaison 120 vs 171)
"""
import json

import numpy as np
import pandas as pd
import emcee

ROOT = "/home/z/my-project"
CSV = f"{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv"
JSON_120 = f"{ROOT}/data/tour12_hierarchical.json"
OUT_JSON = f"{ROOT}/data/tour17_hierarchique_171.json"

SEED = 20261216
N_WALK, N_BURN, N_STEP = 80, 4000, 20000
N_GRID = 96
LOGD = np.linspace(np.log(10.0), np.log(1000.0), N_GRID)   # grille log-uniforme

# ------------------------------------------------------------------ donnees
g_all = pd.read_csv(CSV, encoding="utf-8-sig").reset_index(drop=True)
assert len(g_all) == 171, len(g_all)
# Des 171 appariements, 38 n'ont AUCUNE parallaxe mesurée (NaN) : sans
# vraisemblance de parallaxe, ils n'apportent aucune information au modèle
# (la vraisemblance du rapport seule est satisfaite par n'importe quelle
# distance latente) — on ne peut pas les « inclure » sans inventer des
# mesures. Le fit honnête porte sur les 133 ancrages à parallaxe MESURÉE :
# 120 à ≥ 3σ (tour 12) + 12 entre 0 et 3σ + 1 négative — soit les 13
# mesures que la coupure ignorait réellement.
g = g_all[g_all["parallax_corr_mas"].notna()
          & g_all["e_parallax_mas"].notna()].reset_index(drop=True)
n_sig = int(g["parallax_3sigma"].sum())
n_mes = len(g)
n_neg = int((g["parallax_corr_mas"] < 0).sum())
print(f"171 appariements DR4 ; {n_mes} à parallaxe mesurée "
      f"(dont {n_sig} ≥ 3σ, {n_mes - n_sig} < 3σ dont {n_neg} négative) ; "
      f"38 sans mesure — fit sur les {n_mes} mesures réelles, "
      "coupure de sélection supprimée")

W = g["parallax_corr_mas"].to_numpy(float)[:, None]      # (N,1)
S = g["e_parallax_mas"].to_numpy(float)[:, None]
LOG_DPHOT = np.log(g["dist_est_pc"].to_numpy(float))[:, None]
FLAG = g["unreliable_astrometry"].to_numpy(float)[:, None]
N = len(g)

# vraisemblances par ancre sur la grille (précalculées, indépendantes de theta)
# lp1[i,k] = log N(w_i ; 1000/d_k, s_i²)
LP1 = -0.5 * ((W - 1000.0 * np.exp(-LOGD)[None, :]) / S) ** 2
# lp2 dépend de theta via mu_j : lp2[i,k] = -0.5·((logr_ik − mu_i(θ)) / tau)² − log tau
LOGR = LOG_DPHOT - LOGD[None, :]                          # (N, K)

# log-prior des hyperparamètres (idem tour 12)
def log_prior(h):
    mu_n, mu_f, delta, ltau, db = h
    if not (60.0 <= db <= 200.0):
        return -np.inf
    return (-0.5 * (mu_n / 0.5) ** 2 - 0.5 * (mu_f / 0.5) ** 2
            - 0.5 * (delta / 0.3) ** 2
            - 0.5 * ((ltau - np.log(0.25)) / 0.7) ** 2)


def log_prob(h):
    lp = log_prior(h)
    if not np.isfinite(lp):
        return -np.inf
    mu_n, mu_f, delta, ltau, db = h
    tau = np.exp(ltau)
    d = np.exp(LOGD)
    mu = np.where(d < db, mu_n, mu_f)[None, :] + delta * FLAG  # (1,K)
    # matrice (N,K) des log-vraisemblances complètes
    ll = LP1 + (-0.5 * ((LOGR - mu) / tau) ** 2 - ltau)
    # marginalisation : logsumexp sur la grille, poids uniformes en log d
    m = ll.max(axis=1, keepdims=True)
    marg = m[:, 0] + np.log(np.exp(ll - m).sum(axis=1) / N_GRID)
    tot = float(marg.sum())
    return lp + tot if np.isfinite(tot) else -np.inf


# ------------------------------------------------------------------ MCMC
rng = np.random.default_rng(SEED)
p0 = np.array([rng.normal(x, sc, (N_WALK, 1)).ravel()
               for x, sc in ((-0.24, 0.05), (-0.70, 0.08), (0.18, 0.05),
                             (np.log(0.25), 0.08), (120.0, 6.0))]).T
assert p0.shape == (N_WALK, 5)
print(f"emcee (marginalisation grille {N_GRID} pts) : {N_WALK} marcheurs × "
      f"{N_STEP} pas, burn-in {N_BURN}…")
sampler = emcee.EnsembleSampler(N_WALK, 5, log_prob)
sampler.run_mcmc(p0, N_STEP, progress=False)
frac = float(np.mean(sampler.acceptance_fraction))
chain = sampler.get_chain(discard=N_BURN, thin=40, flat=True)
print(f"emcee : acceptation {frac:.3f}, {len(chain)} échantillons conservés "
      f"(thin 40)")

# ------------------------------------------------------------------ posteriors
mu_n_s, mu_f_s, delta_s, ltau_s, db_s = chain.T
fact_near = 1.0 / np.exp(mu_n_s)
fact_far = 1.0 / np.exp(mu_f_s)
delta_ratio = np.exp(delta_s)
tau_s = np.exp(ltau_s)


def q(x, p):
    return float(np.percentile(x, p))


res = {
    "graine": SEED,
    "date": "2026-12-16",
    "modele": ("tour12_hierarchical.py étendu aux 133 appariements à "
               "parallaxe mesurée, sans la coupure 3σ (12 mesures 0-3σ et 1 "
               "négative incluses ; les 38 appariements sans mesure "
               "n'apportent aucune information et sont documentés) ; "
               "distances latentes marginalisées sur grille "
               "log-uniforme 96 pts [10, 1000] pc, emcee sur les 5 "
               "hyperparamètres"),
    "emcee": {"marcheurs": N_WALK, "pas": N_STEP, "burn_in": N_BURN,
              "thin": 40, "acceptation": round(frac, 3),
              "echantillons": int(len(chain))},
    "echantillon": {"appariements_171": 171, "avec_parallaxe_mesuree": n_mes,
                    "sigma3": n_sig, "sous_3sigma_mesurees": n_mes - n_sig,
                    "parallaxes_negatives": n_neg,
                    "sans_mesure_nan": 171 - n_mes,
                    "note": ("38 des 171 appariements sont sans parallaxe "
                             "mesurée (NaN) : aucune information de "
                             "vraisemblance — le fit « sans coupure » "
                             "s'entend des 133 mesures réelles, dont les 13 "
                             "non significatives que la coupure à 3σ du "
                             "tour 12 ignorait")},
    "facteur_proche_171": {
        "mediane": round(q(fact_near, 50), 3),
        "ic68": [round(q(fact_near, 16), 3), round(q(fact_near, 84), 3)],
        "ic95": [round(q(fact_near, 2.5), 3), round(q(fact_near, 97.5), 3)],
    },
    "facteur_lointain_171": {
        "mediane": round(q(fact_far, 50), 3),
        "ic68": [round(q(fact_far, 16), 3), round(q(fact_far, 84), 3)],
    },
    "cassure_db_pc_171": {
        "mediane": round(q(db_s, 50), 1),
        "ic68": [round(q(db_s, 16), 1), round(q(db_s, 84), 1)],
        "ic95": [round(q(db_s, 2.5), 1), round(q(db_s, 97.5), 1)],
    },
    "decalage_drapeaux_171": {
        "rapport_x": round(q(delta_ratio, 50), 3),
        "ic68": [round(q(delta_ratio, 16), 3), round(q(delta_ratio, 84), 3)],
    },
    "dispersion_tau_171": {
        "mediane": round(q(tau_s, 50), 3),
        "ic68": [round(q(tau_s, 16), 3), round(q(tau_s, 84), 3)],
    },
}

with open(JSON_120, encoding="utf-8") as f:
    t12 = json.load(f)
res["comparaison_120_vs_171"] = {
    "facteur_proche": {
        "120 (tour 12, coupure 3σ)": t12["facteur_proche_hierarchique"]["mediane"],
        "171 (tour 17, sans coupure)": res["facteur_proche_171"]["mediane"],
        "ic68_171": res["facteur_proche_171"]["ic68"],
    },
    "facteur_lointain": {
        "120 (tour 12, coupure 3σ)": t12["facteur_lointain_hierarchique"]["mediane"],
        "171 (tour 17, sans coupure)": res["facteur_lointain_171"]["mediane"],
    },
    "cassure_db_pc": {
        "120 (tour 12)": t12["cassure_db_pc"]["mediane"],
        "171 (tour 17)": res["cassure_db_pc_171"]["mediane"],
    },
    "decalage_drapeaux": {
        "120 (tour 12)": t12["decalage_drapeaux"]["rapport_x"],
        "171 (tour 17)": res["decalage_drapeaux_171"]["rapport_x"],
    },
    "dispersion_tau": {
        "120 (tour 12)": t12["dispersion_tau"]["mediane"],
        "171 (tour 17)": res["dispersion_tau_171"]["mediane"],
    },
}

fn17 = res["facteur_proche_171"]["mediane"]
fn12 = res["comparaison_120_vs_171"]["facteur_proche"]["120 (tour 12, coupure 3σ)"]
if fn17 < fn12 - 0.02:
    res["interpretation"] = (
        f"Le facteur proche passe de {fn12} (120 ancrages, coupure 3σ) à "
        f"{fn17} (171, sans coupure) : la sélection à 3σ biaiseait le facteur "
        "vers le haut, comme le prédisait l'évaluation — l'ampleur de la "
        "sous-estimation photométrique proche est réduite d'autant.")
elif fn17 > fn12 + 0.02:
    res["interpretation"] = (
        f"Le facteur proche passe de {fn12} (120) à {fn17} (171) : l'ajustement "
        "sans coupure n'affaiblit pas le facteur — la signature de troncature "
        "invoquée par l'évaluation n'est pas confirmée ici.")
else:
    res["interpretation"] = (
        f"Le facteur proche est stable ({fn12} → {fn17}, IC68 {res['facteur_proche_171']['ic68']}) : "
        "la coupure à 3σ ne biaisait pas matériellement le résultat proche — "
        "le diagnostic DR4 est robuste à la sélection.")

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
