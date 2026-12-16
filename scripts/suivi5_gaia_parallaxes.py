#!/usr/bin/env python3
"""Autre jeu de donnees (fiche, 3e session) — Recoupement Gaia DR3.

La table de Schneider et al. 2026 ne conserve de Gaia DR3 que la photometrie
(G, BP, RP pour 177 objets). L'archive Gaia (gea.esac.esa.int, TAP) est
joignable depuis la sandbox (contrairement a VizieR/IRSA) : on recupere pour
ces 177 candidates les parametres astrometriques DR3 — parallaxe, mouvement
proprio, RUWE — puis on compare les distances parallactiques reelles aux
distances photometriques du catalogue.

Sorties :
  download/donnees/byw_gaia_dr3_parallaxes.csv
  download/graphiques/12_gaia_parallaxes.png
"""
import io
import os
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "/home/z/my-project"
CSV_MAIN = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
OUTCSV = f"{ROOT}/download/donnees/byw_gaia_dr3_parallaxes.csv"
OUTPNG = f"{ROOT}/download/graphiques/12_gaia_parallaxes.png"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"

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
    "legend.frameon": False, "legend.fontsize": 9,
    "figure.dpi": 200, "savefig.dpi": 200,
    "savefig.facecolor": "#FFFFFF", "savefig.pad_inches": 0.3,
})

RADIUS_DEG = 0.00056        # ~2" : arrondi de designation + marge appariement papier


def tap_query(adql):
    data = urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
        "QUERY": adql}).encode()
    with urllib.request.urlopen(TAP, data=data, timeout=60) as r:
        return pd.read_csv(io.BytesIO(r.read()))


df = pd.read_csv(CSV_MAIN, encoding="utf-8-sig")
gaia = df[df["G_gaia"].notna()].copy().reset_index(drop=True)
print(f"Candidates avec photometrie Gaia dans la table : {len(gaia)}")

# ── Requetes en chunks (OR de cones de 1,5") ────────────────────────────────
sel = ("source_id, ra, dec, parallax, parallax_error, pmra, pmdec, "
       "phot_g_mean_mag, ruwe")
parts = []
CHUNK = 20
t0 = time.time()
for i in range(0, len(gaia), CHUNK):
    sub = gaia.iloc[i:i + CHUNK]
    cones = " OR ".join(
        f"1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{r.ra_deg:.5f},{r.dec_deg:.5f},{RADIUS_DEG}))"
        for r in sub.itertuples())
    q = (f"SELECT TOP 100 {sel} FROM gaiadr3.gaia_source WHERE {cones}")
    out = tap_query(q)
    out["i0"] = i
    parts.append(out)
    time.sleep(0.3)
res = pd.concat(parts, ignore_index=True)
print(f"Gaia : {len(res)} lignes en {time.time() - t0:.0f} s")

# ── Appariement par plus proche voisin dans le chunk ────────────────────────
rows = []
for i, r in enumerate(gaia.itertuples()):
    cand = res[(res["i0"] <= i) & (i < res["i0"] + CHUNK)].copy()
    cand["d2"] = ((cand["ra"] - r.ra_deg) ** 2 + (cand["dec"] - r.dec_deg) ** 2)
    if cand.empty:
        rows.append({"gaia_source_id": np.nan})   # aucune contrepartie dans 2"
        continue
    b = cand.nsmallest(1, "d2").iloc[0]
    sep = 3600 * np.sqrt(b["d2"])
    if sep > 2.0:                                   # match d'un cone voisin, pas le notre
        rows.append({"gaia_source_id": np.nan})
        continue
    rows.append({
        "gaia_source_id": b["source_id"],
        "sep_arcsec": 3600 * np.sqrt(b["d2"]),
        "parallax_mas": b["parallax"],
        "e_parallax_mas": b["parallax_error"],
        "gaia_pmra_mas_an": b["pmra"],
        "gaia_pmdec_mas_an": b["pmdec"],
        "gaia_G_mag": b["phot_g_mean_mag"],
        "ruwe": b["ruwe"],
    })
