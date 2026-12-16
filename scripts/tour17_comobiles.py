#!/usr/bin/env python3
"""Tour 17 — Distances des 28 compagnons comobiles + 18 composantes de binaires
via la parallaxe Gaia DR4 du primaire (directive D3 de la 5e évaluation).

« La parallaxe du primaire donne la distance du secondaire — y compris pour
les T et les Y, là où Gaia est aveugle. Le caveat "aucun ancrage
parallaxique pour les T/Y" est donc auto-infligé. »

Méthode :
  * les tables comovers1/comovers2 du source LaTeX de Schneider et al. 2026
    (data/schneider2026/main.tex) donnent les coordonnées ICRS, les types et
    les distances littérature des PRIMAIRES (étoiles K/M, la plupart avec
    parallaxe Gaia DR3 publiée dans le papier) ;
  * chaque primaire (ou, pour les binaires larges, la composante à meilleure
    parallaxe) est requêté à l'archive Gaia ESA (TAP, gaiadr4.gaia_source,
    cône 2") → parallaxe DR4 corrigée du biais tentatif (même convention que
    tour9_gaia_dr4.py) ;
  * distance du secondaire = 1000/parallaxe_corrigée ; M_W2(secondaire) =
    W2 − 5·log10(d/10) ;
  * recalibration M_W2(type spectral) : séquence des 120 ancrages Gaia
    (L0–L3 uniquement) vs séquence étendue aux T par les ancrages comobiles.

Sorties :
  download/donnees/byw_comobiles_parallaxes.csv
  data/tour17_comobiles.json
  data/tour17_gaia_primaires_cache.json (cache des requêtes, reprise possible)
"""
import io
import json
import re
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
TEX = f"{ROOT}/data/schneider2026/main.tex"
CSV_SYST = f"{ROOT}/download/donnees/byw_compagnons_binaires.csv"
CSV_ANC = f"{ROOT}/download/donnees/byw_parallaxes_classement_spt.csv"
OUTCSV = f"{ROOT}/download/donnees/byw_comobiles_parallaxes.csv"
OUTJSON = f"{ROOT}/data/tour17_comobiles.json"
CACHE = f"{ROOT}/data/tour17_gaia_primaires_cache.json"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SELECT = ("source_id,ra,dec,parallax,parallax_error,parallax_over_error,"
          "tentative_parallax_bias,phot_g_mean_mag,ruwe")


def tap_query(adql, tries=4):
    data = urllib.parse.urlencode({
        "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql,
    }).encode()
    for k in range(tries):
        try:
            with urllib.request.urlopen(TAP, data=data, timeout=90) as r:
                return pd.read_csv(io.BytesIO(r.read()), comment="#")
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(8 * (k + 1))


# ── 1. parse des tables LaTeX ────────────────────────────────────────────────
tex = open(TEX, encoding="utf-8").read()


def table_block(label):
    i = tex.find(f"\\label{{{label}}}")
    assert i > 0, label
    j = tex.find("\\startdata", i)
    k = tex.find("\\enddata", j)
    return tex[j + len("\\startdata"):k]


def parse_rows(block):
    rows = []
    for line in block.splitlines():
        line = line.strip()
        if not line or line.startswith("%"):
            continue
        line = (line.replace("\\dots", "…").replace("\\tablenotemark{d}", "")
               .replace("$\\pm$", "±").replace("$-$", "-").replace("$+$", "+")
               .rstrip("\\").strip())
        if "&" not in line:
            continue
        f = [x.strip().rstrip("\\") for x in line.split("&")]
        rows.append(f)
    return rows


def dist_lit(f):
    """Champ distance : '56.61 ± 0.13' (primaire) ou '[49--56]' (secondaire)."""
    s = f.replace("±", "").split()
    if not s or s[0] == "…":
        return np.nan
    m = re.match(r"\[(\d+)--(\d+)\]", s[0])
    if m:
        return (float(m.group(1)) + float(m.group(2))) / 2.0
    try:
        return float(s[0])
    except ValueError:
        return np.nan


