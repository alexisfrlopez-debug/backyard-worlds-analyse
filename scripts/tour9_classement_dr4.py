#!/usr/bin/env python3
"""Tour 9 — Croisement des parallaxes Gaia DR4 (>= 3 sigma) avec le classement
spectroscopique (score composite proximite / mouvement propre / brillance W2).

Remplace suivi7_parallaxes_classement.py (qui portait une corruption de texte
et travaillait sur DR3 / 22 ancrages) : la table DR4 fournit 120 ancrages.

CORRIGE AU 17e TOUR (16/12/2026) : bug d'alignement d'index — la substitution
des distances Gaia tombait sur les lignes 0..119 du classement au lieu des
ancrages ; les valeurs du 9e tour (94/23/3, mediane 28, max 1 355) etaient
des artefacts. Corrige : 86 reculent / 33 progressent / 1 stable,
mediane |drang| 225, max 1 756, top 100 : 6 -> 11, top 500 : 40 -> 32
(sens desormais coherent avec d_Gaia > d_phot pour 89/120 ancrages).

Sorties :
  download/donnees/byw_parallaxes_classement_spt.csv
  download/graphiques/13_parallaxes_classement.png
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "/home/z/my-project"
CSV_MAIN = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
CSV_PRIO = f"{ROOT}/download/donnees/byw_priorites_spectroscopiques.csv"
CSV_PLX = f"{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv"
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


prio = pd.read_csv(CSV_PRIO, encoding="utf-8-sig")
plx = pd.read_csv(CSV_PLX, encoding="utf-8-sig")
main = pd.read_csv(CSV_MAIN, encoding="utf-8-sig", usecols=["nom", "J"])
print(f"Classement spectroscopique : {len(prio)} candidates ; "
      f"table parallaxes DR4 : {len(plx)} lignes")

s_re = score_depuis(prio["dist_est_pc"], prio["pm_total_mas_an"], prio["W2"])
assert (s_re - prio["score"]).abs().max() < 5e-4, "score non reproduit"
print("Score composite reproduit a l'identique (tolerance 5e-4)")

ok = plx[(plx["parallax_3sigma"]) & (~plx["appariement_suspect"])].copy()
print(f"Parallaxes DR4 significatives (>= 3 sigma, appariement sain) : {len(ok)}")

d4 = ok.merge(prio, on="nom", suffixes=("_plx", "_prio"))
assert len(d4) == len(ok), "perte au joint avec le classement"
d4 = d4.drop(columns=["type_spectral_prio", "G_gaia_prio"])
d4 = d4.rename(columns={"type_spectral_plx": "type_spectral",
                        "G_gaia_plx": "G_gaia"})
d4 = d4.merge(main, on="nom")

# ── 1. Rang avant / apres substitution des distances Gaia ───────────────────
# CORRECTION du 17e tour (16/12/2026, 5e evaluation independante § 3.3) :
# l'ancien code faisait `dist2.loc[d4.index] = d4["dist_gaia_pc"].values` ;
# or l'index de d4 (0..119, reinitialise par les merges) designait les
# LIGNES 0..119 du classement (positions), pas les ancrages (noms) — seuls 11
# des 120 ancrages s'y trouvaient. Les chiffres publies au 9e tour
# (« 94 progressent, 23 reculent, mediane 28 ») etaient des artefacts de ce
# bug. La substitution se fait desormais PAR NOM. Valeurs corrigees :
# 86 reculent, 33 progressent, 1 stable, mediane |drang| 225, max 1 756.
prio2 = prio.copy()
dist2 = prio["dist_est_pc"].copy()
_gaia_map = d4.set_index("nom")["dist_gaia_pc"]
_mask = prio["nom"].isin(_gaia_map.index)
dist2[_mask] = prio.loc[_mask, "nom"].map(_gaia_map).values
assert dist2[_mask].notna().all() and _mask.sum() == len(d4)
prio2["score_v2"] = score_depuis(dist2, prio["pm_total_mas_an"], prio["W2"])
prio2 = prio2.sort_values("score_v2", ascending=False).reset_index(drop=True)
prio2["rang_v2"] = np.arange(1, len(prio2) + 1)
rv2 = prio2.set_index("nom")["rang_v2"]
d4["rang_v2"] = d4["nom"].map(rv2).astype(int)
d4["score_v2"] = d4["nom"].map(prio2.set_index("nom")["score_v2"])
d4["delta_rang"] = d4["rang_v2"] - d4["rang"]

d4["M_G"] = d4["G_gaia"] - 5 * np.log10(d4["dist_gaia_pc"] / 10.0)
d4["e_M_G"] = (5.0 / np.log(10.0)) * d4["e_dist_gaia_pc"] / d4["dist_gaia_pc"]
d4["M_W2"] = d4["W2"] - 5 * np.log10(d4["dist_gaia_pc"] / 10.0)
d4["rapide"] = d4["vtan_gaia_km_s"] > 100.0
d4["discordante"] = ((d4["rapport_dist_phot_gaia"] < 0.4)
                     | (d4["rapport_dist_phot_gaia"] > 2.5))

# ── Chiffres pour le rapport ────────────────────────────────────────────────
for seuil in (50, 100, 500):
    av = int((d4["rang"] <= seuil).sum())
    ap = int((d4["rang_v2"] <= seuil).sum())
    print(f"Top {seuil} : {av} -> {ap} des {len(d4)}")
print(f"Delta median : {d4['delta_rang'].median():+.0f} ; "
      f"reculent : {int((d4['delta_rang'] > 0).sum())}, progressent : "
      f"{int((d4['delta_rang'] < 0).sum())}, stables : "
      f"{int((d4['delta_rang'] == 0).sum())}")
print(f"Ecart absolu median : {d4['delta_rang'].abs().median():.1f} ; "
      f"max {d4['delta_rang'].abs().max():.0f}")
print(f"Cinematique rapide : {int(d4['rapide'].sum())} ; "
      f"delta median {d4.loc[d4['rapide'], 'delta_rang'].median():+.0f}")
print(f"Discordantes : {int(d4['discordante'].sum())} ; "
      + ", ".join(d4.loc[d4['discordante'], "nom"]))

tard = d4[d4["spt_num"] >= 12.0]
prec = d4[d4["spt_num"] < 12.0]
print(f"\nL tardifs (>= L2) : {len(tard)} ; rapport median "
      f"{tard['rapport_dist_phot_gaia'].median():.2f} ; M_G median {tard['M_G'].median():.1f}")
print(f"L precoces (< L2) : rapport median "
      f"{prec['rapport_dist_phot_gaia'].median():.2f} ; M_G median {prec['M_G'].median():.1f}")

near = d4[d4["dist_gaia_pc"] <= 120]
far = d4[d4["dist_gaia_pc"] > 120]
print(f"\nAnchres proches (<= 120 pc) : {len(near)} ; M_G median "
      f"{near['M_G'].median():.1f} (plage {near['M_G'].min():.1f}-{near['M_G'].max():.1f}) ; "
      f"v_tan median {near['vtan_gaia_km_s'].median():.0f} km/s ; rapport median "
      f"{near['rapport_dist_phot_gaia'].median():.2f}")
print(f"Anchres lointaines (> 120 pc) : {len(far)} ; M_G median "
      f"{far['M_G'].median():.1f} (plage {far['M_G'].min():.1f}-{far['M_G'].max():.1f}) ; "
      f"v_tan median {far['vtan_gaia_km_s'].median():.0f} km/s ; rapport median "
      f"{far['rapport_dist_phot_gaia'].median():.2f} ; rapide "
      f"{int(far['rapide'].sum())}/{len(far)}")

# ── CSV ─────────────────────────────────────────────────────────────────────
ren = {"dist_est_pc_plx": "dist_est_pc", "score_v2": "score_avec_gaia",
       "rang_v2": "rang_avec_gaia"}
out = d4.rename(columns=ren)
out = out[["nom", "type_spectral", "spt_num", "rang", "score", "dist_est_pc",
           "dist_gaia_pc", "rapport_dist_phot_gaia", "rang_avec_gaia",
           "score_avec_gaia", "delta_rang", "G_gaia", "M_G", "e_M_G", "W2",
           "M_W2", "vtan_gaia_km_s", "ruwe", "rapide", "discordante"]]
out = out.sort_values("rang_avec_gaia")
out.to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"\nCSV : {OUTCSV} ({len(out)} lignes)")

# ── Figure 13 ───────────────────────────────────────────────────────────────
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(10.4, 4.6),
                                    constrained_layout=True)

ax1.plot([1, 3006], [1, 3006], color=G500, lw=1.0, zorder=1)
ax1.scatter(d4["rang"], d4["rang_v2"], s=30, alpha=0.9, zorder=3,
            color=C_BLUE, edgecolor="white", linewidth=0.4)
for _, r in d4[d4["delta_rang"].abs() > 500].iterrows():
    ax1.annotate(r["nom"], xy=(r["rang"], r["rang_v2"]),
                 xytext=(6, -12), textcoords="offset points",
                 fontsize=9, color=G700,
                 arrowprops=dict(arrowstyle="-", color=G400, lw=0.7))
ax1.set_xlim(0, 3006); ax1.set_ylim(0, 3006)
ax1.set_xlabel("Rang nominal (§ 10.1)")
ax1.set_ylabel("Rang avec distances Gaia DR4")
ax1.set_title(f"{len(d4)} ancrages DR4 ≥ 3σ", loc="left")
ax1.text(1800, 235, "progressent", fontsize=10, color=G500, ha="center")
ax1.text(1800, 2750, "reculent", fontsize=10, color=G500, ha="center")

bins = np.arange(0, 1401, 50)
ax2.hist(d4["delta_rang"].abs(), bins=bins, color=C_BLUE, alpha=0.85)
ax2.set_xlabel("|Δrang| (places)")
ax2.set_ylabel("Nombre d'ancrages")
ax2.set_title(f"Médiane |Δrang| = {d4['delta_rang'].abs().median():.0f}", loc="left")

ax3.scatter(d4["dist_gaia_pc"], d4["rapport_dist_phot_gaia"], s=30,
            alpha=0.85, color=C_BLUE, edgecolor="white", linewidth=0.3)
ax3.axhline(1.0, color=G700, lw=1.0)
ax3.axvline(120, color=G500, lw=0.8, ls=":")
ax3.set_xlabel("Distance Gaia DR4 (pc)")
ax3.set_ylabel("Rapport d phot. / d Gaia")
ax3.set_title(f"Proches {near['rapport_dist_phot_gaia'].median():.2f} · "
              f"lointaines {far['rapport_dist_phot_gaia'].median():.2f}", loc="left")
fig.suptitle("Classement spectroscopique recalculé avec les distances parallactiques Gaia DR4",
             fontsize=13.5, fontweight="bold", x=0.02, ha="left")
fig.savefig(OUTPNG, dpi=200, facecolor="white")
plt.close(fig)
print(f"Figure : {OUTPNG}")
