#!/usr/bin/env python3
"""Refigure 12 depuis le CSV local (l'archive Gaia repond en 503 aujourd'hui).

Lit download/donnees/byw_gaia_dr3_parallaxes.csv (24 lignes, drapeaux 3 sigma)
et regenere download/graphiques/12_gaia_parallaxes.png avec la geometrie
adaptee a l'impression A4 (9,9 x 4,7 in).
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUTCSV = "/home/z/my-project/download/donnees/byw_gaia_dr3_parallaxes.csv"
OUTPNG = "/home/z/my-project/download/graphiques/12_gaia_parallaxes.png"

C_BLUE, C_ORANGE = "#0077BB", "#EE7733"
G700, G500, G400, G300 = "#374151", "#6B7280", "#9CA3AF", "#D1D5DB"

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans"], "axes.unicode_minus": False,
    "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": G300, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "xtick.major.size": 0, "ytick.major.size": 0,
    "xtick.labelsize": 9.5, "ytick.labelsize": 9.5,
    "axes.labelsize": 10.5, "axes.titlesize": 12.5,
    "axes.titleweight": "bold", "axes.titlepad": 10,
    "legend.frameon": False, "legend.fontsize": 9.5,
    "figure.dpi": 200, "savefig.dpi": 200,
    "savefig.facecolor": "#FFFFFF", "savefig.pad_inches": 0.3,
})

g_pos = pd.read_csv(OUTCSV, encoding="utf-8-sig")
ok = g_pos[g_pos["parallax_3sigma"] == True].copy()      # noqa: E712
faible = g_pos[g_pos["parallax_3sigma"] != True].copy()  # noqa: E712
proche = ok[ok["dist_gaia_pc"] <= 120]
assert len(ok) == 22 and len(faible) == 2, "CSV inattendu"

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.9, 4.7), constrained_layout=True)
lim = max(120, ok["dist_gaia_pc"].max() * 1.08)
ax1.scatter(ok["dist_gaia_pc"], ok["dist_est_pc"], s=26, alpha=0.8,
            color=C_BLUE, edgecolor="white", linewidth=0.3, zorder=3)
if len(faible):
    ax1.scatter(faible["dist_gaia_pc"], faible["dist_est_pc"], s=26,
                facecolor="none", edgecolor=G400, linewidth=1.0, zorder=3)
xx = np.linspace(0, lim, 50)
ax1.plot(xx, xx, color=G700, lw=1.1, label="identité", zorder=2)
ax1.plot(xx, 1.3 * xx, color=C_ORANGE, lw=0.9, ls="--",
         label="±30 % (incertitude photométrique typique)", zorder=2)
ax1.plot(xx, 0.7 * xx, color=C_ORANGE, lw=0.9, ls="--", zorder=2)
ax1.set_xlim(0, lim); ax1.set_ylim(0, lim)
ax1.set_xlabel("Distance parallactique Gaia DR3 (pc)")
ax1.set_ylabel("Distance photométrique du catalogue (pc)")
ax1.set_title(f"{len(ok)} parallaxes ≥ 3σ recoupées", loc="left")
ax1.legend(loc="upper left", fontsize=9.5)
ax1.grid(True, alpha=0.10, color=G400); ax1.set_axisbelow(True)

ax2.scatter(ok["dist_gaia_pc"], ok["rapport_dist_phot_gaia"], s=26, alpha=0.8,
            color=C_BLUE, edgecolor="white", linewidth=0.3, zorder=3)
ax2.axhline(1.0, color=G700, lw=1.1)
ax2.axhspan(0.7, 1.3, color=C_ORANGE, alpha=0.12)
ax2.axvline(120, color=G500, lw=0.8, ls=":")
ax2.annotate("d > 120 pc : sous-estimation\nsystématique (types L précoces)",
             xy=(130, 0.42), fontsize=9.5, color=G700)
ax2.set_xlim(0, lim)
ax2.set_xlabel("Distance parallactique Gaia DR3 (pc)")
ax2.set_ylabel("Rapport d phot. / d Gaia")
ax2.set_title(f"Médiane = {ok['rapport_dist_phot_gaia'].median():.2f} "
              f"(≤ 120 pc : {proche['rapport_dist_phot_gaia'].median():.2f})",
              loc="left")
ax2.grid(True, alpha=0.10, color=G400); ax2.set_axisbelow(True)

fig.suptitle("Gaia DR3 contre distances photométriques — candidates Gaia-détectées",
             fontsize=13.5, fontweight="bold", x=0.02, ha="left")
fig.savefig(OUTPNG, dpi=200, facecolor="white")
plt.close(fig)
print(f"Figure : {OUTPNG} ({np.nan} Ko)" if False else
      f"Figure regeneree depuis CSV : {OUTPNG}")