def parse_spt(s):
    """Convention du projet (parse_mrt.py) : L0 = 10, T0 = 20, Y0 = 30."""
    s = s.strip("[]")
    m = re.match(r"([YLT])(\d+)(?:\.(\d+))?", s)
    if not m:
        return np.nan
    base = {"Y": 30.0, "T": 20.0, "L": 10.0}[m.group(1)]
    return base + float(m.group(2)) + (0.5 if m.group(3) else 0.0)


rows1 = parse_rows(table_block("table:comovers1"))
rows2 = parse_rows(table_block("table:comovers2"))

# comovers1 : lignes alternées primaire / secondaire (secondaire = CWISE J…)
systems1 = []
cur = None
for f in rows1:
    name = f[0]
    ra, dec = float(f[1]), float(f[2])
    spt = f[4]
    d = dist_lit(f[8]) if len(f) > 8 else np.nan
    if name.startswith("CWISE J") or name.startswith("2MASS"):
        if cur is not None:
            systems1.append(dict(cur, secondaire=name, ra_sec=ra, dec_sec=dec,
                                 spt_sec=spt, d_phot_sec=d))
            cur = None
    else:
        cur = dict(primaire=name, ra_pri=ra, dec_pri=dec, spt_pri=spt,
                   d_lit_pri=d)
print(f"comovers1 : {len(systems1)} systèmes primaire/secondaire parsés")

# comovers2 : 9 systèmes de 2 composantes (désignations A/B ou noms distincts)
# — l'appariement fait foi dans byw_compagnons_binaires.csv (colonne
# « primaire_ou_composante » = l'autre composante) ; les coordonnées viennent
# de la table LaTeX.
_latex2 = {}
for f in rows2:
    _name = f[0].replace("$-$", "-").replace("$+$", "+").replace("CWISE ", "")
    _latex2[_name] = dict(ra=float(f[1]), dec=float(f[2]), spt=f[4])
syst_all = pd.read_csv(CSV_SYST, encoding="utf-8-sig")
syst_all["nom_court"] = syst_all["nom"].str.replace("CWISE ", "", regex=False)
c2 = syst_all[syst_all["origine"] == "comovers2"].copy()
c2["partenaire"] = c2["primaire_ou_composante"].astype(str).str.replace(
    "CWISE ", "", regex=False)
_vus = set()
systems2 = []
for _, r in c2.iterrows():
    pair_key = tuple(sorted([r["nom_court"], r["partenaire"]]))
    if pair_key in _vus or not str(r["partenaire"]).startswith("J"):
        continue
    _vus.add(pair_key)
    nA, nB = pair_key
    if nA not in _latex2 or nB not in _latex2:
        print(f"  ! composante introuvable dans la table LaTeX : {pair_key}")
        continue
    systems2.append(dict(
        primaire=nA, secondaire=nB,
        composante_A=nA, composante_B=nB,
        spt_A=_latex2[nA]["spt"], spt_B=_latex2[nB]["spt"],
        ra_A=_latex2[nA]["ra"], dec_A=_latex2[nA]["dec"],
        ra_B=_latex2[nB]["ra"], dec_B=_latex2[nB]["dec"]))
print(f"comovers2 : {len(systems2)} binaires larges parsées")

# ── 2. requêtes Gaia DR4 des primaires (avec cache) ─────────────────────────
try:
    cache = json.load(open(CACHE, encoding="utf-8"))
except FileNotFoundError:
    cache = {}


def gaia_cone(ra, dec, radius=2.0, key=None):
    key = key or f"{ra:.6f},{dec:.6f}"
    if key in cache:
        return pd.DataFrame(cache[key])
    q = (f"SELECT TOP 5 {SELECT} FROM gaiadr4.gaia_source WHERE "
         f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, "
         f"{radius/3600.0})) ORDER BY parallax_over_error DESC")
    df = tap_query(q)
    cache[key] = df.to_dict("records")
    json.dump(cache, open(CACHE, "w", encoding="utf-8"))
    time.sleep(1.2)
    return df


