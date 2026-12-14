#!/usr/bin/env python3
"""Piste JWST, refinement (fiche §7.2, 3e session) — Plan Cycle 7 aligne sur les
contraintes reelles du telescope.

Etat des Cycles au 14/12/2026 (source STScI) :
  - Cycle 5 : observations en cours depuis le 01/07/2026 (jusqu'au 30/06/2027) ;
  - Cycle 6 : appel publie le 20/07/2026, propositions closes le 30/09/2026
    (echuance passee), TAC 01-11/02/2027, selections mi-fin mars 2027,
    observations du 01/07/2027 au 30/06/2028 ;
  - Cycle 7 : aucune date officielle ; par analogie, appel ~juillet 2027,
    depot ~fin sept./oct. 2027, observations 01/07/2028-30/06/2029
    -> la seule voie GO exploitable aujourd'hui pour de nouvelles cibles.
  - DDT (Directeur's Discretionary Time) : depot a tout moment, programmes
    "Time-Critical" typiquement < 15 h (politique Cycle 5) -> les fenetres 2027
    ne sont accessibles que par cette voie.

Correction du tour 6 (2026-12-14, cf. evaluation Qwen) :
  l'ancienne version interpretait la colonne « faible_mouvement » a l'envers
  (mvt_mesure = faible_mouvement=="oui"). En realite les 28 sources W2-only
  figurent TOUTES dans la Table 1 avec un mouvement propre mesure
  (150-1202 mas/an) : 21 a mouvement CONFIRME (>= 3 sigma, note vide, membres
  des 3 006 confirmees) et 7 a signification FAIBLE (< 3 sigma, note 2 /
  tablenotemark a « Low proper motion significance »). Le score et la
  strategie sont corriges en consequence : deux voies (A : NIRSpec direct
  pour les 21 confirmees ; B : NIRCam F444W 2 epoques d'abord pour les 7
  faible signification, quasars/galaxies rouges non exclus).

Pour chaque candidate Y (W2-only, Schneider et al. 2026) :
  - fenetres DDT 2027 (elongation solaire 85-135 deg, >= 7 j) ;
  - fenetres GO Cycle 7 (01/07/2028 - 30/06/2029, meme contrainte) ;
  - mouvement propre Table 1 joine (pm_ra/dec, pm_total, significativite,
    formule quadratique par composante) ;
  - score de priorite : mouvement confirme (0,35) + couleur (0,35) + W2 (0,30) ;
  - strategie recommandee a deux voies (A : spectroscopie directe ;
    B : imagerie d'abord).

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

# ── Ephemeride solaire USNO (astropy 8.0.3 defeillant ici, cf. fiche §5.8) ──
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
        return (d0 + timedelta(days=i)).strftime("%d/%m/%y")
    return " ; ".join(f"{dstr(a)} → {dstr(b)} ({b - a + 1} j)" for a, b in wl) or "aucune (≥ 7 j)"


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

# ── Jointure Table 1 : mouvements propres reels des 28 ──────────────────────
main = pd.read_csv(MAIN, encoding="utf-8-sig")
j = ydf.merge(main[["nom", "pm_ra_mas_an", "e_pm_ra", "pm_dec_mas_an", "e_pm_dec",
                    "pm_total_mas_an", "pm_signif_sigma", "source_pm", "note",
                    "mouvement_confirme"]],
              left_on="nom_catwise", right_on="nom", how="left", validate="1:1")
assert j["pm_total_mas_an"].notna().all(), "des W2-only sans mesure PM dans Table 1"
assert (j["faible_mouvement"].eq("oui") == (j["note"] == 2)).all(), \
    "discordance faible_mouvement / note=2"
ydf = j.drop(columns=["nom"])
ydf["mouvement_confirme"] = ydf["mouvement_confirme"].astype(bool)
n_conf, n_faible = int(ydf["mouvement_confirme"].sum()), int((~ydf["mouvement_confirme"]).sum())
assert (n_conf, n_faible) == (21, 7), (n_conf, n_faible)
assert (ydf.loc[ydf["mouvement_confirme"], "pm_signif_sigma"] >= 3).all()
assert (ydf.loc[~ydf["mouvement_confirme"], "pm_signif_sigma"] < 3).all()

# ── Score (corrige) : mouvement CONFIRME (0,35) + couleur (0,35) + W2 (0,30) ──
ydf["couleur_lim"] = pd.to_numeric(
    ydf["couleur_W1_W2_limite_mag"].astype(str).str.strip().str.lstrip(">"),
    errors="coerce")
ydf["score_priorite"] = (0.35 * ydf["mouvement_confirme"].astype(float)
                         + 0.35 * ydf["couleur_lim"].rank(pct=True)
                         + 0.30 * (1 - ydf["W2_mag"].rank(pct=True)))
ydf = ydf.sort_values("score_priorite", ascending=False).reset_index(drop=True)
ydf.insert(0, "rang", np.arange(1, len(ydf) + 1))

# ── Strategie alignee sur les Cycles ─────────────────────────────────────────
W_ddt_sorted = [W_ddt[j] for j in ydf.index]  # ydf reindexe : ordre = tri par score
W_c7_sorted = [W_c7[j] for j in ydf.index]


def strategie(r):
    mu, sig = r["pm_total_mas_an"], r["pm_signif_sigma"]
    if r["mouvement_confirme"] and r["rang"] <= 3:
        return (f"Voie A (mouvement confirmé ≥ 3σ : µ = {mu:.0f} mas/an, "
                f"{sig:.1f}σ) : NIRSpec G395H/F290LP direct au GO Cycle 7 ; "
                "cible DDT 2027 possible (≤ 15 h)")
    if r["mouvement_confirme"]:
        return (f"Voie A (mouvement confirmé ≥ 3σ : µ = {mu:.0f} mas/an, "
                f"{sig:.1f}σ) : NIRSpec G395H/F290LP direct au GO Cycle 7 "
                "(dépôt ~oct. 2027)")
    return (f"Voie B (mouvement faible : µ = {mu:.0f} mas/an à {sig:.1f}σ < 3σ) : "
            "NIRCam F444W 2 époques d'abord (confirmer mouvement et parallaxe, "
            "écarter quasars et galaxies rouges), puis NIRSpec si confirmée")


ydf["strategie_cycle"] = [strategie(r) for _, r in ydf.iterrows()]

cols = ["rang", "nom_catwise", "ra_deg", "dec_deg", "lat_ecl_deg", "W2_mag",
        "couleur_W1_W2_limite_mag", "faible_mouvement", "pm_ra_mas_an", "e_pm_ra",
        "pm_dec_mas_an", "e_pm_dec", "pm_total_mas_an", "pm_signif_sigma",
        "source_pm", "mouvement_confirme",
        "fenetres_ddt_2027", "jours_ddt_2027",
        "fenetres_go_cycle7", "jours_go_cycle7", "score_priorite", "strategie_cycle"]
ydf[cols].to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"CSV : {OUTCSV} ({len(ydf)} lignes)")
print(f"Mouvement confirme (>= 3 sigma) : {n_conf}/28 ; faible (< 3 sigma) : {n_faible}/28")
print(f"Plage PM des 21 confirmees : "
      f"{ydf.loc[ydf.mouvement_confirme, 'pm_total_mas_an'].min():.0f}-"
      f"{ydf.loc[ydf.mouvement_confirme, 'pm_total_mas_an'].max():.0f} mas/an ; "
      f"des 7 faibles : {ydf.loc[~ydf.mouvement_confirme, 'pm_total_mas_an'].min():.0f}-"
      f"{ydf.loc[~ydf.mouvement_confirme, 'pm_total_mas_an'].max():.0f} mas/an")
print(f"Sans fenetre Cycle 7 >= 7 j : {(ydf['jours_go_cycle7'] == 0).sum()}")
print(f"Sans fenetre DDT 2027 >= 7 j : {(ydf['jours_ddt_2027'] == 0).sum()}")
print("Top 5 :")
for _, r in ydf.head(5).iterrows():
    print(f"  #{int(r.rang):2d} {r.nom_catwise:<22} W2={r.W2_mag:5.2f}"
          f"  mu={r.pm_total_mas_an:6.1f} mas/an ({r.pm_signif_sigma:5.2f} sigma)"
          f"  C7={r.jours_go_cycle7:3d} j  score={r.score_priorite:.3f}")
print(f"Budget indicatif deux voies : A = 21 x 2,5 h = {21 * 2.5:.1f} h ; "
      f"B = 7 x 2 x 0,6 h = {7 * 2 * 0.6:.1f} h ; C = <= 4 x 2,5 h = {4 * 2.5:.1f} h ; "
      f"D (option) = 3 x 1,2 h = {3 * 1.2:.1f} h")

# ── Figure 11 v2 — Gantt 2 panneaux : DDT 2027 vs GO Cycle 7 ─────────────────
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 7.2), sharey=True,
                               constrained_layout=True)

for ax, W_, d0, titre in [(ax1, W_ddt_sorted, D_DDT,
                           "DDT 2027 (à tout moment, ≤ 15 h)"),
                          (ax2, W_c7_sorted, D_C7,
                           "GO Cycle 7 (juillet 2028 – juin 2029)")]:
    for i, (r, wl) in enumerate(zip(ydf.itertuples(), W_)):
        color = C_ORANGE if r.mouvement_confirme else G300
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
fig.legend(handles=[Patch(color=C_ORANGE,
                           label="Mouvement confirmé ≥ 3σ (21/28) — voie A : spectroscopie directe"),
                    Patch(color=G300,
                          label="Mouvement faible < 3σ (7/28) — voie B : imagerie à deux époques d'abord")],
           loc="outside lower center", ncol=1, fontsize=9)
fig.suptitle("Candidates Y détectées W2-only — plan de suivi JWST aligné sur les Cycles",
             fontsize=14, fontweight="bold", x=0.02, ha="left")
fig.savefig(OUTPNG, dpi=200, facecolor="white")
plt.close(fig)
print(f"Figure : {OUTPNG} ({os.path.getsize(OUTPNG) / 1024:.0f} Ko)")
