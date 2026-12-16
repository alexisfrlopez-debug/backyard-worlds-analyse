#!/usr/bin/env python3
"""Tour 9 — Recoupement Gaia DR4 des candidates Gaia-detectees.

Repond a la suggestion n°1 de l'evaluation externe du 14/12/2026 :
« Refaites le croisement avec Gaia DR4, maintenant. »

DR4 (66 mois, publie le 2 decembre 2026) est interroge via TAP
(gea.esac.esa.int, gaiadr4.gaia_source). Les 177 candidates dotees d'une
photometrie Gaia dans la table de Schneider et al. 2026 sont requetees par
cônes OR (positions propagees a l'epoch de reference 2016.0 avec les PM de la
Table 1), puis appariees au plus proche voisin dans 2" avec controle |dG|.

Sorties :
  download/donnees/byw_gaia_dr4_parallaxes.csv   (table complete)
  data/gaia_dr4_2026.json                        (statistiques / intervals)
  download/graphiques/12b_gaia_dr4.png           (DR4 vs DR3, deux regimes)
"""
import io
import json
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
CSV_DR3 = f"{ROOT}/download/donnees/byw_gaia_dr3_parallaxes.csv"
CSV_ANC = f"{ROOT}/download/donnees/byw_parallaxes_classement_spt.csv"
OUTCSV = f"{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv"
OUTJSON = f"{ROOT}/data/gaia_dr4_2026.json"
OUTPNG = f"{ROOT}/download/graphiques/12b_gaia_dr4.png"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"

EPOCH_CAT = 2015.40          # epoch CatWISE des positions de la Table 1
EPOCH_DR4 = 2016.0           # epoch de reference Gaia DR4
RADIUS_DEG = 0.00056         # 2"
CHUNK = 20
SEED = 20261215
RNG = np.random.default_rng(SEED)

C_BLUE, C_ORANGE = "#0077BB", "#EE7733"
G700, G500, G400 = "#374151", "#6B7280", "#9CA3AF"

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans"], "axes.unicode_minus": False,
    "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": "#D1D5DB", "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.labelsize": 9.5, "ytick.labelsize": 9.5,
    "axes.labelsize": 10.5, "axes.titlesize": 12.5,
    "axes.titleweight": "bold", "axes.titlepad": 10,
    "legend.frameon": False, "legend.fontsize": 9,
    "figure.dpi": 200, "savefig.dpi": 200,
    "savefig.facecolor": "#FFFFFF", "savefig.pad_inches": 0.3,
})


def tap_query(adql, tries=4):
    data = urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
        "QUERY": adql}).encode()
    last = None
    for k in range(tries):
        try:
            with urllib.request.urlopen(TAP, data=data, timeout=180) as r:
                return pd.read_csv(io.BytesIO(r.read()))
        except Exception as exc:          # noqa: BLE001
            last = exc
            time.sleep(3 * (k + 1))
    raise RuntimeError(f"TAP failed after {tries} tries: {last}")


df = pd.read_csv(CSV_MAIN, encoding="utf-8-sig")
gaia = df[df["G_gaia"].notna()].copy().reset_index(drop=True)
print(f"Candidates avec photometrie Gaia (Table 1) : {len(gaia)}")

# positions propagees a 2016.0
dt = EPOCH_DR4 - EPOCH_CAT
ra0 = gaia["ra_deg"].to_numpy()
dec0 = gaia["dec_deg"].to_numpy()
pmra = gaia["pm_ra_mas_an"].to_numpy()
pmdec = gaia["pm_dec_mas_an"].to_numpy()
cosd = np.cos(np.deg2rad(dec0))
gaia["ra_2016"] = ra0 + pmra * dt / 3.6e6 / cosd
gaia["dec_2016"] = dec0 + pmdec * dt / 3.6e6

sel = ("source_id,ra,dec,parallax,parallax_error,parallax_over_error,"
       "pmra,pmdec,phot_g_mean_mag,ruwe,unreliable_astrometry,"
       "tentative_parallax_bias,astrometric_params,distance_gspphot,"
       "mh,logg,teff,ref_epoch,ra_error,dec_error")