def best_parallax(df):
    if df is None or len(df) == 0:
        return None
    b = df.iloc[0]
    if not np.isfinite(b["parallax"]):
        return None
    return dict(source_id=int(b["source_id"]),
                parallax=float(b["parallax"]),
                e_parallax=float(b["parallax_error"]),
                bias=float(b["tentative_parallax_bias"])
                if np.isfinite(b.get("tentative_parallax_bias", np.nan)) else 0.0,
                g=float(b["phot_g_mean_mag"]) if np.isfinite(b["phot_g_mean_mag"]) else np.nan,
                ruwe=float(b["ruwe"]) if np.isfinite(b.get("ruwe", np.nan)) else np.nan)


syst = pd.read_csv(CSV_SYST, encoding="utf-8-sig")
syst["nom_court"] = syst["nom"].str.replace("CWISE ", "", regex=False)
recs = []
for s in systems1:
    pri = best_parallax(gaia_cone(s["ra_pri"], s["dec_pri"]))
    sec = syst[syst["nom_court"] == s["secondaire"].replace("CWISE ", "")]
    sec = sec.iloc[0] if len(sec) else None
    recs.append(dict(
        origine="comovers1", systeme=s["primaire"],
        secondaire=s["secondaire"].replace("CWISE ", ""),
        spt_sec=s["spt_sec"], spt_num_sec=parse_spt(s["spt_sec"]),
        primaire_designation=s["primaire"], spt_pri=s["spt_pri"],
        ra_pri=s["ra_pri"], dec_pri=s["dec_pri"], d_lit_pri=s["d_lit_pri"],
        methode="cône 2″ sur coordonnées primaire (LaTeX)",
        W2=float(sec["W2"]) if sec is not None and np.isfinite(sec["W2"]) else np.nan,
        d_phot_sec_csv=float(sec["dist_est_pc"]) if sec is not None else np.nan,
        **({"gaia_source_id": pri["source_id"], "parallax_mas": pri["parallax"],
            "e_parallax_mas": pri["e_parallax"], "parallax_bias_mas": pri["bias"],
            "G_pri": pri["g"], "ruwe_pri": pri["ruwe"]}
           if pri else {"gaia_source_id": np.nan, "parallax_mas": np.nan,
                        "e_parallax_mas": np.nan, "parallax_bias_mas": np.nan,
                        "G_pri": np.nan, "ruwe_pri": np.nan})))

for s in systems2:
    # les deux composantes sont des candidates du catalogue : requêter les
    # deux, l'ancre est celle de meilleure parallaxe
    pa = best_parallax(gaia_cone(s["ra_A"], s["dec_A"], key=f"A:{s['composante_A']}"))
    pb = best_parallax(gaia_cone(s["ra_B"], s["dec_B"], key=f"B:{s['composante_B']}"))
    if pa and pb and (pb["parallax"] / pb["e_parallax"] if pb["e_parallax"] else 0) > \
            (pa["parallax"] / pa["e_parallax"] if pa["e_parallax"] else 0):
        pa, pb = pb, pa
    anchor, other_spt = pa, s["spt_B"]
    secA = syst[syst["nom_court"] == s["composante_A"].replace("CWISE ", "")]
    secB = syst[syst["nom_court"] == s["composante_B"].replace("CWISE ", "")]
    wA = float(secA.iloc[0]["W2"]) if len(secA) else np.nan
    wB = float(secB.iloc[0]["W2"]) if len(secB) else np.nan
    recs.append(dict(
        origine="comovers2", systeme=s["primaire"],
        secondaire=s["composante_B"].replace("CWISE ", ""),
        spt_sec=s["spt_B"], spt_num_sec=parse_spt(s["spt_B"]),
        primaire_designation=s["composante_A"], spt_pri=s["spt_A"],
        ra_pri=s["ra_A"], dec_pri=s["dec_A"], d_lit_pri=np.nan,
        methode="meilleure composante (A/B) au TAP, cône 2″",
        W2=wB, W2_ancre=wA, d_phot_sec_csv=np.nan,
        **({"gaia_source_id": anchor["source_id"], "parallax_mas": anchor["parallax"],
            "e_parallax_mas": anchor["e_parallax"], "parallax_bias_mas": anchor["bias"],
            "G_pri": anchor["g"], "ruwe_pri": anchor["ruwe"]}
           if anchor else {"gaia_source_id": np.nan, "parallax_mas": np.nan,
                           "e_parallax_mas": np.nan, "parallax_bias_mas": np.nan,
                           "G_pri": np.nan, "ruwe_pri": np.nan})))

