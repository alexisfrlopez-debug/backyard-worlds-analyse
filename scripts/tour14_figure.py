#!/usr/bin/env python3
"""Tour 14 — Figure 18 : résumé des trois empilements « science gratuite ».

Trois panneaux, style du rapport (make_charts.py) :
  A. SPHEREx DR1 — écarts type SPHEREx − phototype du projet (n=123),
     bandes ±1 et ±2 sous-types, candidates typées Y0/Y1 signalées ;
  B. Euclid Q1 — photométrie de la contrepartie de J181011 contre les
     gabarits moyens SPHEREx T9 et Y0-Y1 mis à l'échelle du W2 CatWISE ;
  C. NEOWISE — distribution des ΔW2 AllWISE (2010,66) − CatWISE (2015,40)
     pour les 129 matches fiables, avec les 2 cas à vérifier.

Sortie : download/graphiques/18_empilements_science_gratuite.png
"""
import json

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/download/graphiques/18_empilements_science_gratuite.png"

C_BLUE, C_ORANGE, C_GREEN, C_RED = "#0077BB", "#EE7733", "#009988", "#CC3311"
G700, G500, G400 = "#374151", "#6B7280", "#9CA3AF"

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans"], "axes.unicode_minus": False,
    "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": "#D1D5DB", "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "axes.labelsize": 9.5,
    "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlepad": 8,
    "legend.frameon": False, "legend.fontsize": 8,
    "figure.dpi": 200, "savefig.dpi": 200, "savefig.facecolor": "#FFFFFF",
})

# ----------------------------------------------------------------- données A
df = pd.read_csv(f"{ROOT}/download/donnees/byw_spherex_dr1_empilement.csv",
                 encoding="utf-8-sig")
ce = df[(df.recoupee == "oui") & (df.source.str.contains("Cepeda-Arroita"))].copy()
import re
def spt_num(x):
    x = str(x).upper().split(" (")[0]
    m = re.match(r"^([TL])(\d)(?:\.(\d))?", x)
    if m:
        return {"L": 0, "T": 10}[m.group(1)] + int(m.group(2)) + (int(m.group(3)) / 10 if m.group(3) else 0)
    m = re.match(r"^Y(\d)(?:\.(\d))?", x)
    if m:
        return 20 + int(m.group(1)) + (int(m.group(2)) / 10 if m.group(2) else 0)
    return np.nan
ce["ecart"] = ce.apply(lambda r: spt_num(r.type_spherex) - spt_num(r.type_projet), axis=1)
ec = ce["ecart"].dropna()
ec_y = ce[(ce["ecart"].notna()) & (ce.type_spherex.str.match(r"^Y"))]["ecart"]

# ----------------------------------------------------------------- données B
sed = json.load(open(f"{ROOT}/data/tour14_empilement_euclid.json"))["j181011_test_sed"]
bandes = ["Y", "J", "H"]
obs = [sed["euclid_observe"][b] for b in bandes]
pred_y = [sed["gabarit_Y0-Y1"]["magnitudes_AB_predit"][b] for b in bandes]
pred_t = [sed["gabarit_T9"]["magnitudes_AB_predit"][b] for b in bandes]

# ----------------------------------------------------------------- données C
ne = pd.read_csv(f"{ROOT}/download/donnees/byw_allwise_empilement.csv", encoding="utf-8-sig")
dw2 = pd.to_numeric(ne[ne.statut_match.str.startswith("détectée")]
                    .delta_w2_allwise_moins_catwise, errors="coerce").dropna()

# ------------------------------------------------------------------- figure
fig, (axA, axB, axC) = plt.subplots(1, 3, figsize=(12.4, 4.1),
                                     constrained_layout=True)

# A — écarts SPHEREx-phototype
bins = np.arange(-4.75, 5.76, 0.5)
axA.hist(ec, bins=bins, color=C_BLUE, edgecolor="white", zorder=3)
axA.hist(ec_y, bins=bins, color=C_ORANGE, edgecolor="white", zorder=4,
         label="typées Y0/Y1 par SPHEREx (12)")