g = pd.concat([gaia, pd.DataFrame(rows)], axis=1)
g["sep_arcsec"] = pd.to_numeric(g["sep_arcsec"], errors="coerce")
non_apparies = g["sep_arcsec"].isna().sum()
print(f"Sans contrepartie Gaia dans 2 arcsec : {non_apparies}")
g = g[g["sep_arcsec"].notna()].copy()
g["delta_G_mag"] = g["gaia_G_mag"] - g["G_gaia"]
assert (g["sep_arcsec"] < 2.1).all(), "appariement trop lache"
bad = g[g["delta_G_mag"].abs() > 0.3]
print(f"Appariements douteux (|dG| > 0,3) : {len(bad)}")
g["appariement_suspect"] = g["delta_G_mag"].abs() > 0.3

# ── Distances parallactiques vs photometriques ───────────────────────────────
g_pos = g[(g["parallax_mas"] > 0) & (~g["appariement_suspect"])].copy()
g_pos["parallax_3sigma"] = (g_pos["parallax_mas"] / g_pos["e_parallax_mas"]) >= 3
g_pos["dist_gaia_pc"] = 1000.0 / g_pos["parallax_mas"]
g_pos["e_dist_gaia_pc"] = (g_pos["dist_gaia_pc"] * g_pos["e_parallax_mas"]
                           / g_pos["parallax_mas"])
g_pos["rapport_dist_phot_gaia"] = g_pos["dist_est_pc"] / g_pos["dist_gaia_pc"]
g_pos["vtan_gaia_km_s"] = 4.74 * np.hypot(g_pos["gaia_pmra_mas_an"],
                                          g_pos["gaia_pmdec_mas_an"]) \
    * g_pos["dist_gaia_pc"] / 1000.0
ok = g_pos[g_pos["parallax_3sigma"]].copy()
faible = g_pos[~g_pos["parallax_3sigma"]].copy()

print(f"Parallaxes positives : {len(g_pos)} ; significatives (≥ 3σ) : {len(ok)}")
loin = ok[ok["dist_gaia_pc"] > 120]
proche = ok[ok["dist_gaia_pc"] <= 120]
print(f"RUWE median : {ok['ruwe'].median():.2f} (RUWE > 1,4 : {(ok['ruwe'] > 1.4).sum()})")
print(f"Rapport dist phot / dist Gaia (≥ 3σ) : mediane {ok['rapport_dist_phot_gaia'].median():.2f} ; "
      f"proches (≤ 120 pc) {proche['rapport_dist_phot_gaia'].median():.2f} ; "
      f"lointaines (> 120 pc) {loin['rapport_dist_phot_gaia'].median():.2f}")
d = (ok["dist_est_pc"] - ok["dist_gaia_pc"]) / ok["dist_gaia_pc"] * 100
print(f"Ecart relatif median : {d.abs().median():.0f} % (|e| < 30 % : {(d.abs() < 30).sum()}/{len(ok)})")
print(f"Cinematique rapide (v_tan Gaia > 100 km/s) : {(ok['vtan_gaia_km_s'] > 100).sum()}")
top_v = ok.nlargest(3, "vtan_gaia_km_s")
for _, r in top_v.iterrows():
    print(f"  v_tan (Gaia) {r['vtan_gaia_km_s']:.0f} km/s : {r['nom']} "
          f"({r['type_spectral']}, d_Gaia={r['dist_gaia_pc']:.0f} pc, "
          f"ruwe={r['ruwe']:.2f})")

cols = ["nom", "ra_deg", "dec_deg", "type_spectral", "G_gaia",
        "gaia_source_id", "sep_arcsec", "delta_G_mag", "appariement_suspect",
        "parallax_mas", "e_parallax_mas", "parallax_3sigma",
        "dist_gaia_pc", "e_dist_gaia_pc",
        "dist_est_pc", "rapport_dist_phot_gaia",
        "gaia_pmra_mas_an", "gaia_pmdec_mas_an", "pm_total_mas_an",
        "source_pm", "vtan_gaia_km_s", "ruwe"]
out = pd.concat([g_pos, ], ignore_index=False)
out[cols].to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"CSV : {OUTCSV} ({len(out)} lignes dont {len(ok)} à ≥ 3σ)")

# ── Figure 12 — distances Gaia vs photometriques ─────────────────────────────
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
print(f"Figure : {OUTPNG} ({os.path.getsize(OUTPNG) / 1024:.0f} Ko)")
