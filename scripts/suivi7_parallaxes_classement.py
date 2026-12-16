#!/usr/bin/env python3
"""Suivi 7 — Croiser les parallaxes Gaia DR4 (>= 3 sigma) avec le classement
spectroscopique du suivi 1 (score composite proximite / mouvement propre /
brillance W2) et avec la classification spectrale.

Deux croisements :
  1. Rang du classement avant / apres substitution de la distance photometrique
     par la distance parallactique Gaia (les rangs centiles des 3 006
     candidates sont recalcules sur la colonne de distance modifiee).
  2. Quantites derivees par type spectral : magnitude absolue G (Gaia) et W2,
     vitesse tangentielle astrometrique, rapport d_phot/d_Gaia.

Sorties :
  download/donnees/byw_parallaxes_classement_spt.csv
  download/graphiques/13_parallaxes_classement.png
"""
import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "/home/z/my-project"
CSV_MAIN = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
CSV_PRIO = f"{ROOT}/download/donnees/byw_priorites_spectroscopiques.csv"
CSV_PLX = f"{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv"  # tour 9 : DR4
OUTCSV = f"{ROOT}/download/donnees/byw_parallaxes_classement_spt.csv"
OUTPNG = f"{ROOT}/download/graphiques/13_parallaxes_classement.png"

C_BLUE, C_ORANGE = "#0077BB", "#EE7733"
G900, G700, G500, G400, G300 = "#111827", "#374151", "#6B7280", "#9CA3AF", "#D1D5DB"

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans"], "axes.unicode_minus": False,
    "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": G300, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "xtick.major.size": 0, "ytick.major.size": 0,
    "xtick.labelsize": 10.5, "ytick.labelsize": 10.5,
    "axes.labelsize": 11.5, "axes.titlesize": 13,
    "axes.titleweight": "bold", "axes.titlepad": 10,
    "legend.frameon": False, "legend.fontsize": 9.5,
    "figure.dpi": 200, "savefig.dpi": 200,
    "savefig.facecolor": "#FFFFFF", "savefig.pad_inches": 0.3,
})


def score_depuis(dists, pm, w2):
    """Score composite du suivi 1 : moyenne de trois rangs centiles."""
    return ((1 - dists.rank(pct=True)) + pm.rank(pct=True)
            + (1 - w2.rank(pct=True))) / 3.0


# ── Donnees ─────────────────────────────────────────────────────────────────
prio = pd.read_csv(CSV_PRIO, encoding="utf-8-sig")
plx = pd.read_csv(CSV_PLX, encoding="utf-8-sig")
main = pd.read_csv(CSV_MAIN, encoding="utf-8-sig", usecols=["nom", "spt_num", "J"])
print(f"Classement spectroscopique : {len(prio)} candidates classees ; "
      f"table parallaxes : {len(plx)} lignes")

# validation : le score publie doit etre reproductible
s_re = score_depuis(prio["dist_est_pc"], prio["pm_total_mas_an"], prio["W2"])
assert (s_re - prio["score"]).abs().max() < 5e-4, "score non reproduit"
print("Score composite reproduit a l'identique (tolerance 5e-4)")

ok = plx[(plx["parallax_3sigma"]) & (~plx["appariement_suspect"])].copy()
print(f"Parallaxes DR4 significatives (>= 3 sigma, appariement sain) : {len(ok)}")

m = ok.merge(prio, on="nom", suffixes=("_plx", "_prio"))
assert len(m) == len(ok), "perte au joint avec le classement"
m = m.drop(columns=["type_spectral_prio", "G_gaia_prio"])
m = m.rename(columns={"type_spectral_plx": "type_spectral",
                      "G_gaia_plx": "G_gaia"})
m = m.merge(main, on="nom")
assert (m["dist_est_pc_plx"] - m["dist_est_pc_prio"]).abs().max() < 1e-6