for lim, col, lab in [(1, G400, "±1 sous-type"), (2, G500, "±2 sous-types")]:
    axA.axvspan(-lim, lim, color=col, alpha=0.13, zorder=1,
                label=f"{lab} : {int((abs(ec) <= lim).sum())}/{len(ec)}")
axA.axvline(0, color=G700, lw=1)
axA.axvline(float(np.median(ec)), color=C_RED, lw=1.2, ls="--",
            label=f"médiane +{np.median(ec):.1f}")
axA.set_xlabel("type SPHEREx − phototype du projet (sous-types)")
axA.set_ylabel("candidates")
axA.set_title("A. SPHEREx DR1 — 123 types gratuits (recoupement Cepeda-Arroita & Rebolo 2026)")
axA.legend(loc="upper left")
axA.text(0.985, 0.03, "validation du phototypage W2\n(l'anecdote Honaker, n = 1 → n = 123)",
         transform=axA.transAxes, ha="right", va="bottom", fontsize=7.5, color=G500)

# B — SED J181011
x = np.arange(3)
w = 0.34
axB.bar(x - w/2, obs, w, color=C_ORANGE, label="contrepartie Euclid Q1 (observée)", zorder=3)
axB.bar(x + w/2, pred_y, w, color=C_BLUE, label="gabarit Y0-Y1 (échelle W2 CatWISE)", zorder=3)
for xi, pv, tv in zip(x, pred_y, pred_t):
    axB.plot([xi - 0.42, xi + 0.42], [tv, tv], color=C_GREEN, lw=1.6, ls="--", zorder=4)
axB.plot([], [], color=C_GREEN, lw=1.6, ls="--", label="gabarit T9 (échelle W2 CatWISE)")
axB.axhline(27.0, color=G500, lw=1, ls=":")
axB.text(2.42, 27.0, "VIS > ~27 AB (non détectée)", fontsize=7.5, color=G500,
         va="bottom", ha="right")
axB.set_xticks(x, bandes)
axB.set_ylabel("magnitude AB")
axB.set_ylim(27.6, 21.5)
axB.set_title("B. Euclid Q1 — J181011 (EDF-N) : contrepartie à 0,76\", ponctuelle")
axB.legend(loc="lower left")
axB.text(0.985, 0.965,
         "Y conforme au gabarit Y0-Y1 (+0,08 mag)\nJ/H en excès 0,7-0,9 ; fortuit ~7 %\n"
         "résidu trajectoire 0,73\" (≈ 1,8σ) — piste, pas une preuve",
         transform=axB.transAxes, ha="right", va="top", fontsize=7.5, color=G700)

# C — ΔW2 NEOWISE
bins = np.arange(-1.25, 1.76, 0.1)
axC.hist(dw2, bins=bins, color=C_BLUE, edgecolor="white", zorder=3)
axC.axvline(0, color=G700, lw=1)
axC.axvline(float(dw2.median()), color=C_RED, lw=1.2, ls="--",
            label=f"médiane {dw2.median():+.2f} mag")
axC.axvspan(-0.1, 0.1, color=G400, alpha=0.13,
            label=f"|ΔW2| ≤ 0,1 : {int((abs(dw2) <= 0.1).sum())}/{len(dw2)}")
axC.annotate("J004151 (−0,65)", xy=(-0.65, 1), xytext=(-0.62, 14),
             fontsize=7.5, color=G700,
             arrowprops=dict(arrowstyle="-", color=G500, lw=0.8))
axC.annotate("J162600 (+1,16)", xy=(1.16, 1), xytext=(0.35, 14),
             fontsize=7.5, color=G700,
             arrowprops=dict(arrowstyle="-", color=G500, lw=0.8))
axC.set_xlabel("ΔW2 = AllWISE (2010,66) − CatWISE (2015,40), Véga")
axC.set_ylabel("candidates")
axC.set_title("C. NEOWISE — deux époques WISE, 129 matches fiables (163 cibles prioritaires)")
axC.legend(loc="upper left")
axC.text(0.985, 0.03, "stabilité inter-époques des flux :\nles budgets ETC/DDT reposent sur des sources calmes",
         transform=axC.transAxes, ha="right", va="bottom", fontsize=7.5, color=G500)

fig.savefig(OUT)
print("OK ->", OUT)
