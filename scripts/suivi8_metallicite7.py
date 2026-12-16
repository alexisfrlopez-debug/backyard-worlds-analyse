#!/usr/bin/env python3
"""Suivi 8 — Extraire la file « métallicité » : les 7 candidates à parallaxe Gaia
significative (>= 3 sigma, appariement sain) et v_tan astrométrique > 100 km/s,
avec toutes leurs propriétés utiles pour un plan de spectroscopie au sol.

Sortie : download/donnees/byw_metallicite_7_candidates.csv
"""
import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
PLX = f"{ROOT}/download/donnees/byw_gaia_dr3_parallaxes.csv"
MAIN = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
OUT = f"{ROOT}/download/donnees/byw_metallicite_7_candidates.csv"

plx = pd.read_csv(PLX, encoding="utf-8-sig")
main = pd.read_csv(MAIN, encoding="utf-8-sig", usecols=[
    "nom", "ra_deg", "dec_deg", "J", "e_J", "W2", "W1", "H", "K",
    "type_spectral", "spt_num", "pm_ra_mas_an", "pm_dec_mas_an",
    "pm_total_mas_an", "couleur_J_K", "couleur_J_W2", "decouvreurs_noms",
    "dist_est_pc"])

sel = plx[(plx["parallax_3sigma"]) & (~plx["appariement_suspect"])
          & (plx["vtan_gaia_km_s"] > 100.0)].copy()
print(f"Candidates métallicité (v_tan Gaia > 100 km/s) : {len(sel)}")

m = sel.merge(main, on="nom", suffixes=("_plx", ""))
assert len(m) == len(sel) and m["J"].notna().all()
m["M_G"] = m["G_gaia"] - 5 * np.log10(m["dist_gaia_pc"] / 10.0)

# Positions prédites (PM Gaia J2016.0 -> époques utiles)
# d_ra = pm_ra * dt / 3.6e6 / cos(dec) en deg ; positions catalogue ≈ J2016 (±2")
for epoch in (2026.5, 2027.5, 2028.5):
    dt = epoch - 2016.0
    m[f"ra_deg_ep{str(epoch).replace('.', '_')}"] = (
        m["ra_deg_plx"] + m["gaia_pmra_mas_an"] * dt / 3.6e6
        / np.cos(np.radians(m["dec_deg_plx"])))
    m[f"dec_deg_ep{str(epoch).replace('.', '_')}"] = (
        m["dec_deg_plx"] + m["gaia_pmdec_mas_an"] * dt / 3.6e6)

cols = ["nom", "type_spectral_plx", "spt_num", "ra_deg", "dec_deg",
        "gaia_pmra_mas_an", "gaia_pmdec_mas_an",
        "ra_deg_ep2026_5", "dec_deg_ep2026_5",
        "ra_deg_ep2027_5", "dec_deg_ep2027_5",
        "ra_deg_ep2028_5", "dec_deg_ep2028_5",
        "dist_gaia_pc", "e_dist_gaia_pc", "parallax_mas", "e_parallax_mas",
        "dist_est_pc", "rapport_dist_phot_gaia",
        "vtan_gaia_km_s", "pm_total_mas_an_plx", "ruwe", "G_gaia", "M_G",
        "J", "e_J", "H", "K", "W1", "W2", "couleur_J_K", "couleur_J_W2",
        "decouvreurs_noms"]
m2 = m[cols].rename(columns={
    "pm_total_mas_an_plx": "pm_total_mas_an",
    "type_spectral_plx": "type_spectral",
    "G_gaia": "G_gaia"})
m2 = m2.sort_values("vtan_gaia_km_s", ascending=False)
m2.to_csv(OUT, index=False, encoding="utf-8-sig", float_format="%.6f")
print(f"CSV : {OUT} ({len(m2)} lignes)\n")

pd.set_option("display.width", 200)
for _, r in m2.iterrows():
    k = 'nan' if pd.isna(r.K) else f"{r.K:.2f}"
    print(f"{r.nom:<22} {str(r.type_spectral):<5} J={r.J:.2f} K={k} "
          f"W2={r.W2:.2f} J-K={r.couleur_J_K} d_Gaia={r.dist_gaia_pc:.0f} pc "
          f"v_tan={r.vtan_gaia_km_s:.0f} km/s dec={r.dec_deg:+.1f}° "
          f"rapport={r.rapport_dist_phot_gaia:.2f} ruwe={r.ruwe:.2f}")
print(f"\nJ médian : {m2['J'].median():.1f} ; plage {m2['J'].min():.1f}"
      f"–{m2['J'].max():.1f}")
print(f"Declinaisons : {m2['dec_deg'].min():+.1f}° à {m2['dec_deg'].max():+.1f}°")
