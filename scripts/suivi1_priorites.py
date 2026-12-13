#!/usr/bin/env python3
"""Piste 1 (fiche §7.1) — Priorisation spectroscopique des candidates L/T.

Recoupe le catalogue BYW 2026 (3 086 objets) avec l'UltraCoolSheet v2.0
(Zenodo 15802304, 07/2025, 4 000+ naines ultra-froides spectroscopiquement
confirmées), puis construit une liste de priorités spectroscopiques fondée
sur trois critères transparents : proximité (distance estimée), vitesse
(mouvement propre total) et facilité d'observation (magnitude W2).
L'état Gaia (parallaxe disponible) est indiqué pour chaque cible.

Sorties :
  download/donnees/byw_priorites_spectroscopiques.csv  (3 006 lignes classées)
  download/graphiques/09_priorites_spectroscopiques.png
"""
import os
import re

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

ROOT = "/home/z/my-project"
CSV = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
YCSV = f"{ROOT}/download/donnees/byw_w2_only_candidates_Y_2026.csv"
UCS = f"{ROOT}/data/ucs/UltracoolSheet_-_Main.csv"
OUTCSV = f"{ROOT}/download/donnees/byw_priorites_spectroscopiques.csv"
OUTPNG = f"{ROOT}/download/graphiques/09_priorites_spectroscopiques.png"

C_BLUE, C_ORANGE = "#0077BB", "#EE7733"
G900, G700, G500, G400, G300, G200 = "#111827", "#374151", "#6B7280", "#9CA3AF", "#D1D5DB", "#E5E7EB"

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": G300, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "xtick.major.size": 0, "ytick.major.size": 0,
    "xtick.labelsize": 10, "ytick.labelsize": 10,
    "axes.labelsize": 11, "axes.titlesize": 15,
    "axes.titleweight": "bold", "axes.titlepad": 14,
    "legend.frameon": False, "legend.fontsize": 10,
    "figure.dpi": 200, "savefig.dpi": 200,
    "savefig.facecolor": "#FFFFFF", "savefig.pad_inches": 0.3,
})


def norm_name(s):
    """Réduit une désignation à sa partie « Jhhmmss±ddmmss » pour apparier."""
    s = str(s).strip().upper().replace("−", "-").replace("$-$", "-")
    s = re.sub(r"\s+", "", s)
    m = re.search(r"J(?=\d)", s)
    if m:
        s = s[m.start():]
    s = re.sub(r"(?<=[\d.])[A-Z]{1,2}$", "", s)  # suffixes de composante AB, A, B…
    return s


# ── 1. Recoupement UltraCoolSheet v2.0 ─────────────────────────────────────
ucs = pd.read_csv(UCS, usecols=["name"])
ucs_set = {norm_name(n) for n in ucs["name"] if re.search(r"J\d", str(n))}
print(f"UltraCoolSheet v2.0 : {len(ucs_set)} désignations exploitables")

df = pd.read_csv(CSV, encoding="utf-8-sig")
df["ucs_connu"] = df["nom"].map(lambda n: norm_name(n) in ucs_set)
print(f"Recoupement UCS — catalogue principal : {int(df['ucs_connu'].sum())} "
      f"objets déjà connus sur {len(df)}")

ydf = pd.read_csv(YCSV, encoding="utf-8-sig")
y_known = ydf["nom_catwise"].map(lambda n: norm_name(n) in ucs_set)
print(f"Recoupement UCS — 28 candidates Y (W2-only) : {int(y_known.sum())} déjà connues")

# ── 2. Score de priorité (moyenne de trois rangs centiles) ─────────────────
conf = df[df["mouvement_confirme"]].dropna(
    subset=["dist_est_pc", "pm_total_mas_an", "W2"]).copy()
conf["score"] = ((1 - conf["dist_est_pc"].rank(pct=True))
                 + conf["pm_total_mas_an"].rank(pct=True)
                 + (1 - conf["W2"].rank(pct=True))) / 3
conf = conf.sort_values("score", ascending=False).reset_index(drop=True)
conf.insert(0, "rang", np.arange(1, len(conf) + 1))

cols = ["rang", "nom", "type_spectral", "classe", "dist_est_pc", "pm_total_mas_an",
        "v_tan_km_s", "W2", "couleur_W1_W2", "couleur_J_W2", "G_gaia", "ucs_connu",
        "n_decouvreurs", "decouvreurs_noms", "score"]