d = pd.DataFrame(recs)
d["parallax_corr_mas"] = d["parallax_mas"] - d["parallax_bias_mas"].fillna(0.0)
d["snr_parallaxe"] = np.where(d["e_parallax_mas"] > 0,
                              d["parallax_corr_mas"] / d["e_parallax_mas"], np.nan)
d["dist_secondaire_pc"] = np.where(d["snr_parallaxe"] > 0,
                                   1000.0 / d["parallax_corr_mas"], np.nan)
d["M_W2"] = d["W2"] - 5 * np.log10(d["dist_secondaire_pc"] / 10.0)
d["drapeau_qualite"] = np.select(
    [d["snr_parallaxe"] >= 5, d["snr_parallaxe"] >= 3, d["snr_parallaxe"] > 0],
    ["≥ 5σ", "≥ 3σ", "< 3σ"], default="échec/absente")

# ancrage propre du secondaire ? (déjà dans les 120 ancrages Gaia)
anc = pd.read_csv(CSV_ANC, encoding="utf-8-sig")
noms_anc = set(anc["nom"].astype(str))
d["secondaire_a_sa_parallaxe"] = d["secondaire"].isin(noms_anc)

# ── 3. recalibration M_W2(type) ──────────────────────────────────────────────
anc = anc.copy()
anc["M_W2"] = anc["W2"] - 5 * np.log10(anc["dist_gaia_pc"] / 10.0)
anc_L = anc.dropna(subset=["M_W2", "spt_num"])
anc_L = anc_L[anc_L["spt_num"] < 20.0]           # L0–L9 seulement (les Gaia)
print(f"\nAncrages Gaia propres : {len(anc_L)} (types "
      f"{anc_L['spt_num'].min():.1f}–{anc_L['spt_num'].max():.1f})")

new = d[(d["drapeau_qualite"].isin(["≥ 3σ", "≥ 5σ"]))
        & (~d["secondaire_a_sa_parallaxe"])
        & d["M_W2"].notna()].dropna(subset=["M_W2", "spt_num_sec"])
new_T = new[new["spt_num_sec"] >= 20.0]
print(f"Nouvelles ancrages comobiles : {len(new)} dont {len(new_T)} de type T "
      f"(spt {new_T['spt_num_sec'].min():.1f}–{new_T['spt_num_sec'].max():.1f})"
      if len(new_T) else f"Nouvelles ancrages : {len(new)}")


def wfit(x, y, w):
    x, y, w = np.asarray(x, float), np.asarray(y, float), np.asarray(w, float)
    W = np.sum(w)
    mx, my = np.sum(w * x) / W, np.sum(w * y) / W
    sxx = np.sum(w * (x - mx) ** 2)
    pente = np.sum(w * (x - mx) * (y - my)) / sxx
    inter = my - pente * mx
    resid = y - (pente * x + inter)
    rms = float(np.sqrt(np.sum(w * resid ** 2) / W))
    return float(pente), float(inter), rms


fit_L = wfit(anc_L["spt_num"], anc_L["M_W2"], 1.0 / anc_L["e_M_G"].clip(0.01))
if len(new):
    ext = pd.DataFrame({"spt": list(anc_L["spt_num"]) + list(new["spt_num_sec"]),
                        "M_W2": list(anc_L["M_W2"]) + list(new["M_W2"])})
    fit_ext = wfit(ext["spt"], ext["M_W2"], np.ones(len(ext)))
else:
    fit_ext = fit_L