# ── 1. Rang avant / apres substitution des distances Gaia ───────────────────
prio2 = prio.copy()
dist2 = prio["dist_est_pc"].copy()
dist2.loc[m.index] = m["dist_gaia_pc"].values
prio2["score_v2"] = score_depuis(dist2, prio["pm_total_mas_an"], prio["W2"])
prio2 = prio2.sort_values("score_v2", ascending=False).reset_index(drop=True)
prio2["rang_v2"] = np.arange(1, len(prio2) + 1)
rv2 = prio2.set_index("nom")["rang_v2"]
m["rang_v2"] = m["nom"].map(rv2).astype(int)
m["score_v2"] = m["nom"].map(prio2.set_index("nom")["score_v2"])
m["delta_rang"] = m["rang_v2"] - m["rang"]

m["M_G"] = m["G_gaia"] - 5 * np.log10(m["dist_gaia_pc"] / 10.0)
m["e_M_G"] = (5.0 / np.log(10.0)) * m["e_dist_gaia_pc"] / m["dist_gaia_pc"]
m["M_W2"] = m["W2"] - 5 * np.log10(m["dist_gaia_pc"] / 10.0)
m["rapide"] = m["vtan_gaia_km_s"] > 100.0
m["discordante"] = ((m["rapport_dist_phot_gaia"] < 0.4)
                    | (m["rapport_dist_phot_gaia"] > 2.5))

# ── Chiffres pour le rapport ────────────────────────────────────────────────
avant = m.sort_values("rang")
print("\n-- Rangs avant / apres (les {len(m)}) --")
for _, r in avant.iterrows():
    print(f"  {r.nom:<22} {r.type_spectral:<5} d {r.dist_est_pc_prio:5.0f}->"
          f"{r.dist_gaia_pc:6.1f} pc  rang {int(r.rang):4d} -> {int(r.rang_v2):4d}"
          f" ({int(r.delta_rang):+5d})  v_tan {r.vtan_gaia_km_s:6.1f}"
          f"{'  RAPIDE' if r.rapide else ''}")

for seuil in (50, 100, 500):
    av = (m["rang"] <= seuil).sum()
    ap = (m["rang_v2"] <= seuil).sum()
    print(f"Top {seuil} : {av} -> {ap} des 22")
print(f"Delta median : {m['delta_rang'].median():+.0f} ; "
      f"reculent : {(m['delta_rang'] > 0).sum()}, progressent : "
      f"{(m['delta_rang'] < 0).sum()}, stables : {(m['delta_rang'] == 0).sum()}")

fall = m.nlargest(3, "delta_rang")
rise = m.nsmallest(3, "delta_rang")
print("Plus fortes chutes :")
for _, r in fall.iterrows():
    print(f"  {r.nom} ({r.type_spectral}) {int(r.rang)} -> {int(r.rang_v2)}")
print("Plus fortes progressions :")
for _, r in rise.iterrows():
    print(f"  {r.nom} ({r.type_spectral}) {int(r.rang)} -> {int(r.rang_v2)}")

print(f"\nCinematique rapide (v_tan Gaia > 100 km/s) : {int(m['rapide'].sum())}"
      f" ; delta median {m.loc[m['rapide'], 'delta_rang'].median():+.0f}")
print(f"Discordantes (rapport < 0,4 ou > 2,5) : {int(m['discordante'].sum())} ; "
      + ", ".join(m.loc[m["discordante"], "nom"]))

tard = m[m["spt_num"] >= 12.0]
print(f"\nTypes L tardifs (>= L2) : {len(tard)} ; rapport median "
      f"{tard['rapport_dist_phot_gaia'].median():.2f} ; M_G median "
      f"{tard['M_G'].median():.1f}")
print(f"Types L precoces (< L2) : rapport median "
      f"{m.loc[m['spt_num'] < 12.0, 'rapport_dist_phot_gaia'].median():.2f} ; "
      f"M_G median {m.loc[m['spt_num'] < 12.0, 'M_G'].median():.1f}")
