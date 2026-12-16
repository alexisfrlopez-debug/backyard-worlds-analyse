#!/usr/bin/env python3
"""Piste 2, suite (fiche §7.2) — Suivi JWST des 28 candidates Y détectées W2-only.

Pour chaque candidate Y (table W2-only du catalogue Schneider et al. 2026) :
  - coordonnées puisées dans la désignation CatWISE (Jhhmmss.ss±ddmmss.s) ;
  - latitude écliptique (astropy) ;
  - fenêtres d'observabilité JWST sur 2027 : le champ de regard du télescope
    impose une élongation solaire de 85° à 135° ; fenêtres conservées si >= 7 jours.
    NB : get_sun/get_body d'astropy 8.0.3 sont défaillants dans cet environnement
    (Soleil quasi figé) -> éphéméride solaire analytique USNO (Almanac for
    Computers, 1990), précision ~0,01° sur la longitude apparente.
  - score de priorité (corrigé tour 6) : mouvement CONFIRMÉ ≥ 3σ (0,35) +
    couleur W1−W2 (limites basses, 0,35) + brillance W2 (0,30). Correction :
    les 28 W2-only ont TOUTES un PM mesuré dans la Table 1 (150-1202 mas/an) —
    21 confirmées (≥ 3σ), 7 de faible significativité (< 3σ) ; l'ancienne
    version inversait le drapeau « faible_mouvement ».

Sorties :
  download/donnees/byw_y_jwst_2027.csv
  download/graphiques/11_y_jwst_2027.png
"""
import os
import re
from datetime import date, timedelta

import numpy as np
import pandas as pd
import astropy.units as u
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord, GeocentricTrueEcliptic
from matplotlib.patches import Patch

ROOT = "/home/z/my-project"
YCSV = f"{ROOT}/download/donnees/byw_w2_only_candidates_Y_2026.csv"
MAIN = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
OUTCSV = f"{ROOT}/download/donnees/byw_y_jwst_2027.csv"
OUTPNG = f"{ROOT}/download/graphiques/11_y_jwst_2027.png"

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


def coords_from_name(nom):
    """« J002032.37+872303.7 » -> (ra_deg, dec_deg)."""
    m = re.match(r"^J(\d{2})(\d{2})([\d.]+)([+\-])(\d{2})(\d{2})([\d.]+)$", str(nom).strip())
    if not m:
        return None, None
    ra = 15 * (float(m[1]) + float(m[2]) / 60 + float(m[3]) / 3600)
    dec = float(m[5]) + float(m[6]) / 60 + float(m[7]) / 3600
    if m[4] == "-":
        dec = -dec
    return ra, dec


ydf = pd.read_csv(YCSV, encoding="utf-8-sig")
ydf["ra_deg"], ydf["dec_deg"] = zip(*[coords_from_name(n) for n in ydf["nom_catwise"]])
assert ydf["ra_deg"].notna().all(), "des désignations n'ont pas été décodées"

ecl = SkyCoord(ra=ydf["ra_deg"].values * u.deg, dec=ydf["dec_deg"].values * u.deg
               ).transform_to(GeocentricTrueEcliptic())
ydf["lat_ecl_deg"] = ecl.lat.deg

# ── Fenêtres JWST 2027 (élongation solaire 85°–135°) ────────────────────────
JD_2027 = 2461406.5           # 2027-01-01 00:00 UTC
EPS = np.radians(23.43928)     # obliquité J2000


def sun_vectors(jd):
    """Vecteurs unitaires ICRS du Soleil apparent — formule USNO 1990 (~0,01°).

    Contournement : astropy 8.0.3 (get_sun/get_body) rend ici un Soleil quasi
    figé à dec ≈ -22° quelle que soit la date (cf. scripts/probe_soleil*.py).
    """
    n = jd - 2451545.0
    g = np.radians((357.528 + 0.9856003 * n) % 360)
    lam = np.radians((280.460 + 0.9856474 * n
                      + 1.915 * np.sin(g) + 0.020 * np.sin(2 * g)) % 360)
    x, y = np.cos(lam), np.sin(lam)
    ye = np.cos(EPS) * y
    ze = np.sin(EPS) * y
    dec = np.arcsin(ze)
    ra = np.arctan2(ye, x)
    return np.vstack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra),
                      np.sin(dec)])


S = sun_vectors(JD_2027 + np.arange(365))          # 3 x 365
sun_dec = np.degrees(np.arcsin(S[2]))
assert sun_dec.min() < -15 and sun_dec.max() > 15, "éphéméride solaire incohérente"
ra, dec = np.deg2rad(ydf["ra_deg"].values), np.deg2rad(ydf["dec_deg"].values)
O = np.vstack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
E = np.rad2deg(np.arccos(np.clip(S.T @ O, -1, 1)))          # 365 x 28
mask = (E >= 85) & (E <= 135)


def windows_of(j):
    idx = np.flatnonzero(mask[:, j])
    out = []
    if idx.size:
        for s_ in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1):
            if len(s_) >= 7:
                out.append((int(s_[0]), int(s_[-1])))
    return out


def dstr(i):
    return (date(2027, 1, 1) + timedelta(days=i)).strftime("%d/%m")