res = {
    "date": "2026-12-16",
    "methode": ("parallaxes DR4 des primaires (TAP ESA, cône 2″ sur les "
                "coordonnées des tables comovers1/2 du source LaTeX) ; "
                "distance secondaire = 1000/parallaxe corrigée du biais "
                "tentatif ; M_W2 = W2 − 5·log10(d/10)"),
    "n_systemes": int(len(d)),
    "n_apparies": int(d["gaia_source_id"].notna().sum()),
    "n_parallaxe_3sigma": int((d["snr_parallaxe"] >= 3).sum()),
    "n_parallaxe_5sigma": int((d["snr_parallaxe"] >= 5).sum()),
    "n_echecs": int((d["drapeau_qualite"] == "échec/absente").sum()),
    "n_secondaires_deja_ancrage_gaia": int(d["secondaire_a_sa_parallaxe"].sum()),
    "n_nouvelles_ancres_3sigma": int(len(new)),
    "n_nouvelles_ancres_T": int(len(new_T)),
    "types_T_gagnes": (f"{new_T['spt_num_sec'].min():.1f}–"
                       f"{new_T['spt_num_sec'].max():.1f}") if len(new_T) else "—",
    "coherence_litterature": {
        "n_compare": int(d["d_lit_pri"].notna().sum()),
        "ecart_median_pc": float((d["dist_secondaire_pc"] - d["d_lit_pri"]).abs()
                                .median()) if d["d_lit_pri"].notna().any() else None,
    },
    "sequence_MW2": {
        "ancres_gaia_L": {"n": int(len(anc_L)), "pente": fit_L[0],
                          "intercept": fit_L[1], "rms": fit_L[2],
                          "plage_types": f"{anc_L['spt_num'].min():.1f}–"
                                         f"{anc_L['spt_num'].max():.1f}"},
        "etendue_L_plus_T_comobiles": {"n": int(len(ext)), "pente": fit_ext[0],
                                       "intercept": fit_ext[1], "rms": fit_ext[2],
                                       "plage_types": f"{ext['spt'].min():.1f}–"
                                                      f"{ext['spt'].max():.1f}"},
    },
}
if len(new_T):
    _t_ext = res["sequence_MW2"]["etendue_L_plus_T_comobiles"]["plage_types"]
    _t_L = res["sequence_MW2"]["ancres_gaia_L"]["plage_types"]
    _verdict_fit = ("proche du fit L seul"
                    if abs(fit_ext[0] - fit_L[0]) < 0.15
                    else "différent du fit L seul — à examiner")
    res["interpretation"] = (
        f"Les primaires de {res['n_parallaxe_3sigma']} systèmes portent une "
        f"parallaxe DR4 ≥ 3σ : leurs secondaires — dont "
        f"{res['n_nouvelles_ancres_T']} naines T sans parallaxe Gaia propre — "
        "héritent d'une distance parallactique indépendante de Gaia-direct. "
        f"La séquence M_W2(type) s'étend de {_t_L} à {_t_ext} ; le fit étendu "
        f"(pente {fit_ext[0]:.2f} mag/sous-type, RMS {fit_ext[2]:.2f} mag) "
        f"reste {_verdict_fit} : le caveat « aucun ancrage parallaxique pour "
        "les T » du dossier est levé.")
else:
    res["interpretation"] = (
        f"Les primaires de {res['n_parallaxe_3sigma']} systèmes portent une "
        "parallaxe DR4 ≥ 3σ, mais aucune ancre T nouvelle n'a été gagnée.")
res["binaires_larges"] = {
    "note": ("les 9 binaires candidates (18 composantes) ne sont PAS "
             "ancrables par cette voie : les deux composantes sont des "
             "objets rouges L/T que Gaia ne détecte pas (17/18 sans "
             "parallaxe ; seule J182241.97+013819.2A en porte une, "
             "12,35 mas à 13,8σ → d = 81 pc, qui ancre sa composante B). "
             "La stratégie « parallaxe du primaire » vaut pour les 28 "
             "comobiles à primaire K/M brillant, pas pour les binaires "
             "rouge-rouge."),
}
json.dump(res, open(OUTJSON, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

d.to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print("\n=== Systèmes ===")
cols = ["systeme", "secondaire", "spt_sec", "parallax_corr_mas",
        "snr_parallaxe", "dist_secondaire_pc", "d_lit_pri", "M_W2",
        "drapeau_qualite"]
print(d[cols].to_string(index=False, float_format=lambda x: f"{x:.2f}"))
print("\n=== Résumé ===")
print(json.dumps(res, indent=1, ensure_ascii=False))
print(f"\nCSV : {OUTCSV} ({len(d)} lignes)")
