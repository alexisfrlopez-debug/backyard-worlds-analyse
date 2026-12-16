#!/usr/bin/env python3
"""Tour 15 — Figure 19 : les suites des empilements (re-sondage + veille).

Deux panneaux, style du rapport (make_charts.py / tour14_figure.py) :
  A. Carte galactique — nos 3 086 candidates (gris), les 62 dans
     l'empreinte Euclid Q1 (bleu), les 6 candidates d'Essai (2026) (rouge) :
     deux échantillons disjoints dans le ciel comme dans les listes ;
  B. Espace des paramètres W2 × mouvement propre — les mêmes échantillons :
     Essai mine exactement la même fenêtre (W2 16,4-17,2 ; pm 80-236 mas/an)
     que nos W2-only — la fenêtre de nouveauté est activement exploitée par
     d'autres, preuve datée pour l'argument DDT.

Sortie : download/graphiques/19_suites_veille.png
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/download/graphiques/19_suites_veille.png"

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

# ------------------------------------------------------------------ données
lt = pd.read_csv(f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv",
                 encoding="utf-8-sig")
y28 = pd.read_csv(f"{ROOT}/download/donnees/byw_y_jwst_2027.csv",
                  encoding="utf-8-sig")
eu = pd.read_csv(f"{ROOT}/download/donnees/byw_euclid_q1_empilement.csv",
                 encoding="utf-8-sig")
essai = pd.read_csv(
    f"{ROOT}/data/externe/tour15_zenodo/"
    "25244354_euclid_dr1_spherex_6_candidates_catalog_v1.csv")

# calcul l/b pour les 6 candidates Essai (positions Euclid, précision du graphe
# seulement — le recoupement officiel est fait par désignation + cônes)
from astropy.coordinates import SkyCoord                            # noqa: E402
import astropy.units as u                                            # noqa: E402
c = SkyCoord(ra=essai["RA_Euc_deg"].values * u.deg,
            dec=essai["Dec_Euc_deg"].values * u.deg, frame="icrs")
essai["lon_gal"] = c.galactic.l.deg
essai["lat_gal"] = c.galactic.b.deg

w2only = lt[lt["nom"].isin(set(y28["nom_catwise"]))]

fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.15), constrained_layout=True)

# ------------------------------------------------------------------ panneau A
ax = axes[0]
ax.scatter(lt["lon_gal_deg"], lt["lat_gal_deg"], s=4, c=G400, alpha=0.38,
           linewidths=0, label="nos 3 086 candidates (Table 1)")
# positions galactiques des 62 Q1 : recalculées depuis ra/dec propagés 2024
c2 = SkyCoord(ra=eu["ra_2024"].values * u.deg, dec=eu["dec_2024"].values * u.deg,
             frame="icrs")
ax.scatter(c2.galactic.l.deg, c2.galactic.b.deg, s=22, marker="s",
           facecolor="none", edgecolor=C_BLUE, linewidths=1.1,
           label="62 dans l'empreinte Euclid Q1")
ax.scatter(essai["lon_gal"], essai["lat_gal"], s=64, marker="*",
           facecolor=C_RED, edgecolor="#7a1a10", linewidths=0.5,
           label="6 candidates Essai (2026), Euclid DR1 wide", zorder=5)
for n, r in essai.iterrows():
    ax.annotate("J" + str(essai.loc[n, "CatWISE_Name"]).replace("CWISE ", "")[1:],
                (r["lon_gal"], r["lat_gal"]), textcoords="offset points",
                xytext=(5, -9), fontsize=6.2, color=G700)
ax.set_xlim(0, 360)
ax.set_ylim(-90, 90)
ax.set_xticks([0, 60, 120, 180, 240, 300, 360])
ax.set_yticks([-90, -45, 0, 45, 90])
ax.set_xlabel("Longitude galactique l (°)")
ax.set_ylabel("Latitude galactique b (°)")
ax.set_title("A. Deux échantillons disjoints — 0/6 Essai dans nos 3 086")
ax.legend(loc="lower left", fontsize=7.4, handletextpad=0.35)

# ------------------------------------------------------------------ panneau B
ax = axes[1]
ok = lt["W2"].notna() & lt["pm_total_mas_an"].notna()
ax.scatter(lt.loc[ok, "W2"], lt.loc[ok, "pm_total_mas_an"], s=4, c=G400,
           alpha=0.38, linewidths=0, label="nos 3 086 (W2 CatWISE)")
ok2 = w2only["W2"].notna() & w2only["pm_total_mas_an"].notna()
ax.scatter(w2only.loc[ok2, "W2"], w2only.loc[ok2, "pm_total_mas_an"], s=30,
           facecolor=C_BLUE, edgecolor="white", linewidths=0.5,
           label="nos 28 W2-only (file Y)", zorder=4)
ax.scatter(essai["W2_Vega"], essai["pm_2ep_mas_yr"], s=64, marker="*",
           facecolor=C_RED, edgecolor="#7a1a10", linewidths=0.5,
           label="6 candidates Essai (2026)", zorder=5)
ax.annotate("même fenêtre W2 × pm,\naucun objet commun",
            (16.45, 215), fontsize=8, color=C_RED, ha="left")
ax.set_xlim(11.5, 18.6)
ax.set_ylim(0, 500)
ax.set_xlabel("W2 CatWISE (mag, Vega)")
ax.set_ylabel("Mouvement propre total (mas/an)")
ax.set_title("B. Essai mine la même fenêtre de nouveauté (W2 16,4-17,2 ; pm 80-236)")
ax.legend(loc="upper right", fontsize=7.4, handletextpad=0.35)

fig.savefig(OUT)
print("OK :", OUT)
import os
print("taille :", os.path.getsize(OUT), "octets")