ydf["fenetres"] = [windows_of(j) for j in range(len(ydf))]
ydf["fenetres_jwst_2027"] = ydf["fenetres"].map(
    lambda w: " ; ".join(f"{dstr(a)} → {dstr(b)} ({b - a + 1} j)" for a, b in w) or "aucune (>= 7 j)")
ydf["jours_observables_2027"] = ydf["fenetres"].map(lambda w: sum(b - a + 1 for a, b in w))

# ── Jointure Table 1 (PM réels) + score corrigé ──────────────────────────────
ydf = ydf.merge(pd.read_csv(MAIN, encoding="utf-8-sig")[
    ["nom", "pm_total_mas_an", "pm_signif_sigma", "mouvement_confirme"]],
    left_on="nom_catwise", right_on="nom", how="left").drop(columns="nom")
ydf["mouvement_confirme"] = ydf["mouvement_confirme"].astype(bool)
ydf["couleur_lim"] = pd.to_numeric(
    ydf["couleur_W1_W2_limite_mag"].astype(str).str.strip().str.lstrip(">"),
    errors="coerce")
ydf["score_priorite"] = (0.35 * ydf["mouvement_confirme"].astype(float)
                         + 0.35 * ydf["couleur_lim"].rank(pct=True)
                         + 0.30 * (1 - ydf["W2_mag"].rank(pct=True)))
ydf = ydf.sort_values("score_priorite", ascending=False).reset_index(drop=True)
ydf.insert(0, "rang", np.arange(1, len(ydf) + 1))


def conseil(r):
    if r["mouvement_confirme"] and r["rang"] <= 8:
        return (f"Voie A (PM confirmé ≥ 3σ : {r['pm_signif_sigma']:.1f}σ) : "
                "NIRSpec G395H/F290LP direct ; MIRI F770W pour les plus rouges")
    if r["mouvement_confirme"]:
        return (f"Voie A (PM confirmé ≥ 3σ : {r['pm_signif_sigma']:.1f}σ) : "
                "spectroscopie NIRSpec G395H directe")
    return (f"Voie B (PM faible {r['pm_signif_sigma']:.1f}σ < 3σ) : imagerie "
            "multi-époques d'abord pour écarter les contaminants lointains")


ydf["conseil_suivi"] = [conseil(r) for _, r in ydf.iterrows()]

cols = ["rang", "nom_catwise", "ra_deg", "dec_deg", "lat_ecl_deg", "W2_mag",
        "couleur_W1_W2_limite_mag", "faible_mouvement", "pm_total_mas_an",
        "pm_signif_sigma", "mouvement_confirme", "fenetres_jwst_2027",
        "jours_observables_2027", "score_priorite", "conseil_suivi"]
ydf[cols].to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"CSV : {OUTCSV} ({len(ydf)} lignes)")
print(f"Mouvement confirmé (>= 3 sigma) : {int(ydf['mouvement_confirme'].sum())}/28 ; "
      f"faible : {int((~ydf['mouvement_confirme']).sum())}/28")
print("Top 8 :")
for _, r in ydf.head(8).iterrows():
    print(f"  #{int(r.rang):2d} {r.nom_catwise:<22} W2={r.W2_mag:5.2f}"
          f"  W1-W2>{r.couleur_lim:.2f}  mu={r.pm_total_mas_an:6.1f} mas/an"
          f" ({r.pm_signif_sigma:5.2f} sigma)  {r.jours_observables_2027:3d} j"
          f"  score={r.score_priorite:.3f}")
no_win = ydf[ydf["jours_observables_2027"] == 0]
print(f"Sans fenêtre >= 7 jours : {len(no_win)}")

# ── Figure 11 — diagramme de Gantt ───────────────────────────────────────────
fig, ax = plt.subplots(figsize=(12.8, 8.6), constrained_layout=True)
for i, r in enumerate(ydf.itertuples()):
    color = C_ORANGE if r.mouvement_confirme else G300
    for a, b in r.fenetres:
        ax.barh(i, b - a + 1, left=a, height=0.62, color=color,
                edgecolor="white", linewidth=0.4, zorder=3)
ax.set_yticks(range(len(ydf)))
ax.set_yticklabels([f"{r.nom_catwise}  (W2={r.W2_mag:.1f})" for r in ydf.itertuples()],
                   fontsize=7.6)
ax.invert_yaxis()
month_starts = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
ax.set_xticks(month_starts)
ax.set_xticklabels(["Janv", "Févr", "Mars", "Avr", "Mai", "Juin",
                    "Juil", "Août", "Sept", "Oct", "Nov", "Déc"], fontsize=9)
ax.set_xlim(-2, 372)
ax.xaxis.grid(True, alpha=0.10, color=G400)
ax.set_axisbelow(True)
ax.set_xlabel("2027 — fenêtres d'observabilité (élongation solaire 85°–135°, fenêtres ≥ 7 jours)")
ax.set_title("Candidates Y détectées W2-only — suivi JWST/MIRI 2027", loc="left")
ax.legend(handles=[Patch(color=C_ORANGE, label="Mouvement confirmé ≥ 3σ (21/28)"),
                   Patch(color=G300, label="Mouvement faible < 3σ (7/28)")],
          loc="lower right", bbox_to_anchor=(1, 1.005), fontsize=8.5)
fig.savefig(OUTPNG, dpi=200, facecolor="white")
plt.close(fig)
print(f"Figure : {OUTPNG} ({os.path.getsize(OUTPNG) / 1024:.0f} Ko)")