parts = []
t0 = time.time()
for i in range(0, len(gaia), CHUNK):
    sub = gaia.iloc[i:i + CHUNK]
    cones = " OR ".join(
        f"1=CONTAINS(POINT('ICRS',ra,dec),"
        f"CIRCLE('ICRS',{r.ra_2016:.5f},{r.dec_2016:.5f},{RADIUS_DEG}))"
        for r in sub.itertuples())
    q = f"SELECT TOP 80 {sel} FROM gaiadr4.gaia_source WHERE {cones}"
    out = tap_query(q)
    out["i0"] = i
    parts.append(out)
    print(f"  chunk {i:3d}-{i+len(sub)-1:3d} : {len(out):3d} sources")
    time.sleep(0.4)
res = pd.concat(parts, ignore_index=True)
print(f"Gaia DR4 : {len(res)} lignes en {time.time()-t0:.0f} s")

rows = []
for i, r in enumerate(gaia.itertuples()):
    cand = res[(res["i0"] <= i) & (i < res["i0"] + CHUNK)].copy()
    cand["d2"] = ((cand["ra"] - r.ra_2016) ** 2 * (np.cos(np.deg2rad(r.dec_2016)) ** 2)
                 + (cand["dec"] - r.dec_2016) ** 2)
    if cand.empty:
        rows.append({"gaia_source_id": np.nan})
        continue
    b = cand.nsmallest(1, "d2").iloc[0]
    sep = 3600 * np.sqrt(b["d2"])
    if sep > 2.0:
        rows.append({"gaia_source_id": np.nan})
        continue
    rows.append({
        "gaia_source_id": b["source_id"],
        "sep_arcsec": sep,
        "parallax_mas": b["parallax"],
        "e_parallax_mas": b["parallax_error"],
        "parallax_over_error": b["parallax_over_error"],
        "parallax_bias_mas": b["tentative_parallax_bias"],
        "gaia_pmra_mas_an": b["pmra"],
        "gaia_pmdec_mas_an": b["pmdec"],
        "gaia_G_mag": b["phot_g_mean_mag"],
        "ruwe": b["ruwe"],
        "unreliable_astrometry": bool(b["unreliable_astrometry"]),
        "astrometric_params": int(b["astrometric_params"]),
        "distance_gspphot_pc": b["distance_gspphot"],
        "mh_gaia": b["mh"],
        "logg_gaia": b["logg"],
        "teff_gaia": b["teff"],
        "ref_epoch": b["ref_epoch"],
    })

g = pd.concat([gaia, pd.DataFrame(rows)], axis=1)
g["sep_arcsec"] = pd.to_numeric(g["sep_arcsec"], errors="coerce")
n_nomatch = int(g["sep_arcsec"].isna().sum())
print(f"Sans contrepartie DR4 dans 2\" : {n_nomatch}")
g = g[g["sep_arcsec"].notna()].copy()
g["delta_G_mag"] = g["gaia_G_mag"] - g["G_gaia"]
g["appariement_suspect"] = g["delta_G_mag"].abs() > 0.3
print(f"Appariements douteux (|dG| > 0,3) : {int(g['appariement_suspect'].sum())}")

# parallaxe corrigee du biais tentatif (colonne DR4)
g["parallax_corr_mas"] = g["parallax_mas"] - g["parallax_bias_mas"].fillna(0.0)
g["snr_parallax"] = g["parallax_corr_mas"] / g["e_parallax_mas"]
g["parallax_3sigma"] = g["snr_parallax"] >= 3
g["parallax_5sigma"] = g["snr_parallax"] >= 5
g["dist_gaia_pc"] = np.where(g["parallax_corr_mas"] > 0,
                             1000.0 / g["parallax_corr_mas"], np.nan)
g["e_dist_gaia_pc"] = (g["dist_gaia_pc"] * g["e_parallax_mas"]
                       / g["parallax_corr_mas"])
g["rapport_dist_phot_gaia"] = g["dist_est_pc"] / g["dist_gaia_pc"]
g["M_G"] = g["G_gaia"] - 5 * (np.log10(g["dist_gaia_pc"]) - 1)
g["e_M_G"] = 5 / np.log(10) * (g["e_parallax_mas"] / g["parallax_corr_mas"])
g["vtan_gaia_km_s"] = 4.74 * np.hypot(g["gaia_pmra_mas_an"], g["gaia_pmdec_mas_an"]) \
    * g["dist_gaia_pc"] / 1000.0