l6 = m[m["type_spectral"] == "L6"]
if len(l6):
    r = l6.iloc[0]
    print(f"Cas L6 : {r.nom} d_Gaia {r.dist_gaia_pc:.0f} pc vs phot "
          f"{r.dist_est_pc_prio:.0f} pc (rapport {r.rapport_dist_phot_gaia:.2f}) ; "
          f"M_G {r.M_G:.1f} (v_tan {r.vtan_gaia_km_s:.0f} km/s)")

near = m[m["dist_gaia_pc"] <= 120]
far = m[m["dist_gaia_pc"] > 120]
print(f"\nAnchres proches (<= 120 pc) : {len(near)} ; M_G median "
      f"{near['M_G'].median():.1f} (plage {near['M_G'].min():.1f}–"
      f"{near['M_G'].max():.1f}) ; v_tan median {near['vtan_gaia_km_s'].median():.0f}"
      f" km/s ; rapport median {near['rapport_dist_phot_gaia'].median():.2f}")
print(f"Anchres lointaines (> 120 pc) : {len(far)} ; M_G median "
      f"{far['M_G'].median():.1f} (plage {far['M_G'].min():.1f}–"
      f"{far['M_G'].max():.1f}) ; v_tan median {far['vtan_gaia_km_s'].median():.0f}"
      f" km/s ; rapport median {far['rapport_dist_phot_gaia'].median():.2f} ; "
      f"cinematique rapide : {int(far['rapide'].sum())}/{len(far)}")
print(f"Ecart de rang absolu median : {m['delta_rang'].abs().median():.1f} ; "
      f"max {m['delta_rang'].abs().max():.0f}")

# ── CSV ─────────────────────────────────────────────────────────────────────
cols = ["nom", "type_spectral", "spt_num", "rang", "score",
        "dist_est_pc", "dist_gaia_pc", "rapport_dist_phot_gaia",
        "rang_avec_gaia", "score_avec_gaia", "delta_rang",
        "G_gaia", "M_G", "e_M_G", "W2", "M_W2",
        "vtan_gaia_km_s", "ruwe", "rapide", "discordante"]
ren = {"dist_est_pc_prio": "dist_est_pc", "score_v2": "score_avec_gaia",
       "rang_v2": "rang_avec_gaia"}
out = m.rename(columns=ren)[cols].sort_values("rang_avec_gaia")
out.to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"\nCSV : {OUTCSV} ({len(out)} lignes)")

# ── Figure 13 ───────────────────────────────────────────────────────────────
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(10.4, 4.6),
                                    constrained_layout=True)

# (1) rang avant / apres
lims = [100, 2600]
ax1.plot(lims, lims, color=G500, lw=1.0, zorder=1)
ax1.scatter(m["rang"], m["rang_v2"], s=34, alpha=0.9, zorder=3,
            color=C_BLUE, edgecolor="white", linewidth=0.4)
for _, r in m[m["rapide"]].iterrows():
    ax1.scatter(r["rang"], r["rang_v2"], s=46, color=C_ORANGE, zorder=4,
                edgecolor="white", linewidth=0.4)
for _, r in m[m["discordante"]].iterrows():
    dx = -8 if r.nom.startswith("J1445") else 8
    ax1.annotate(f"{r.nom}", xy=(r["rang"], r["rang_v2"]),
                 xytext=(dx, 12), textcoords="offset points",
                 ha="right" if dx < 0 else "left",
                 fontsize=9.5, color=G700,
                 arrowprops=dict(arrowstyle="-", color=G400, lw=0.7))
ax1.text(1900, 235, "progressent\n(rang plus petit)", fontsize=10, color=G500,
         ha="center")
ax1.text(1900, 2340, "reculent", fontsize=10, color=G500, ha="center")
ax1.set_xlim(*lims); ax1.set_ylim(*lims)
ax1.set_xlabel("Rang initial (distances photométriques)")
ax1.set_ylabel("Rang recalculé (distances Gaia)")
med_abs = m["delta_rang"].abs().median()
mx_abs = m["delta_rang"].abs().max()
ax1.set_title(f"Hiérarchie quasi intacte\n"
              f"(écart médian : {med_abs:.1f} ; max : {mx_abs:.0f})".replace(".", ","),
              loc="left")