conf[cols].to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"CSV priorités : {len(conf)} lignes -> {OUTCSV}")

print("Top 15 :")
for _, r in conf.head(15).iterrows():
    print(f"  #{int(r.rang):3d} {r.nom:<22} {r.type_spectral:<5} d={r.dist_est_pc:5.1f} pc"
          f"  mu={r.pm_total_mas_an:7.1f} mas/an  W2={r.W2:5.2f}"
          f"  Gaia={'oui' if pd.notna(r.G_gaia) else 'non'}"
          f"  UCS={'oui' if r.ucs_connu else 'non'}  score={r.score:.3f}")

top = conf.head(50)
print(f"Top 50 : {int(top['G_gaia'].notna().sum())} avec Gaia | "
      f"{int(top['ucs_connu'].sum())} déjà dans l'UCS | "
      f"{int((top['dist_est_pc'] <= 25).sum())} à <= 25 pc | "
      f"{int((top['dist_est_pc'] <= 40).sum())} à <= 40 pc")

# ── 3. Figure 09 ───────────────────────────────────────────────────────────
fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(13.5, 6.2), constrained_layout=True,
    gridspec_kw={"width_ratios": [1.5, 1]})

ax1.scatter(conf["dist_est_pc"], conf["pm_total_mas_an"], s=7, color=G300,
            alpha=0.45, linewidths=0, zorder=2,
            label=f"Candidates ({len(conf):,})".replace(",", " "))
ax1.scatter(top["dist_est_pc"], top["pm_total_mas_an"], s=32, color=C_ORANGE,
            edgecolor=G900, linewidths=0.5, zorder=4, label="Top 50 priorités")
ax1.set_xscale("log")
ax1.set_yscale("log")
ax1.set_xlabel("Distance estimée (pc)")
ax1.set_ylabel("Mouvement propre total (mas/an)")
ax1.set_title("Espace distance × vitesse", loc="left")
ax1.legend(loc="upper right")

close = conf.loc[conf["dist_est_pc"].idxmin()]
fast = conf.loc[conf["pm_total_mas_an"].idxmax()]
print(f"Plus proche : {close['nom']} d_est={close['dist_est_pc']} pc ; "
      f"plus rapide : {fast['nom']} mu={fast['pm_total_mas_an']} mas/an")
ax1.annotate(f"{close['nom']}\n{close['dist_est_pc']:.0f} pc ({close['type_spectral']})",
             xy=(close["dist_est_pc"], close["pm_total_mas_an"]),
             xytext=(17, 900), fontsize=8.5, color=G700,
             arrowprops=dict(arrowstyle="-", color=G500, lw=0.7))
ax1.annotate(f"{fast['nom']}\n{fast['pm_total_mas_an']:.0f} mas/an ({fast['type_spectral']})",
             xy=(fast["dist_est_pc"], fast["pm_total_mas_an"]),
             xytext=(16, 1500), fontsize=8.5, color=G700,
             arrowprops=dict(arrowstyle="-", color=G500, lw=0.7))

t15 = conf.head(15)
labels = [f"{r.nom} ({r.type_spectral})" for r in t15.itertuples()]
colors = [C_BLUE if pd.notna(g) else G300 for g in t15["G_gaia"]]
ax2.barh(range(15), t15["score"], color=colors, edgecolor="white", linewidth=0.4)
ax2.set_yticks(range(15))
ax2.set_yticklabels(labels, fontsize=8)
ax2.invert_yaxis()
ax2.set_xlim(t15["score"].min() * 0.93, 1.012)
ax2.xaxis.grid(True, alpha=0.12, color=G400)
ax2.set_axisbelow(True)
ax2.set_xlabel("Score de priorité\n(moyenne des rangs centiles : proximité, vitesse, W2)")
ax2.set_title("Top 15 des cibles", loc="left")
ax2.legend(handles=[Patch(color=C_BLUE, label="Parallaxe Gaia"),
                    Patch(color=G300, label="Sans Gaia")],
           loc="lower right", bbox_to_anchor=(1, 1.02), ncol=2, fontsize=8.5)

fig.suptitle("Priorisation spectroscopique — candidates BYW 2026", x=0.02,
             ha="left", fontsize=16, fontweight="bold", color=G900)
fig.savefig(OUTPNG, dpi=200, facecolor="white")
plt.close(fig)
print(f"Figure : {OUTPNG} ({os.path.getsize(OUTPNG) / 1024:.0f} Ko)")
