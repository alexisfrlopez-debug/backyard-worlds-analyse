#!/usr/bin/env python3
"""Suivi 11 — Monte-Carlo : robustesse des vitesses tangentielles et du
classement spectroscopique (tour 6, réponse à l'évaluation externe).

Objectifs :
  1. v_tan p16/p50/p84 et P(v_tan > 200 km/s) par objet — les distances
     photométriques du catalogue ont une incertitude typique de ± 30 %
     (Kirkpatrick et al. 2021, cf. § 9 du rapport) et les mouvements propres
     portent leurs erreurs par composante. On propage les deux par tirage
     aléatoire (N = 10 000 par objet) :
       - distance : log-normale centrée sur dist_est_pc, sigma_ln = ln(1,30)
         (± 30 % à 1 sigma) ;
       - mouvement propre : (µ_alpha, µ_delta) tirés dans des gaussiennes
         indépendantes (e_pm_ra, e_pm_dec), norme recalculée à chaque tirage.
  2. Robustesse des 18 candidates sous-naines (v_tan nominal > 200 km/s) :
     combien restent au-dessus du seuil à 90 %, à 50 % ?
  3. Stabilité du classement spectroscopique (suivi 1) : le score
     (1 - rang dist + rang PM + 1 - rang W2)/3 est recalculé sur 2 000
     rééchantillonnages distance + PM des 3 006 candidates ; corrélation de
     Spearman entre classement nominal et classement de chaque tirage,
     recouvrement du top 50 par les scores MC médians.

Sorties :
  download/donnees/byw_vtan_montecarlo.csv   (3 006 lignes)
  download/graphiques/14_montecarlo_vtan_scores.png
  data/mc_summary.json                        (chiffres clés pour le rapport)

Graine fixée (20261214) pour reproductibilité.
"""
import json
import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import rankdata

ROOT = "/home/z/my-project"
CSV = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
SN = f"{ROOT}/download/donnees/byw_sous_naines_candidates.csv"
OUTCSV = f"{ROOT}/download/donnees/byw_vtan_montecarlo.csv"
OUTPNG = f"{ROOT}/download/graphiques/14_montecarlo_vtan_scores.png"
OUTJSON = f"{ROOT}/data/mc_summary.json"

C_BLUE, C_ORANGE = "#0077BB", "#EE7733"
G900, G700, G500, G400, G300, G200 = ("#111827", "#374151", "#6B7280",
                                      "#9CA3AF", "#D1D5DB", "#E5E7EB")

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": G300, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "xtick.major.size": 0, "ytick.major.size": 0,
    "xtick.labelsize": 10, "ytick.labelsize": 10,
    "axes.labelsize": 11, "axes.titlesize": 14,
    "axes.titleweight": "bold", "axes.titlepad": 12,
    "legend.frameon": False, "legend.fontsize": 10,
    "figure.dpi": 200, "savefig.dpi": 200,
    "savefig.facecolor": "#FFFFFF", "savefig.pad_inches": 0.3,
})

RNG = np.random.default_rng(20261214)
N_MC_VTAN = 10_000      # tirages par objet pour v_tan
N_MC_SCORE = 2_000      # rééchantillonnages pour le classement
SIGMA_LN_D = np.log(1.30)   # ± 30 % à 1 sigma sur la distance photométrique
V_HALO = 200.0          # seuil cinématique sous-naine (km/s), cf. suivi 2

# ── 1. Tirages v_tan par objet (par blocs pour la mémoire) ───────────────────
df = pd.read_csv(CSV, encoding="utf-8-sig")
conf = df[df["mouvement_confirme"]].dropna(
    subset=["dist_est_pc", "pm_total_mas_an", "W2"]).reset_index(drop=True)
assert len(conf) == 3006, len(conf)

n = len(conf)
p16 = np.empty(n); p50 = np.empty(n); p84 = np.empty(n)
p_sup200 = np.empty(n)
chunk = 250
for s in range(0, n, chunk):
    e = min(s + chunk, n)
    m = e - s
    d0 = conf["dist_est_pc"].values[s:e]
    mu_a = conf["pm_ra_mas_an"].values[s:e]
    mu_d = conf["pm_dec_mas_an"].values[s:e]
    sa = conf["e_pm_ra"].values[s:e]
    sd = conf["e_pm_dec"].values[s:e]
    # tirages : (m, N_MC_VTAN)
    d = d0[:, None] * np.exp(RNG.normal(0.0, SIGMA_LN_D, (m, N_MC_VTAN)))
    pm = np.hypot(mu_a[:, None] + RNG.normal(0.0, sa[:, None], (m, N_MC_VTAN)),
                  mu_d[:, None] + RNG.normal(0.0, sd[:, None], (m, N_MC_VTAN)))
    vt = 4.74 * pm * d / 1000.0
    q = np.percentile(vt, [16, 50, 84], axis=1)
    p16[s:e], p50[s:e], p84[s:e] = q
    p_sup200[s:e] = (vt > V_HALO).mean(axis=1)