# (2) magnitudes absolues par type spectral (deux populations)
for rapide, coul in ((True, C_ORANGE), (False, C_BLUE)):
    g = m[m["rapide"] == rapide]
    lab = ("M_G (v_tan > 100 km/s)" if rapide
           else "M_G (v_tan ≤ 100 km/s)")
    ax2.errorbar(g["spt_num"], g["M_G"], yerr=g["e_M_G"], fmt="o", ms=5,
                 color=coul, ecolor=G300, elinewidth=1.0, capsize=0,
                 zorder=3, label=lab)
l6 = m[m["nom"] == "J213116.50-125010.1"].iloc[0]
ax2.annotate(f"{l6.nom}\n(rapport {l6.rapport_dist_phot_gaia:.2f})",
             xy=(l6["spt_num"], l6["M_G"]), xytext=(-10, -28),
             textcoords="offset points", ha="right", va="top",
             fontsize=9.5, color=G700,
             arrowprops=dict(arrowstyle="-", color=G400, lw=0.7))
ax2.set_xticks([10, 11, 12, 13, 16])
ax2.set_xticklabels(["L0", "L1", "L2", "L3", "L6"])
ax2.invert_yaxis()
ax2.set_xlabel("Type spectral photométrique estimé")
ax2.set_ylabel("Magnitude absolue (mag)")
ax2.legend(loc="lower right", fontsize=9)
ax2.set_ylim(17.6, 12.6)
ax2.set_title("Ancrages lointains :\ntrop brillants pour leur type", loc="left")

# (3) cinematique vs rapport des distances
ax3.axvspan(0.7, 1.3, color=C_ORANGE, alpha=0.10)
ax3.axhline(100, color=G400, lw=0.8, ls=":")
ax3.scatter(m.loc[~m["rapide"], "rapport_dist_phot_gaia"],
            m.loc[~m["rapide"], "vtan_gaia_km_s"], s=34, color=C_BLUE,
            edgecolor="white", linewidth=0.4, zorder=3,
            label="v_tan ≤ 100 km/s")
ax3.scatter(m.loc[m["rapide"], "rapport_dist_phot_gaia"],
            m.loc[m["rapide"], "vtan_gaia_km_s"], s=46, color=C_ORANGE,
            edgecolor="white", linewidth=0.4, zorder=4,
            label="v_tan > 100 km/s")
j17 = m[m["nom"] == "J011705.60-482856.9"].iloc[0]
ax3.annotate(f"{j17.nom}\n{j17.vtan_gaia_km_s:.0f} km/s, L1.5",
             xy=(j17.rapport_dist_phot_gaia, j17.vtan_gaia_km_s),
             xytext=(14, -58), textcoords="offset points", fontsize=9.5,
             color=G700,
             arrowprops=dict(arrowstyle="-", color=G400, lw=0.7))
ax3.text(1.31, 45, "accord\nphotométrie ↔ parallaxe", fontsize=9,
         color=G500, va="bottom", ha="right")
ax3.set_xlabel("Rapport d phot. / d Gaia")
ax3.set_ylabel("Vitesse tangentielle Gaia (km/s)")
ax3.set_xlim(0.1, 1.35)
ax3.set_ylim(0, 240)
ax3.legend(loc="upper right", fontsize=9)
ax3.set_title("Sous-naines en filigrane", loc="left")

for ax in (ax1, ax2, ax3):
    ax.grid(True, alpha=0.10, color=G400)
    ax.set_axisbelow(True)

fig.suptitle("Les 22 parallaxes Gaia croisées avec le classement spectroscopique",
             fontsize=14.5, fontweight="bold", color=G900, x=0.02, ha="left")
fig.savefig(OUTPNG, dpi=200, facecolor="white")
plt.close(fig)
print(f"Figure : {OUTPNG} ({os.path.getsize(OUTPNG) / 1024:.0f} Ko)")


# MARKER_B
