#!/usr/bin/env python3
"""Piste JWST (fiche §7.2) — Plan Cycle 7 CORRIGE tour 6 (inversion du flag).

CORRECTION MAJEURE (tour 6) : la version precedente intervertissait les deux
sous-echantillons. Les 28 candidates Y de Schneider et al. 2026 ont TOUTES un
mouvement propre mesure dans la Table 1 (150-1202 mas/an). La colonne
« faible_mouvement » distingue :
  - « non »  (21 cibles) : mouvement CONFIRME — pas de note 2 dans la
    Table 1 ; ces sources comptent parmi les 3 006 objets a mouvement
    confirme du catalogue. PM 224-1202 mas/an ; significativite f2
    recalculee a partir des valeurs arondies publiees : 2,1-9,0 sigma
    (12 sur 21 >= 3 sigma ; les 9 autres tombent sous 3 sigma uniquement
    par effet d'arondi — la note de l'article fait foi) ;
  - « oui »  (7 cibles)  : mouvement FAIBLE — note 2 de la Table 1
    (« significativite < 3 sigma ») ; PM 150-265 mas/an ; f2 1,0-2,1 sigma.
L'ancienne version l'interpretait a l'envers (« mvt_mesure = faible_mouvement ==
oui ») et recommandait l'imagerie de pre-selection pour les cibles les mieux
confirmees — et la spectroscopie directe pour les plus incertaines.

Strategie corrigee, deux voies :
  - Voie A (21 cibles, PM confirme) : NIRSpec G395H/F290LP DIRECTEMENT en GO
    Cycle 7 — le mouvement etant deja etabli, aucun criblage d'imagerie
    prealable n'est necessaire. Les 2 premieres de la file peuvent viser un
    DDT 2027 (<= 15 h).
  - Voie B (7 cibles, PM faible) : NIRCam F444W 2 epoques d'abord (mouvement +
    parallaxe, S/N eleve), puis NIRSpec G395H si Y confirmee.
Budget associe (cf. suivi10) : A = 21 x 2,5 h ; B = 7 x 2 x 0,6 h ;
C = suivi NIRSpec des B confirmees (~4 x 2,5 h) ; option D = MIRI des 3 plus
rouges (3 x 1,2 h) — total ferme ~71 h, ~75 h avec l'option.

Scores : plus aucune cible n'est creditée pour « mouvement non mesure »
(l'ancienne ponderation 0,35 x booleen inverse primait les cibles les MOINS
sures). Desormais :
  - voie A : 0,45 x rougeur (W1-W2) + 0,30 x luminosite W2 + 0,25 x
    significativite PM (classement dans la voie) ;
  - voie B : 0,40 x rougeur + 0,30 x luminosite + 0,30 x amplitude PM.

Etat des Cycles au 14/12/2026 (source STScI) :
  - Cycle 5 : observations en cours depuis le 01/07/2026 (jusqu'au 30/06/2027) ;
  - Cycle 6 : appel publie le 20/07/2026, propositions closes le 30/09/2026
    (echeance passee), selections mi-fin mars 2027,
    observations du 01/07/2027 au 30/06/2028 ;
  - Cycle 7 : aucune date officielle ; par analogie, appel ~juillet 2027,
    depot ~fin sept./oct. 2027, observations 01/07/2028-30/06/2029 ;
  - DDT : depot a tout moment, programmes « Time-Critical » typiquement < 15 h.

Autre correction tour 6 : les fenetres DDT/GO etaient calculees sur l'ordre
initial du CSV puis reindexees apres tri par score avec un index decale —
les barres de la figure 11 ne suivaient pas les cibles. Les fenetres sont
desormais reassociees via l'index d'origine (_orig).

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
LTCSV = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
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

# ── Mouvements propres reels (Table 1 via parse_mrt.py) ─────────────────────
lt = pd.read_csv(LTCsv := LTCSV, encoding="utf-8-sig")
ydf = ydf.merge(
    lt[["nom", "pm_ra_mas_an", "pm_dec_mas_an", "pm_total_mas_an",
        "pm_signif_sigma", "note"]],
    left_on="nom_catwise", right_on="nom", how="left", validate="one_to_one")
assert ydf["pm_total_mas_an"].notna().all(), "PM manquant pour une cible Y"

# Voie A = mouvement confirme (faible_mouvement = « non », pas de note 2) ;
# voie B = faible significativite (note 2 = « < 3 sigma », definition Table 1).
ydf["mouvement_confirme"] = ydf["faible_mouvement"].astype(str).str.strip().str.lower().eq("non")
ydf["note_pm"] = ydf["note"].fillna(0).astype(int)
# Coherence croisee 1 : le flag du CSV W2-only doit coincider avec la note 2
# de la Table 1 (la note fait foi : la f2 recalculee depuis les valeurs
# arondies peut tomber sous 3 pour quelques confirmes, effet d'arondi).
assert (ydf["mouvement_confirme"] == (ydf["note_pm"] != 2)).all(), \
    "incoherence flag faible_mouvement / note 2 de la Table 1"
# Coherence croisee 2 : toutes les note 2 sont bien < 3 sigma en f2 recalculee.
assert (ydf.loc[~ydf["mouvement_confirme"], "pm_signif_sigma"] < 3.0).all(), \
    "note 2 avec f2 >= 3 sigma"
ydf["voie"] = np.where(ydf["mouvement_confirme"], "A", "B")

ecl = SkyCoord(ra=ydf["ra_deg"].values * u.deg, dec=ydf["dec_deg"].values * u.deg
               ).transform_to(GeocentricTrueEcliptic())
ydf["lat_ecl_deg"] = ecl.lat.deg

# ── Ephemeride solaire USNO (astropy 8.0.3 defaillant ici, cf. fiche §5.8) ──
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

# Index d'origine : les fenetres W_* sont calculees sur l'ordre du CSV source ;
# elles doivent suivre les lignes lors du tri ci-dessous (bug figure 11, tour 6).
ydf["_orig"] = np.arange(len(ydf))

# ── Score deux voies (tour 6 : plus de bonus « mouvement non mesure ») ─────
ydf["couleur_lim"] = pd.to_numeric(
    ydf["couleur_W1_W2_limite_mag"].astype(str).str.strip().str.lstrip(">"),
    errors="coerce")
ydf["rang_W2"] = 1 - ydf["W2_mag"].rank(pct=True)          # plus brillant -> plus haut
maskA = ydf["voie"].eq("A")
maskB = ydf["voie"].eq("B")
# Voie A : valeur scientifique = rougeur + luminosite + significativite PM.
ydf.loc[maskA, "score_priorite"] = (
    0.45 * ydf.loc[maskA, "couleur_lim"].rank(pct=True)
    + 0.30 * ydf.loc[maskA, "rang_W2"].rank(pct=True)
    + 0.25 * ydf.loc[maskA, "pm_signif_sigma"].rank(pct=True))
# Voie B : chances de confirmation = rougeur + luminosite + amplitude PM.
ydf.loc[maskB, "score_priorite"] = (
    0.40 * ydf.loc[maskB, "couleur_lim"].rank(pct=True)
    + 0.30 * ydf.loc[maskB, "rang_W2"].rank(pct=True)
    + 0.30 * ydf.loc[maskB, "pm_total_mas_an"].rank(pct=True))

# Tri : voie A d'abord (rang 1-21), voie B ensuite (rang 22-28).
ydf = (ydf.sort_values(["mouvement_confirme", "score_priorite"],
                       ascending=[False, False], kind="mergesort")
       .reset_index(drop=True))
ydf.insert(0, "rang", np.arange(1, len(ydf) + 1))
ydf["rang_voie"] = ydf.groupby("voie").cumcount() + 1

# ── Strategie deux voies alignee sur les Cycles ─────────────────────────────
W_ddt_sorted = [W_ddt[j] for j in ydf["_orig"]]   # fenetres reassignees aux lignes
W_c7_sorted = [W_c7[j] for j in ydf["_orig"]]


def strategie(r):
    if r["voie"] == "A" and r["rang_voie"] <= 2:
        return ("Voie A (mouvement confirmé, Table 1) — DDT 2027 possible "
                "(≤ 15 h) : NIRSpec G395H/F290LP direct ; sinon GO Cycle 7 "
                "(dépôt ~oct. 2027)")
    if r["voie"] == "A":
        return ("Voie A (mouvement confirmé, Table 1) — GO Cycle 7 : NIRSpec "
                "G395H/F290LP directement, sans imagerie de pré-sélection")
    return ("Voie B (significativité < 3σ, note 2) — GO Cycle 7 : NIRCam F444W "
            "2 époques d'abord (mouvement + parallaxe), puis NIRSpec G395H si "
            "Y confirmée")


ydf["strategie_cycle"] = [strategie(r) for _, r in ydf.iterrows()]

cols = ["rang", "rang_voie", "voie", "nom_catwise", "ra_deg", "dec_deg",
        "lat_ecl_deg", "W2_mag", "couleur_W1_W2_limite_mag",
        "faible_mouvement", "mouvement_confirme", "note_pm",
        "pm_ra_mas_an", "pm_dec_mas_an", "pm_total_mas_an", "pm_signif_sigma",
        "fenetres_ddt_2027", "jours_ddt_2027",
        "fenetres_go_cycle7", "jours_go_cycle7", "score_priorite",
        "strategie_cycle"]
ydf[cols].to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"CSV : {OUTCSV} ({len(ydf)} lignes)")
mA = ydf["voie"].eq("A")   # recalculé après le tri (le masque pré-tri est périmé)
mB = ydf["voie"].eq("B")
nA3 = int((ydf.loc[mA, "pm_signif_sigma"] >= 3.0).sum())
print(f"Voie A (mouvement confirmé, note vide Table 1) : {int(mA.sum())}/28 — "
      f"f2 recalculée {ydf.loc[mA, 'pm_signif_sigma'].min():.1f}"
      f"-{ydf.loc[mA, 'pm_signif_sigma'].max():.1f} sigma (dont {nA3}/21 >= 3 sigma, "
      "les autres sous 3 sigma par effet d'arrondi) ; "
      f"PM {ydf.loc[mA, 'pm_total_mas_an'].min():.0f}"
      f"-{ydf.loc[mA, 'pm_total_mas_an'].max():.0f} mas/an")
print(f"Voie B (note 2, significativité < 3 sigma)      : {int(mB.sum())}/28 — "
      f"f2 {ydf.loc[mB, 'pm_signif_sigma'].min():.1f}"
      f"-{ydf.loc[mB, 'pm_signif_sigma'].max():.1f} sigma ; "
      f"PM {ydf.loc[mB, 'pm_total_mas_an'].min():.0f}"
      f"-{ydf.loc[mB, 'pm_total_mas_an'].max():.0f} mas/an")
print(f"Sans fenetre Cycle 7 >= 7 j : {(ydf['jours_go_cycle7'] == 0).sum()}")
print(f"Sans fenetre DDT 2027 >= 7 j : {(ydf['jours_ddt_2027'] == 0).sum()}")
print("Top 5 (voie A) :")
for _, r in ydf.head(5).iterrows():
    print(f"  #{int(r.rang):2d} {r.nom_catwise:<22} W2={r.W2_mag:5.2f}"
          f"  PM={r.pm_total_mas_an:6.1f} mas/an ({r.pm_signif_sigma:4.1f}σ)"
          f"  lat_ecl={r.lat_ecl_deg:+6.1f}  DDT27={r.jours_ddt_2027:3d} j"
          f"  C7={r.jours_go_cycle7:3d} j  score={r.score_priorite:.3f}")
print("Voie B (classement) :")
for _, r in ydf[ydf["voie"].eq("B")].iterrows():
    print(f"  #{int(r.rang):2d} {r.nom_catwise:<22} W2={r.W2_mag:5.2f}"
          f"  PM={r.pm_total_mas_an:6.1f} mas/an ({r.pm_signif_sigma:4.1f}σ)"
          f"  C7={r.jours_go_cycle7:3d} j  score={r.score_priorite:.3f}")

# ── Figure 11 v3 — Gantt 2 panneaux, couleurs = voies A/B ────────────────────
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 7.2), sharey=True,
                               constrained_layout=True)

for ax, W_, d0, titre in [(ax1, W_ddt_sorted, D_DDT,
                           "DDT 2027 (à tout moment, ≤ 15 h)"),
                          (ax2, W_c7_sorted, D_C7,
                           "GO Cycle 7 (juillet 2028 – juin 2029)")]:
    for i, (r, wl) in enumerate(zip(ydf.itertuples(), W_)):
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

# Séparatrice entre les voies A (haut) et B (bas) sur les deux panneaux.
nA = int(maskA.sum())
for ax in (ax1, ax2):
    ax.axhline(nA - 0.5, color=G500, linewidth=0.8, linestyle=(0, (4, 3)),
               zorder=2)

ax1.set_yticks(range(len(ydf)))
ax1.set_yticklabels([f"{r.nom_catwise}  (W2={r.W2_mag:.1f})" for r in ydf.itertuples()],
                    fontsize=9.5)
ax1.invert_yaxis()
fig.legend(handles=[
    Patch(color=C_BLUE, label="Voie A — mouvement confirmé, Table 1 (21 cibles) : "
                               "NIRSpec G395H direct"),
    Patch(color=C_ORANGE, label="Voie B — significativité < 3σ, note 2 (7 cibles) : "
                               "NIRCam F444W 2 époques d'abord"),
    Patch(facecolor="white", edgecolor=G500, linestyle=(0, (4, 3)),
          label="Séparation des voies")],
    loc="outside lower center", ncol=1, fontsize=9)
fig.suptitle("Candidates Y détectées W2-only — plan de suivi JWST Cycle 7 "
             "(2 voies, correction du tour 6)",
             fontsize=14, fontweight="bold", x=0.02, ha="left")
fig.savefig(OUTPNG, dpi=200, facecolor="white")
plt.close(fig)
print(f"Figure : {OUTPNG} ({os.path.getsize(OUTPNG) / 1024:.0f} Ko)")
