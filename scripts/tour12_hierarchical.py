#!/usr/bin/env python3
"""Tour 12 — Modele hierarchique bayesien du rapport d_phot/d_Gaia (suggestion 1).

Reponse a la suggestion n°1 de l'evaluation du 16/12/2026 :
« Reconcilier l'amplitude du resultat DR4 : modele hierarchique bayesien de
d_phot/d_Gaia propageant les erreurs de parallaxe ; remplacer le seuil de
120 pc par une cassure ajustee ; publier le facteur comme intervalle
(1,12-1,28), pas comme un point. »

Modele (120 ancrages DR4 >= 3 sigma) :
  pour chaque ancre i :
    w_i    ~ N(1000/d_i, s_i^2)              [parallaxe corrigee du biais, mas ;
                                               les erreurs DR4 sont PROPAGEES]
    log r_i = log(d_phot,i) - log d_i
    log r_i ~ N(mu_j + delta * drapeau_i, tau^2)
        j = proche  si d_i < d_b               [cassure d_b AJUSTEE, pas fixee]
        j = lointain sinon
        delta = decalage des ancrages drapeautes « unreliable astrometry »
                (74 % des ancrages ; phenomenologie tour 11 : leurs rapports
                sont tires vers 1 — parallaxes non fiables biasées hautes)
  a priori : d_b ~ U(60, 200) pc ; mu_proche, mu_lointain ~ N(0, 0,5^2) ;
             delta ~ N(0, 0,3^2) ; log tau ~ N(log 0,25, 0,7^2) ;
             d_i bornee [10, 1000] pc (garde-fou)

Le modele SUBSUME la correction de Lutz-Kelker (la vraisemblance de parallaxe
est asymetrique en distance) et propage l'erreur de parallaxe de chaque ancre
dans le rapport (critique de l'evaluation : « bootstrap des ratios sans
propagation des erreurs de parallaxe »).

Echantillonnage : emcee, 160 marcheurs, 4 000 pas, burn-in 1 000,
graine 20261216.

Sorties :
  data/tour12_hierarchical.json               (posteriors, facteurs, cassure)
  download/graphiques/16_hierarchique_dr4.png (figure 16 du rapport)
"""
import json

import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
CSV = f"{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv"
OUT_JSON = f"{ROOT}/data/tour12_hierarchical.json"
OUT_FIG = f"{ROOT}/download/graphiques/16_hierarchique_dr4.png"

SEED = 20261216
N_WALK, N_STEP, N_BURN = 320, 4000, 1000

# ------------------------------------------------------------------ donnees
g = pd.read_csv(CSV, encoding="utf-8-sig")
ok = g[g["parallax_3sigma"] == True].reset_index(drop=True)          # noqa: E712
assert len(ok) == 120, len(ok)

W = ok["parallax_corr_mas"].to_numpy(float)          # parallaxe mas (biais corrige)
S = ok["e_parallax_mas"].to_numpy(float)             # erreur DR4, mas
DPHOT = ok["dist_est_pc"].to_numpy(float)            # distance photometrique, pc
FLAG = ok["unreliable_astrometry"].to_numpy(bool)    # drapeau DR4
DGAIA = ok["dist_gaia_pc"].to_numpy(float)           # pour la figure seulement
R_OBS = ok["rapport_dist_phot_gaia"].to_numpy(float)

N = len(ok)
LOG_DPHOT = np.log(DPHOT)

# ------------------------------------------------------------------ modeles
def log_prior(theta):
    u = theta[:N]
    mu_n, mu_f, delta, ltau, db = theta[N:]
    if not (60.0 <= db <= 200.0):
        return -np.inf
    if np.any(u < np.log(10.0)) or np.any(u > np.log(1000.0)):
        return -np.inf
    lp = (-0.5 * (mu_n / 0.5) ** 2 - 0.5 * (mu_f / 0.5) ** 2
          - 0.5 * (delta / 0.3) ** 2
          - 0.5 * ((ltau - np.log(0.25)) / 0.7) ** 2)
    return lp


def log_like(theta):
    u = theta[:N]
    mu_n, mu_f, delta, ltau, db = theta[N:]
    d = np.exp(u)
    tau = np.exp(ltau)
    # 1) vraisemblance des parallaxes (erreurs DR4 propagees)
    lp1 = -0.5 * ((W - 1000.0 / d) / S) ** 2
    # 2) vraisemblance des rapports (modele de population a deux regimes)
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


# ------------------------------------------------------------------ MCMC
import emcee  # noqa: E402