g["delta_parallax_vs_dr3"] = np.nan

# comparaison avec DR3
dr3 = pd.read_csv(CSV_DR3, encoding="utf-8-sig")
dr3_map = dr3.set_index("nom")["parallax_mas"]
g["parallax_dr3_mas"] = g["nom"].map(dr3_map)
g["delta_parallax_vs_dr3"] = g["parallax_corr_mas"] - g["parallax_dr3_mas"]
g["rapport_dist_phot_dr3"] = g["nom"].map(dr3.set_index("nom")["rapport_dist_phot_gaia"])

ok = g[g["parallax_3sigma"] & (~g["appariement_suspect"])].copy()
faible = g[~g["parallax_3sigma"]].copy()
print(f"Parallaxes DR4 ≥ 3σ : {len(ok)} / {len(g)} appariements "
      f"({len(faible)} sous 3σ)")
print(f"RUWE median : {ok['ruwe'].median():.2f} "
      f"(RUWE > 1,4 : {int((ok['ruwe'] > 1.4).sum())})")
print(f"Astrometrie non fiable : {int(ok['unreliable_astrometry'].sum())} / {len(ok)}")

near = ok[ok["dist_gaia_pc"] <= 120]
far = ok[ok["dist_gaia_pc"] > 120]


def boot_median(x, n=10_000):
    x = np.asarray(x, dtype=float)
    draws = np.median(RNG.choice(x, size=(n, len(x)), replace=True), axis=1)
    return (float(np.median(x)), float(np.percentile(draws, 16)),
            float(np.percentile(draws, 84)))


r_near = boot_median(near["rapport_dist_phot_gaia"]) if len(near) else (np.nan,) * 3
r_far = boot_median(far["rapport_dist_phot_gaia"]) if len(far) else (np.nan,) * 3
print(f"Proches (≤120 pc) : n={len(near)} rapport median {r_near[0]:.2f} "
      f"[{r_near[1]:.2f}-{r_near[2]:.2f}]")
print(f"Lointains (>120 pc) : n={len(far)} rapport median {r_far[0]:.2f} "
      f"[{r_far[1]:.2f}-{r_far[2]:.2f}]")

# les 22 ancrages DR3 : que deviennent-ils en DR4 ?
anc = pd.read_csv(CSV_ANC, encoding="utf-8-sig")
anc_names = set(anc["nom"])
sub22 = ok[ok["nom"].isin(anc_names)].copy()
print(f"Ancrages DR3 retrouves en DR4 ≥ 3σ : {len(sub22)}/22")

cols = ["nom", "ra_deg", "dec_deg", "type_spectral", "spt_num", "G_gaia",
        "gaia_source_id", "sep_arcsec", "delta_G_mag", "appariement_suspect",
        "parallax_mas", "parallax_bias_mas", "parallax_corr_mas",
        "e_parallax_mas", "parallax_over_error", "snr_parallax",
        "parallax_3sigma", "parallax_5sigma",
        "dist_gaia_pc", "e_dist_gaia_pc", "dist_est_pc",
        "rapport_dist_phot_gaia", "M_G", "e_M_G",
        "gaia_pmra_mas_an", "gaia_pmdec_mas_an", "pm_total_mas_an",
        "vtan_gaia_km_s", "ruwe", "unreliable_astrometry",
        "astrometric_params", "distance_gspphot_pc", "mh_gaia",
        "parallax_dr3_mas", "delta_parallax_vs_dr3", "rapport_dist_phot_dr3"]
out = g[cols].sort_values("snr_parallax", ascending=False)
out.to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"CSV : {OUTCSV}")

