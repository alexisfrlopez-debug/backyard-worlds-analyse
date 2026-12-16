#!/usr/bin/env python3
"""Plan JWST Cycle 7 des 28 candidates Y — version deux voies (tours 6+7).

Reconstruction conforme au 6e tour + corrections du 7e tour :
  - voie A = 21 candidates a mouvement confirme par la Table 1 (note vide) ;
    avec la formule quadratique unifiee (tour 7), les 21 sont toutes >= 3 sigma
    (3,04 a 12,59 sigma) : le recalcul CONFIRME le drapeau du catalogue.
  - voie B = 7 candidates de faible significativite (note 2, 1,39-2,99 sigma).
  - score voie A = 0,45 couleur + 0,30 W2 + 0,25 significativite PM ;
    score voie B = 0,40 couleur + 0,30 W2 + 0,30 amplitude PM
    (plus de bonus « mouvement non mesure » qui primait les cibles les moins sures).
  - fenetres DDT 2027 + GO Cycle 7 reassignees par index d'origine apres tri
    (bug de la figure 11 corrige au tour 6).
  - significativite PM : formule quadratique de l'article, colonne unifiee du
    CSV principal (tour 7) — J205435 : 12,59 sigma (l'ancienne formule donnait 9,02).

Sorties :
  download/donnees/byw_y_jwst_cycle7_plan.csv
  download/graphiques/11_y_jwst_cycles.png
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
OUTCSV = f"{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv"
OUTPNG = f"{ROOT}/download/graphiques/11_y_jwst_cycles.png"

C_BLUE, C_ORANGE = "#0077BB", "#EE7733"
G900, G700, G500, G400, G300 = "#111827", "#374151", "#6B7280", "#9CA3AF", "#D1D5DB"

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": G300, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "xtick.major.size": 0, "ytick.major.size": 0,
    "xtick.labelsize": 9, "ytick.labelsize": 10,
    "axes.labelsize": 10.5, "axes.titlesize": 13,
    "axes.titleweight": "bold", "axes.titlepad": 10,
    "legend.frameon": False, "legend.fontsize": 9,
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
assert ydf["ra_deg"].notna().all(), "designations non decodees"
ecl = SkyCoord(ra=ydf["ra_deg"].values * u.deg, dec=ydf["dec_deg"].values * u.deg
               ).transform_to(GeocentricTrueEcliptic())
ydf["lat_ecl_deg"] = ecl.lat.deg

# ── PM et significativite unifiee depuis le CSV principal (tour 7) ──────────
main = pd.read_csv(MAIN, encoding="utf-8-sig")
pmcols = ["nom", "pm_ra_mas_an", "pm_dec_mas_an", "pm_total_mas_an",
          "pm_signif_sigma", "e_pm_ra", "e_pm_dec", "mouvement_confirme"]
ydf = ydf.merge(main[pmcols], left_on="nom_catwise", right_on="nom", how="left")
assert ydf["pm_total_mas_an"].notna().all(), "PM manquants dans la fusion"

# ── Ephemeride solaire USNO (astropy 8.0.3 defaillant, cf. fiche §5.8) ─────
EPS = np.radians(23.43928)


def jd00(d):
    return d.toordinal() + 1721424.5


def sun_vectors(jd):
    n = jd - 2451545.0
    g = np.radians((357.528 + 0.9856003 * n) % 360)
    lam = np.radians((280.460 + 0.9856474 * n
                      + 1.915 * np.sin(g) + 0.020 * np.sin(2 * g)) % 360)
    x, y = np.cos(lam), np.sin(lam)
    ye, ze = np.cos(EPS) * y, np.sin(EPS) * y
    dec = np.arcsin(ze)
    ra = np.arctan2(ye, x)
    return np.vstack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra),
                      np.sin(dec)])


ra, dec = np.deg2rad(ydf["ra_deg"].values), np.deg2rad(ydf["dec_deg"].values)
O = np.vstack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def elongations(d0, n_days):
    S = sun_vectors(jd00(d0) + np.arange(n_days))
    sdec = np.degrees(np.arcsin(S[2]))
    assert sdec.min() < -15 and sdec.max() > 15, "ephemeride solaire incoherente"
    return np.rad2deg(np.arccos(np.clip(S.T @ O, -1, 1)))   # n_days x 28


def windows(E, min_len=7):
    mask = (E >= 85) & (E <= 135)
    out = []
    for j in range(mask.shape[1]):
        idx = np.flatnonzero(mask[:, j])
        wl = []
        if idx.size:
            for s_ in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1):
                if len(s_) >= min_len:
                    wl.append((int(s_[0]), int(s_[-1])))
        out.append(wl)
    return out


def wstr(wl, d0):
    def dstr(i):
        d = d0 + timedelta(days=int(i))
        return f"{d.day:02d}/{d.month:02d}/{str(d.year)[2:]}"
    return " ; ".join(f"{dstr(a)} → {dstr(b)} ({b - a + 1} j)" for a, b in wl)


D_DDT = date(2027, 1, 1)
D_C7 = date(2028, 7, 1)
E_ddt = elongations(D_DDT, 365)
E_c7 = elongations(D_C7, 365)
W_ddt = windows(E_ddt)
W_c7 = windows(E_c7)

ydf["fenetres_ddt_2027"] = [wstr(w, D_DDT) for w in W_ddt]
ydf["jours_ddt_2027"] = [sum(b - a + 1 for a, b in w) for w in W_ddt]
ydf["fenetres_go_cycle7"] = [wstr(w, D_C7) for w in W_c7]
ydf["jours_go_cycle7"] = [sum(b - a + 1 for a, b in w) for w in W_c7]

# ── Voies : drapeau de la Table 1 (note vide = confirme ; note 2 = faible) ──
ydf["voie"] = np.where(ydf["mouvement_confirme"], "A", "B")
ydf["note_pm"] = ydf["mouvement_confirme"].map({True: "", False: "2"})
ydf["couleur_lim"] = pd.to_numeric(
    ydf["couleur_W1_W2_limite_mag"].astype(str).str.strip().str.lstrip(">"),
    errors="coerce")

# ── Scores deux voies (tour 6, sans bonus « mouvement non mesure ») ─────────
# masques en tableaux numpy (alignement positionnel, sûr après tri — fiche §5.15)
mA = (ydf["voie"] == "A").values
mB = (ydf["voie"] == "B").values
ydf["score_priorite"] = np.nan
ydf.loc[mA, "score_priorite"] = (
    0.45 * ydf.loc[mA, "couleur_lim"].rank(pct=True)
    + 0.30 * (1 - ydf.loc[mA, "W2_mag"].rank(pct=True))
    + 0.25 * ydf.loc[mA, "pm_signif_sigma"].rank(pct=True))
# vérification : 21 lignes en voie A avant tri
assert int(mA.sum()) == 21 and int(mB.sum()) == 7, "voies A/B incohérentes"
mB = (ydf["voie"] == "B").values  # noqa: F811 (masque numpy)
ydf.loc[mB, "score_priorite"] = (
    0.40 * ydf.loc[mB, "couleur_lim"].rank(pct=True)
    + 0.30 * (1 - ydf.loc[mB, "W2_mag"].rank(pct=True))
    + 0.30 * ydf.loc[mB, "pm_total_mas_an"].rank(pct=True))

# fenêtres calculées sur l'ordre d'origine du CSV W2-only : les mémoriser
# PAR NOM avant tout tri (le bug de réassignation du tour 6 ne doit pas revenir).
orig_names = ydf["nom_catwise"].tolist()

# ── Tri : voie A d'abord (par score), puis voie B ; rang global et par voie ─
ydf = ydf.sort_values(["voie", "score_priorite"],
                     ascending=[True, False]).reset_index(drop=True)
ydf.insert(0, "rang", np.arange(1, len(ydf) + 1))
ydf["rang_voie"] = ydf.groupby("voie").cumcount() + 1


def strategie(voie):
    if voie == "A":
        return ("Voie A (mouvement confirmé, Table 1) — GO Cycle 7 : NIRSpec "
                "G395H/F290LP fente S200A1 directement, sans imagerie de "
                "pré-sélection (option DDT 2027 pour le top 3)")
    return ("Voie B (mouvement faible, note 2) — NIRCam F444W 2 époques "
            "(PM + ancrage parallaxe WISE/CatWISE) d'abord, NIRSpec si Y "
            "confirmée")


ydf["strategie_cycle"] = ydf["voie"].map(strategie)

cols = ["rang", "rang_voie", "voie", "nom_catwise", "ra_deg", "dec_deg", "lat_ecl_deg",
        "W2_mag", "couleur_W1_W2_limite_mag", "faible_mouvement",
        "mouvement_confirme", "note_pm", "pm_ra_mas_an", "pm_dec_mas_an",
        "pm_total_mas_an", "pm_signif_sigma", "fenetres_ddt_2027", "jours_ddt_2027",
        "fenetres_go_cycle7", "jours_go_cycle7", "score_priorite", "strategie_cycle"]
ydf[cols].to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"CSV : {OUTCSV} ({len(ydf)} lignes)")
mA_post = (ydf["voie"] == "A").values   # masques recalculés APRÈS le tri
mB_post = (ydf["voie"] == "B").values
print(f"Voie A (confirmées) : {int(mA_post.sum())} — toutes ≥ 3σ (quadratique) : "
      f"{int((ydf.loc[mA_post, 'pm_signif_sigma'] >= 3).sum())} ; "
      f"σ plage {ydf.loc[mA_post, 'pm_signif_sigma'].min():.2f}"
      f"-{ydf.loc[mA_post, 'pm_signif_sigma'].max():.2f}")
print(f"Voie B (faibles) : {int(mB_post.sum())} — σ plage "
      f"{ydf.loc[mB_post, 'pm_signif_sigma'].min():.2f}"
      f"-{ydf.loc[mB_post, 'pm_signif_sigma'].max():.2f}")
print(f"Sans fenêtre Cycle 7 ≥ 7 j : {(ydf['jours_go_cycle7'] == 0).sum()}")
print(f"Sans fenêtre DDT 2027 ≥ 7 j : {(ydf['jours_ddt_2027'] == 0).sum()}")

# ── Figure 11 v4 — Gantt 2 panneaux, bicolore par voie + séparatrice ─────────
W_ddt_by = {name: w for name, w in zip(orig_names, W_ddt)}
W_c7_by = {name: w for name, w in zip(orig_names, W_c7)}

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 7.6), sharey=True,
                               constrained_layout=True)

for ax, byw, d0, titre in [(ax1, W_ddt_by, D_DDT,
                            "DDT 2027 (à tout moment, ≤ 15 h)"),
                           (ax2, W_c7_by, D_C7,
                            "GO Cycle 7 (juillet 2028 – juin 2029)")]:
    for i, r in enumerate(ydf.itertuples()):
        wl = byw[r.nom_catwise]
        color = C_BLUE if r.voie == "A" else C_ORANGE
        for a, b in wl:
            ax.barh(i, b - a + 1, left=a, height=0.62, color=color,
                    edgecolor="white", linewidth=0.4, zorder=3)
    mois = []
    m = d0
    while m <= d0 + timedelta(days=364):
        if m.month in (1, 4, 7, 10):
            mois.append(m)
        m = date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    ax.set_xticks([(mo - d0).days for mo in mois])
    ax.set_xticklabels([mo.strftime("%b %y") for mo in mois], fontsize=10)
    ax.set_xlim(-2, 367)
    ax.xaxis.grid(True, alpha=0.10, color=G400)
    ax.set_axisbelow(True)
    ax.set_title(titre, loc="left", fontsize=12.5)
    ax.set_xlabel("Fenêtres ≥ 7 jours (élongation solaire 85°–135°)",
                  fontsize=10.5)

ax1.set_yticks(range(len(ydf)))
ax1.set_yticklabels([f"{r.nom_catwise}  (W2={r.W2_mag:.1f})" for r in ydf.itertuples()],
                    fontsize=9.5)
ax1.invert_yaxis()
# séparatrice entre voie A (haut) et voie B (bas)
n_a = int(mA.sum())
ax1.axhline(n_a - 0.5, color=G700, lw=1.0, ls=(0, (4, 3)), zorder=4)
ax2.axhline(n_a - 0.5, color=G700, lw=1.0, ls=(0, (4, 3)), zorder=4)
ax1.annotate("voie A — NIRSpec direct (21)", xy=(0.02, n_a / 2), fontsize=9,
             color=C_BLUE, fontweight="bold", va="center")
ax1.annotate("voie B — NIRCam d'abord (7)", xy=(0.02, (n_a + len(ydf)) / 2),
             fontsize=9, color=C_ORANGE, fontweight="bold", va="center")

fig.legend(handles=[Patch(color=C_BLUE, label="Voie A — mouvement confirmé (note Table 1 vide)"),
                    Patch(color=C_ORANGE, label="Voie B — mouvement faible (note 2)")],
           loc="outside lower center", ncol=2, fontsize=9)
fig.suptitle("Candidates Y détectées W2-only — plan de suivi JWST Cycle 7 en deux voies",
             fontsize=14, fontweight="bold", x=0.02, ha="left")
fig.savefig(OUTPNG, dpi=200, facecolor="white")
plt.close(fig)
print(f"Figure : {OUTPNG} ({os.path.getsize(OUTPNG) / 1024:.0f} Ko)")