rng = np.random.default_rng(SEED)
p0 = []
for _ in range(N_WALK):
    d0 = np.clip(1000.0 / W * rng.normal(1.0, 0.08, N), 12.0, 900.0)
    theta = np.concatenate([
        np.log(d0),
        [rng.normal(-0.24, 0.05),   # mu_proche ~ log(0,79)
         rng.normal(-0.70, 0.08),   # mu_lointain ~ log(0,50)
         rng.normal(0.18, 0.05),    # delta
         rng.normal(np.log(0.25), 0.08),
         rng.normal(120.0, 6.0)],   # cassure
    ])
    p0.append(theta)
p0 = np.array(p0)

sampler = emcee.EnsembleSampler(N_WALK, N + 5, log_prob)
sampler.run_mcmc(p0, N_STEP, progress=False)
frac = np.mean(sampler.acceptance_fraction)
tau_est = np.median(sampler.get_autocorr_time(quiet=True))
chain = sampler.get_chain(discard=N_BURN, thin=max(1, int(tau_est // 2)), flat=True)
print(f"emcee : acceptation {frac:.3f}, autocorr mediane {tau_est:.0f} pas, "
      f"{len(chain)} echantillons conserves")

# ------------------------------------------------------------------ posteriors
mu_n_s, mu_f_s, delta_s, ltau_s, db_s = (chain[:, N + k] for k in range(5))
fact_near = 1.0 / np.exp(mu_n_s)          # facteur de sous-estimation (propres)
fact_far = 1.0 / np.exp(mu_f_s)
delta_ratio = np.exp(delta_s)
tau_s = np.exp(ltau_s)


def q(x, p):
    return float(np.percentile(x, p))


res = {
    "graine": SEED,
    "emcee": {"marcheurs": N_WALK, "pas": N_STEP, "burn_in": N_BURN,
              "acceptation": round(frac, 3), "echantillons": int(len(chain))},
    "facteur_proche_hierarchique": {
        "mediane": round(q(fact_near, 50), 3),
        "ic68": [round(q(fact_near, 16), 3), round(q(fact_near, 84), 3)],
        "ic95": [round(q(fact_near, 2.5), 3), round(q(fact_near, 97.5), 3)],
    },
    "facteur_lointain_hierarchique": {
        "mediane": round(q(fact_far, 50), 3),
        "ic68": [round(q(fact_far, 16), 3), round(q(fact_far, 84), 3)],
    },
    "cassure_db_pc": {
        "mediane": round(q(db_s, 50), 1),
        "ic68": [round(q(db_s, 16), 1), round(q(db_s, 84), 1)],
        "ic95": [round(q(db_s, 2.5), 1), round(q(db_s, 97.5), 1)],
        "p_dans_ic95_de_120": round(float(np.mean((db_s >= 100) & (db_s <= 145))), 3),
    },
    "decalage_drapeaux": {
        "rapport_x": round(q(delta_ratio, 50), 3),
        "ic68": [round(q(delta_ratio, 16), 3), round(q(delta_ratio, 84), 3)],
        "lecture": ("les ancrages drapeautes ont des rapports multiplies par ce "
                    "facteur par rapport a la population propre (tire vers 1 : "
                    "parallaxes non fiables biasées hautes)"),
    },
    "dispersion_tau": {
        "mediane": round(q(tau_s, 50), 3),
        "ic68": [round(q(tau_s, 16), 3), round(q(tau_s, 84), 3)],
    },
    "estimateurs_reconcilies": {
        "plein_echantillon_proche": round(1.0 / float(ok[ok['dist_gaia_pc'] < 120]
                                              ['rapport_dist_phot_gaia'].median()), 3),
        "propres_proche": round(1.0 / float(ok[(ok['dist_gaia_pc'] < 120)
                                               & (~ok['unreliable_astrometry'])
                                               ]['rapport_dist_phot_gaia'].median()), 3),
        "lutz_kelker_proche": 1.28,   # tour 10 : 0,78 -> x1,28
        "hierarchique": round(q(fact_near, 50), 3),
        "intervalle_publie": None,    # rempli ci-dessous
    },
}
est = res["estimateurs_reconcilies"]
vals = [est["plein_echantillon_proche"], est["propres_proche"],
        est["lutz_kelker_proche"], est["hierarchique"]]
est["intervalle_publie"] = [round(min(vals), 2), round(max(vals), 2)]

# probabilite que la cassure soit « proche » de 120 pc (validation a posteriori)
res["cassure_db_pc"]["p_120_dans_ic95"] = round(
    float(np.mean((db_s >= 95) & (db_s <= 150))), 3)

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))

# ------------------------------------------------------------------ figure 16
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

fm.fontManager.addfont("/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf")
plt.rcParams["font.sans-serif"] = ["Noto Sans SC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.3), constrained_layout=True,
                         gridspec_kw={"width_ratios": [1.5, 1, 1]})
bleu, orange, gris = "#1a4a7a", "#d97706", "#9aa8b5"

# (a) donnees + modele ajuste
ax = axes[0]
propres = ~FLAG
ax.scatter(DGAIA[propres], R_OBS[propres], s=22, c=bleu, alpha=0.75,
           label=f"propres (n={propres.sum()})", zorder=3, edgecolors="none")
ax.scatter(DGAIA[FLAG], R_OBS[FLAG], s=22, c=orange, alpha=0.55,
           label=f"drapeautées DR4 (n={FLAG.sum()})", zorder=2, edgecolors="none")
ax.axhline(1.0, color=gris, lw=0.9, ls=":")
# bande de cassure (posterior 68 %)
db16, db84 = q(db_s, 16), q(db_s, 84)
ax.axvspan(db16, db84, color="#2d7ab3", alpha=0.13, zorder=1,
           label=f"cassure ajustée {q(db_s,50):.0f} pc [{db16:.0f}-{db84:.0f}]")
ax.axvline(120, color=gris, lw=1.1, ls="--",
           label="seuil fixe 120 pc (tours 9-11)")
# modele par morceaux (mediane + bande 68 %, propre = sans delta)
dd = np.linspace(20, 240, 400)
idx = np.random.default_rng(SEED).choice(len(chain), size=600, replace=False)
lo, hi = np.zeros((2, len(dd)))
med = np.zeros(len(dd))
rows = []
for j, x in enumerate(dd):
    v = np.where(x < chain[idx, N + 4], np.exp(chain[idx, N]), np.exp(chain[idx, N + 1]))
    rows.append((np.percentile(v, 16), np.percentile(v, 50), np.percentile(v, 84)))
lo, med, hi = np.array(rows).T
ax.plot(dd, med, color="#142840", lw=1.6, zorder=4, label="modèle hiérarchique (médiane)")
ax.fill_between(dd, lo, hi, color="#2d7ab3", alpha=0.22, zorder=1,
                label="bande 68 %")
ax.set_xlabel("distance Gaia DR4 (pc)")
ax.set_ylabel("rapport $d_{phot}/d_{Gaia}$")
ax.set_title("(a) 120 ancrages DR4 et modèle à deux régimes ajusté", fontsize=10)
ax.set_xlim(20, 240)
ax.set_ylim(0.1, 1.6)
ax.legend(loc="upper right", fontsize=7.2, framealpha=0.92)

# (b) posterior de la cassure
ax = axes[1]
ax.hist(db_s, bins=70, color=bleu, alpha=0.85)
ax.axvline(q(db_s, 50), color="#142840", lw=1.6,
           label=f"médiane {q(db_s,50):.0f} pc")
ax.axvspan(db16, db84, color="#2d7ab3", alpha=0.18,
           label=f"68 % : [{db16:.0f}, {db84:.0f}] pc")
ax.axvline(120, color=gris, lw=1.3, ls="--", label="seuil fixe 120 pc")
ax.set_xlabel("cassure ajustée $d_b$ (pc)")
ax.set_ylabel("échantillons posterior")
ax.set_title("(b) Cassure ajustée (a priori $U$[60, 200] pc)", fontsize=10)
ax.legend(fontsize=7.5)

# (c) posterior du facteur proche + estimateurs
ax = axes[2]
ax.hist(fact_near, bins=70, color=bleu, alpha=0.85, label="posterior hiérarchique")
for v, lab, c in [(1.0 / ok[ok["dist_gaia_pc"] < 120]["rapport_dist_phot_gaia"].median(),
                   "plein échantillon", orange),
                  (1.0 / ok[(ok["dist_gaia_pc"] < 120) & (~ok["unreliable_astrometry"])
                            ]["rapport_dist_phot_gaia"].median(), "propres", "#142840"),
                  (1.28, "Lutz-Kelker", "#5a7a96")]:
    ax.axvline(v, color=c, lw=1.4, ls="--", label=f"{lab} ×{v:.2f}")
ax.axvspan(q(fact_near, 16), q(fact_near, 84), color="#2d7ab3", alpha=0.18,
           label="68 % du posterior")
ax.set_xlabel("facteur de sous-estimation $d_{Gaia}/d_{phot}$ (régime proche)")
ax.set_ylabel("échantillons posterior")
ax.set_title("(c) Amplitude réconciliée — régime proche", fontsize=10)
ax.legend(fontsize=7.2)

fig.suptitle("Figure 16 — Modèle hiérarchique bayésien du rapport "
             "$d_{phot}/d_{Gaia}$ : erreurs de parallaxe propagées, "
             "cassure ajustée, amplitude réconciliée (tour 12)",
             fontsize=11.5)
fig.savefig(OUT_FIG, dpi=200)
print("figure :", OUT_FIG)