out = conf[["nom", "type_spectral", "classe", "dist_est_pc", "pm_total_mas_an",
            "pm_signif_sigma", "W2", "v_tan_km_s"]].copy()
out["v_tan_nominal"] = out.pop("v_tan_km_s")
out["v_tan_p16"] = p16
out["v_tan_p50_mc"] = p50
out["v_tan_p84"] = p84
out["P_vtan_sup_200"] = p_sup200.round(4)
out.to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"CSV : {OUTCSV} ({len(out)} lignes)")

# ── 2. Robustesse des 18 sous-naines + candidates limites ────────────────────
sn = pd.read_csv(SN, encoding="utf-8-sig")
mc_sn = out.set_index("nom").loc[sn["nom"]]
rob_90 = int((mc_sn["P_vtan_sup_200"] >= 0.90).sum())
rob_50 = int((mc_sn["P_vtan_sup_200"] >= 0.50).sum())
near = out[(out["v_tan_nominal"] > 150) & (out["v_tan_nominal"] <= V_HALO)]
near_pass = near[near["P_vtan_sup_200"] >= 0.50]
print(f"Sous-naines : {len(mc_sn)} ; P(>200) >= 0,90 : {rob_90} ; >= 0,50 : {rob_50}")
print(f"Zone 150-200 km/s nominale : {len(near)} objets, dont "
      f"{len(near_pass)} avec P(>200) >= 0,50")
rec_sn = mc_sn.sort_values("v_tan_nominal", ascending=False)
print(rec_sn[["v_tan_nominal", "v_tan_p16", "v_tan_p84",
              "P_vtan_sup_200"]].head(6).round(1).to_string())

# ── 3. Stabilité du classement (score suivi 1) ────────────────────────────────
w2r = rankdata(conf["W2"].values) / n          # constant d'un tirage à l'autre
dist0 = conf["dist_est_pc"].values
pm0 = conf["pm_total_mas_an"].values
score_nom = ((1 - rankdata(dist0) / n) + rankdata(pm0) / n + (1 - w2r)) / 3.0
rank_nom = rankdata(-score_nom).astype(int)    # 1 = meilleur

rho = np.empty(N_MC_SCORE)
scores_all = np.empty((n, N_MC_SCORE))
r_nom = rankdata(score_nom)
z_nom = (r_nom - r_nom.mean()) / r_nom.std()
mu_a = conf["pm_ra_mas_an"].values
mu_d = conf["pm_dec_mas_an"].values
sa = conf["e_pm_ra"].values
sd = conf["e_pm_dec"].values
for s in range(N_MC_SCORE):
    d = dist0 * np.exp(RNG.normal(0.0, SIGMA_LN_D, n))
    pm = np.hypot(mu_a + RNG.normal(0.0, sa, n), mu_d + RNG.normal(0.0, sd, n))
    sc = ((1 - rankdata(d) / n) + rankdata(pm) / n + (1 - w2r)) / 3.0
    scores_all[:, s] = sc
    r_mc = rankdata(sc)
    z_mc = (r_mc - r_mc.mean()) / r_mc.std()
    rho[s] = float((z_nom * z_mc).mean())   # Spearman exact par tirage

score_mc_med = np.median(scores_all, axis=1)
rank_mc = rankdata(-score_mc_med).astype(int)
top50_nom = set(np.flatnonzero(rank_nom <= 50))
top50_mc = set(np.flatnonzero(rank_mc <= 50))
stab_top50 = len(top50_nom & top50_mc)
drank = np.abs(rank_mc - rank_nom)
print(f"\nClassement : Spearman médian {np.median(rho):.4f} "
      f"[p5 {np.percentile(rho, 5):.4f} ; p95 {np.percentile(rho, 95):.4f}]")
print(f"Top 50 conservé (scores MC médians) : {stab_top50}/50")
print(f"|Δrang| médian (3 006 candidates) : {np.median(drank):.1f} ; "
      f"p95 : {np.percentile(drank, 95):.0f}")