# --- resume JSON ---------------------------------------------------------
stats = {
    "n_candidates_gaia": int(len(gaia)),
    "n_apparies": int(len(g)),
    "n_sans_contrepartie": n_nomatch,
    "n_appariements_suspects": int(g["appariement_suspect"].sum()),
    "n_3sigma": int(len(ok)),
    "n_5sigma": int(g["parallax_5sigma"].sum()),
    "n_sous_3sigma": int(len(faible)),
    "ruwe_median": float(ok["ruwe"].median()),
    "n_ruwe_sup_1_4": int((ok["ruwe"] > 1.4).sum()),
    "n_unreliable_astrometry": int(ok["unreliable_astrometry"].sum()),
    "n_vtan_sup_100": int((ok["vtan_gaia_km_s"] > 100).sum()),
    "proches": {"n": int(len(near)),
                "rapport_med": r_near[0], "p16": r_near[1], "p84": r_near[2]},
    "lointains": {"n": int(len(far)),
                  "rapport_med": r_far[0], "p16": r_far[1], "p84": r_far[2]},
    "ancrages_dr3_retrouves": int(len(sub22)),
    "n_ancrages_dr3": int(len(anc)),
    "delta_parallax_median_mas": float(ok["delta_parallax_vs_dr3"].median()),
    "graine": SEED,
    "epoch_catalogue": EPOCH_CAT,
    "epoch_dr4": EPOCH_DR4,
}
with open(OUTJSON, "w", encoding="utf-8") as fh:
    json.dump(stats, fh, indent=2, ensure_ascii=False)
print(f"JSON : {OUTJSON}")

# --- figure --------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.9, 4.7), constrained_layout=True)
ax1.errorbar(ok["parallax_dr3_mas"], ok["parallax_corr_mas"],
             yerr=ok["e_parallax_mas"], fmt="o", ms=4.5, alpha=0.75,
             color=C_BLUE, ecolor=G400, elinewidth=0.6, capsize=0, zorder=3)
lo = min(ok["parallax_dr3_mas"].min(), ok["parallax_corr_mas"].min())
hi = max(ok["parallax_dr3_mas"].max(), ok["parallax_corr_mas"].max()) * 1.05
ax1.plot([lo, hi], [lo, hi], color=G700, lw=1.0, label="identité")
ax1.set_xlabel("Parallaxe Gaia DR3 (mas)")
ax1.set_ylabel("Parallaxe Gaia DR4 (mas, biais soustrait)")
ax1.set_title(f"{len(ok)} parallaxes ≥ 3σ en DR4", loc="left")
ax1.legend(loc="upper left")
ax1.grid(True, alpha=0.10, color=G400); ax1.set_axisbelow(True)

ax2.scatter(ok["dist_gaia_pc"], ok["rapport_dist_phot_gaia"], s=26,
            alpha=0.8, color=C_BLUE, edgecolor="white", linewidth=0.3, zorder=3)
if len(faible):
    ax2.scatter(faible["dist_gaia_pc"], faible["rapport_dist_phot_gaia"], s=26,
                facecolor="none", edgecolor=G400, linewidth=1.0, zorder=3)
ax2.axhline(1.0, color=G700, lw=1.1)
ax2.axhline(r_near[0], color=C_ORANGE, lw=1.0, ls="--",
            label=f"médiane proche {r_near[0]:.2f}")
if len(far):
    ax2.axhline(r_far[0], color=C_ORANGE, lw=1.0, ls=":",
                label=f"médiane lointaine {r_far[0]:.2f}")
ax2.axvline(120, color=G500, lw=0.8, ls=":")
ax2.set_xlim(0, max(160, ok["dist_gaia_pc"].max()*1.05))
ax2.set_ylim(0, 2.2)
ax2.set_xlabel("Distance parallactique DR4 (pc)")
ax2.set_ylabel("Rapport d phot. / d Gaia")
ax2.set_title(f"Deux régimes (DR4) : n={len(near)} / {len(far)}", loc="left")
ax2.legend(loc="upper right")
ax2.grid(True, alpha=0.10, color=G400); ax2.set_axisbelow(True)
fig.suptitle("Gaia DR4 (66 mois) contre les distances photométriques du catalogue",
             fontsize=13.5, fontweight="bold", x=0.02, ha="left")
fig.savefig(OUTPNG, dpi=200, facecolor="white")
plt.close(fig)
print(f"Figure : {OUTPNG} ({os.path.getsize(OUTPNG)/1024:.0f} Ko)")
