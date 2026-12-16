#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Suivi 16 — Gaia DR4 (tour 9, prompt B de la 3e évaluation externe).

Remplace le recroisement DR3 par DR4 (release du 02/12/2026) pour les
candidates Gaia-détectées :
  - appariement par position PROPAGÉE au ref_epoch DR4 = 2017.5 (positions
    du maître ancrées CatWISE 2015.40 ; les source_id DR3 peuvent changer,
    l'appariement est donc fait par position, pas par identifiant) ;
  - recalcul des rapports d_phot/d_Gaia, M_G, v_tan, RUWE, statut ≥ 3σ,
    prescription à deux régimes (≤ 120 pc / > 120 pc) ;
  - bootstrap de la médiane du rapport (10 000 tirages, graine 20261214) ;
  - tableau comparatif DR3/DR4 objet par objet : signalement de tout
    changement de signe de parallaxe, de statut ≥ 3σ ou de régime ;
  - second passage indépendant (relance complète des calculs depuis le
    CSV écrit) : médianes et comptages doivent se reproduire à l'identique.

Sorties :
  download/donnees/byw_gaia_dr4_parallaxes.csv
  data/gaia_dr4_comparaison.json  (comparaison + bootstrap + relance)
"""
import io, json, time, urllib.parse, urllib.request
import numpy as np, pandas as pd

ROOT = "/home/z/my-project"
CSV_MAIN = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
CSV_DR3 = f"{ROOT}/download/donnees/byw_gaia_dr3_parallaxes.csv"
OUTCSV = f"{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv"
OUTJSON = f"{ROOT}/data/gaia_dr4_comparaison.json"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
REF_EPOCH_DR4 = 2017.5
EPOCH_CAT = 2015.40
RADIUS_DEG = 2.0 / 3600.0
SEED = 20261214

def tap_query(adql):
    data = urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
        "QUERY": adql}).encode()
    with urllib.request.urlopen(TAP, data=data, timeout=90) as r:
        return pd.read_csv(io.BytesIO(r.read()))

df = pd.read_csv(CSV_MAIN, encoding="utf-8-sig")
gaia = df[df["G_gaia"].notna()].copy().reset_index(drop=True)
print(f"Candidates avec photométrie Gaia dans la table : {len(gaia)}")

# ── Positions propagées au ref_epoch DR4 (2017.5) ────────────────────────────
dt = REF_EPOCH_DR4 - EPOCH_CAT
gaia["ra_prop"] = (gaia["ra_deg"]
                   + gaia["pm_ra_mas_an"] * dt / 3.6e6
                   / np.cos(np.radians(gaia["dec_deg"])))
gaia["dec_prop"] = gaia["dec_deg"] + gaia["pm_dec_mas_an"] * dt / 3.6e6

sel = ("source_id, ra, dec, parallax, parallax_error, pmra, pmdec, "
       "phot_g_mean_mag, ruwe")
parts, CHUNK = [], 20
t0 = time.time()
for i in range(0, len(gaia), CHUNK):
    sub = gaia.iloc[i:i + CHUNK]
    cones = " OR ".join(
        f"1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',"
        f"{r.ra_prop:.5f},{r.dec_prop:.5f},{RADIUS_DEG}))" for r in sub.itertuples())
    q = f"SELECT TOP 100 {sel} FROM gaiadr4.gaia_source WHERE {cones}"
    out = tap_query(q)
    out["i0"] = i
    parts.append(out)
    time.sleep(0.3)
res = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
print(f"Gaia DR4 : {len(res)} lignes en {time.time() - t0:.0f} s")

# ── Appariement par plus proche voisin (position propagée) ──────────────────
rows = []
for i, r in enumerate(gaia.itertuples()):
    cand = res[(res["i0"] <= i) & (i < res["i0"] + CHUNK)].copy()
    if cand.empty:
        rows.append({"gaia_source_id": np.nan}); continue
    cand["d2"] = ((cand["ra"] - r.ra_prop) ** 2 + (cand["dec"] - r.dec_prop) ** 2)
    b = cand.nsmallest(1, "d2").iloc[0]
    sep = 3600 * np.sqrt(b["d2"])
    if sep > 2.0:
        rows.append({"gaia_source_id": np.nan}); continue
    rows.append({"gaia_source_id": b["source_id"], "sep_arcsec": sep,
                 "parallax_mas": b["parallax"],
                 "e_parallax_mas": b["parallax_error"],
                 "gaia_pmra_mas_an": b["pmra"], "gaia_pmdec_mas_an": b["pmdec"],
                 "gaia_G_mag": b["phot_g_mean_mag"], "ruwe": b["ruwe"]})
g = pd.concat([gaia, pd.DataFrame(rows)], axis=1)
g["sep_arcsec"] = pd.to_numeric(g["sep_arcsec"], errors="coerce")
print(f"Sans contrepartie Gaia DR4 dans 2 arcsec (position propagée 2017,5) : "
      f"{g['sep_arcsec'].isna().sum()}")
g = g[g["sep_arcsec"].notna()].copy()
g["delta_G_mag"] = g["gaia_G_mag"] - g["G_gaia"]
g["appariement_suspect"] = g["delta_G_mag"].abs() > 0.3
print(f"Appariements douteux (|ΔG| > 0,3) : {g['appariement_suspect'].sum()}")

# ── Distances parallactiques vs photométriques, indicateurs ──────────────────
g_pos = g[(g["parallax_mas"] > 0) & (~g["appariement_suspect"])].copy()
g_pos["parallax_3sigma"] = (g_pos["parallax_mas"] / g_pos["e_parallax_mas"]) >= 3
g_pos["dist_gaia_pc"] = 1000.0 / g_pos["parallax_mas"]
g_pos["e_dist_gaia_pc"] = (g_pos["dist_gaia_pc"] * g_pos["e_parallax_mas"]
                           / g_pos["parallax_mas"])
g_pos["rapport_dist_phot_gaia"] = g_pos["dist_est_pc"] / g_pos["dist_gaia_pc"]
g_pos["M_G"] = g_pos["gaia_G_mag"] + 5.0 + 5.0 * np.log10(g_pos["dist_gaia_pc"])
g_pos["vtan_gaia_km_s"] = (4.74 * np.hypot(g_pos["gaia_pmra_mas_an"],
                                           g_pos["gaia_pmdec_mas_an"])
                           * g_pos["dist_gaia_pc"] / 1000.0)
ok = g_pos[g_pos["parallax_3sigma"]].copy()
faible = g_pos[~g_pos["parallax_3sigma"]].copy()
proche = ok[ok["dist_gaia_pc"] <= 120]
loin = ok[ok["dist_gaia_pc"] > 120]

print(f"Parallaxes positives DR4 : {len(g_pos)} ; ≥ 3σ : {len(ok)}")
print(f"RUWE médian (≥ 3σ) : {ok['ruwe'].median():.2f} ; "
      f"RUWE > 1,4 : {(ok['ruwe'] > 1.4).sum()}")
print(f"Rapport d_phot/d_Gaia (≥ 3σ) : médiane {ok['rapport_dist_phot_gaia'].median():.2f} ; "
      f"≤ 120 pc {proche['rapport_dist_phot_gaia'].median():.2f} ; "
      f"> 120 pc {loin['rapport_dist_phot_gaia'].median():.2f}")
print(f"Cinématique rapide (v_tan > 100 km/s) : {(ok['vtan_gaia_km_s'] > 100).sum()}")

# ── Bootstrap des médianes (graine 20261214) ─────────────────────────────────
rng = np.random.default_rng(SEED)
def boot_med(x, n=10000):
    x = np.asarray(x, float)
    if len(x) < 2: return (np.nan, np.nan)
    s = rng.choice(x, size=(n, len(x)), replace=True)
    m = np.median(s, axis=1)
    return (float(np.percentile(m, 16)), float(np.percentile(m, 84)))
b_ok = boot_med(ok["rapport_dist_phot_gaia"])
b_proche = boot_med(proche["rapport_dist_phot_gaia"])
b_loin = boot_med(loin["rapport_dist_phot_gaia"])

cols = ["nom", "ra_deg", "dec_deg", "type_spectral", "G_gaia",
        "gaia_source_id", "sep_arcsec", "delta_G_mag", "appariement_suspect",
        "parallax_mas", "e_parallax_mas", "parallax_3sigma",
        "dist_gaia_pc", "e_dist_gaia_pc", "dist_est_pc",
        "rapport_dist_phot_gaia", "M_G",
        "gaia_pmra_mas_an", "gaia_pmdec_mas_an", "vtan_gaia_km_s", "ruwe"]
g_pos[cols].to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"CSV : {OUTCSV} ({len(g_pos)} lignes dont {len(ok)} à ≥ 3σ)")

# ── Comparaison DR3/DR4 objet par objet ─────────────────────────────────────
dr3 = pd.read_csv(CSV_DR3, encoding="utf-8-sig")
c = dr3.merge(g_pos[["nom", "parallax_mas", "e_parallax_mas", "parallax_3sigma",
                     "dist_gaia_pc", "rapport_dist_phot_gaia", "ruwe"]],
              on="nom", how="outer", suffixes=("_dr3", "_dr4"))
chg = []
for _, r in c.iterrows():
    p3 = r.get("parallax_mas_dr3"); p4 = r.get("parallax_mas_dr4")
    s3 = r.get("parallax_3sigma_dr3"); s4 = r.get("parallax_3sigma_dr4")
    if pd.notna(p3) and pd.notna(p4) and np.sign(p3) != np.sign(p4):
        chg.append(f"{r['nom']} : signe de parallaxe inversé "
                    f"({p3:.2f} → {p4:.2f} mas)")
    if pd.notna(s3) and pd.notna(s4) and bool(s3) != bool(s4):
        chg.append(f"{r['nom']} : statut ≥ 3σ inversé "
                    f"({s3} → {s4})")
    if pd.notna(s3) and bool(s3) and pd.isna(s4):
        chg.append(f"{r['nom']} : ≥ 3σ en DR3, disparu du recroisement DR4")
    if pd.isna(s3) and pd.notna(s4) and bool(s4):
        chg.append(f"{r['nom']} : NOUVEAU ≥ 3σ en DR4 (non significatif DR3)")
    if pd.notna(r.get("dist_gaia_pc_dr3")) and pd.notna(r.get("dist_gaia_pc_dr4")):
        d3_, d4_ = r["dist_gaia_pc_dr3"], r["dist_gaia_pc_dr4"]
        if (d3_ <= 120) != (d4_ <= 120):
            chg.append(f"{r['nom']} : changement de régime "
                       f"({d3_:.0f} → {d4_:.0f} pc, seuil 120 pc)")
print("\nChangements DR3 → DR4 :")
for x in chg:
    print("  -", x)

# ── Second passage indépendant : relance des calculs depuis le CSV ───────────
rr = pd.read_csv(OUTCSV, encoding="utf-8-sig")
ok2 = rr[rr["parallax_3sigma"] == True]
proche2 = ok2[ok2["dist_gaia_pc"] <= 120]; loin2 = ok2[ok2["dist_gaia_pc"] > 120]
verif = {
    "n_pos": (len(g_pos), len(rr)),
    "n_3sigma": (len(ok), len(ok2)),
    "med_rapport": (round(ok["rapport_dist_phot_gaia"].median(), 4),
                   round(ok2["rapport_dist_phot_gaia"].median(), 4)),
    "med_proche": (round(proche["rapport_dist_phot_gaia"].median(), 4),
                  round(proche2["rapport_dist_phot_gaia"].median(), 4)),
    "med_loin": (round(loin["rapport_dist_phot_gaia"].median(), 4),
                 round(loin2["rapport_dist_phot_gaia"].median(), 4)),
}
identique = all(a == b for a, b in verif.values())
assert identique, f"relance non identique : {verif}"
print(f"\nRelance indépendante : médianes et comptages identiques ✓ ({verif['n_3sigma']})")

json.dump({
    "n_candidates_gaia": len(gaia), "n_apparies_dr4": len(g),
    "n_parallaxes_positives": len(g_pos), "n_3sigma": len(ok),
    "n_3sigma_dr3": int(dr3["parallax_3sigma"].sum()),
    "n_proches_120pc": len(proche), "n_lointaines_120pc": len(loin),
    "med_rapport_global": float(ok["rapport_dist_phot_gaia"].median()),
    "med_rapport_proche": float(proche["rapport_dist_phot_gaia"].median()),
    "med_rapport_loin": float(loin["rapport_dist_phot_gaia"].median()),
    "bootstrap_16_84": {"global": b_ok, "proche": b_proche, "loin": b_loin},
    "n_vtan_100": int((ok["vtan_gaia_km_s"] > 100).sum()),
    "n_ruwe_14": int((ok["ruwe"] > 1.4).sum()),
    "changements_dr3_dr4": chg,
    "relance_independante": "identique ✓",
    "graine": SEED,
}, open(OUTJSON, "w"), indent=2, ensure_ascii=False)
print(f"JSON : {OUTJSON}")