summary = {
    "n_objets": int(n),
    "n_tirages_vtan": N_MC_VTAN,
    "n_tirages_score": N_MC_SCORE,
    "sigma_ln_distance": float(SIGMA_LN_D),
    "sous_naines": {
        "n": int(len(mc_sn)),
        "P_sup200_ge_090": rob_90,
        "P_sup200_ge_050": rob_50,
        "P_sup200_min": float(mc_sn["P_vtan_sup_200"].min()),
        "detail": mc_sn[["v_tan_nominal", "v_tan_p16", "v_tan_p50_mc",
                         "v_tan_p84", "P_vtan_sup_200"]].round(3).to_dict("index"),
    },
    "zone_150_200": {
        "n": int(len(near)),
        "P_sup200_ge_050": int(len(near_pass)),
    },
    "classement": {
        "spearman_median": float(np.median(rho)),
        "spearman_p5": float(np.percentile(rho, 5)),
        "spearman_p95": float(np.percentile(rho, 95)),
        "top50_conserve": int(stab_top50),
        "drang_median": float(np.median(drank)),
        "drang_p95": float(np.percentile(drank, 95)),
    },
}
with open(OUTJSON, "w", encoding="utf-8") as fh:
    json.dump(summary, fh, indent=2, ensure_ascii=False)
print(f"JSON : {OUTJSON}")

# ── 4. Figure 14 ─────────────────────────────────────────────────────────────
fig, (ax1, ax2, ax3) = plt.subplots(
    1, 3, figsize=(11.6, 4.6), constrained_layout=True,
    gridspec_kw={"width_ratios": [1, 1.05, 1]})

ax1.hist(rho, bins=40, color=C_BLUE, edgecolor="white", linewidth=0.4)
ax1.axvline(np.median(rho), color=G700, ls="--", lw=1)
ax1.set_xlabel("Corrélation de Spearman\n(classement nominal vs tirage MC)")
ax1.set_ylabel("Nombre de tirages")
ax1.set_title("Stabilité du classement", loc="left")
ax1.text(np.median(rho), ax1.get_ylim()[1] * 0.92,
         f"médiane = {np.median(rho):.3f}", ha="center", fontsize=10, color=G700)

is_top50 = rank_nom <= 50
ax2.scatter(rank_nom[~is_top50], rank_mc[~is_top50], s=4, color=G300,
            alpha=0.35, linewidths=0)
ax2.scatter(rank_nom[is_top50], rank_mc[is_top50], s=18, color=C_ORANGE,
            edgecolor=G900, linewidths=0.4, zorder=4,
            label=f"Top 50 nominal ({stab_top50}/50 conservés)")
lims = [0.5, 3200]
ax2.plot(lims, lims, color=G400, lw=0.8, ls="--", zorder=1)
ax2.set_xscale("log"); ax2.set_yscale("log")
ax2.set_xlim(*lims); ax2.set_ylim(*lims)
ax2.set_xlabel("Rang nominal")
ax2.set_ylabel("Rang médian Monte-Carlo")
ax2.set_title("Rangs avant / après tirages", loc="left")
ax2.legend(loc="upper left", fontsize=9)

vnom = mc_sn["v_tan_nominal"].values
pv = mc_sn["P_vtan_sup_200"].values
sc = ax3.scatter(vnom, pv, s=42, c=mc_sn["v_tan_p16"].values,
                 cmap="viridis_r", edgecolor=G900, linewidths=0.5, zorder=4)
ax3.axhline(0.9, color=G700, ls="--", lw=1)
ax3.axhline(0.5, color=G400, ls=":", lw=1)
ax3.text(880, 0.925, "P = 0,90", fontsize=9, color=G700, ha="right")
ax3.text(880, 0.53, "P = 0,50", fontsize=9, color=G500, ha="right")
ax3.set_xlabel("v_tan nominale (km/s)")
ax3.set_ylabel("P(v_tan > 200 km/s)")
ax3.set_title("Robustesse des 18 sous-naines", loc="left")
cb = fig.colorbar(sc, ax=ax3, pad=0.02)
cb.set_label("v_tan p16 (km/s)", fontsize=9)
cb.ax.tick_params(labelsize=8)

fig.suptitle("Monte-Carlo — distances ± 30 % (log-normales), erreurs de "
             "mouvement propre propagées", x=0.02, ha="left",
             fontsize=14, fontweight="bold", color=G900)
fig.savefig(OUTPNG, dpi=200, facecolor="white")
plt.close(fig)
print(f"Figure : {OUTPNG} ({os.path.getsize(OUTPNG) / 1024:.0f} Ko)")
