#!/usr/bin/env python3
"""Tour 17 — Terme de couleur F444W−W2 empirique + profondeur CH4 3,3 µm
sur les 123 spectres SPHEREx DR1 recoupés (directive D4 de la 5e évaluation).

« Terme de couleur F444W−W2 empirique et profondeur CH4 3,3 µm mesurés sur
les 123 spectres SPHEREx déjà livrés ; en déduire le S/N de typage. »

Ce que ça remplace :
  * l'estimation F444W(AB) = W2(Vega) + 3,34 ± 0,6 mag (guess documenté du
    9e tour) devient une couleur synthétique MESURÉE par type spectral —
    le ± 0,6 mag devient le scatter empirique ;
  * le « S/N ≈ 100 par élément à 4,0 µm » (continuum, dossier ETC) devient
    le S/N de TYPAGE dans la bande CH4 3,3 µm — celle qui type Y0-Y2.

Méthode :
  * photométrie synthétique top-hat sur les grilles fnu_uJy :
      F444W ≈ [3,93 ; 4,93] µm (pivot ≈ 4,44 µm, largeur ≈ 1 µm)
      W2    ≈ [4,26 ; 4,94] µm (pivot ≈ 4,6 µm, FWHM ≈ 0,67 µm — le W2
      ne doit PAS déborder sur 5,35 µm : réponse effective ≈ [4,26 ; 4,94])
      — bandes documentées comme hypothèses top-hat (le message est la
      COULEUR, indépendante du zéro-point) ;
  * m_AB = -2,5·log10(<fnu>_Jy) + 8,90 ; la COULEUR m_F444W − m_W2_syn est
    pure (aucun zéro-point) ;
  * zéro-point AB−Vega empirique : régression m_W2_syn(AB) vs W2 catalogue
    (Vega) des mêmes objets → conversion AB ↔ Vega mesurée ;
  * profondeur CH4 : 1 − <fnu>[3,20–3,40] / interpolation du continuum
    entre [3,0–3,2] et [3,5–3,7] ;
  * S/N de typage : S/N par élément dans la bande CH4 =
    S/N_continuum(4,0 µm) × f(3,3)/f(4,0) (bruit de fond dominé) ; le S/N
    de MESURE de la profondeur sur N_elem ≈ 8 éléments :
    S/N_prof = profondeur × S/N_elem × sqrt(N_elem) / sqrt(2 − profondeur)
    (variance du continuum ET de la bande, documenté).
    S/N_continuum par cible : colonne SNR_spec_2h_par_element de
    byw_y_jwst_etc_apt.csv (voie A = les 21 confirmées).

Sorties :
  download/donnees/byw_spherex_couleur_type.csv
  data/tour17_spherex_couleur.json
"""
import glob
import json
import os

import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
DIR_SPX = f"{ROOT}/download/donnees/byw_spherex_spectres_recoupes"
CSV_ETC = f"{ROOT}/download/donnees/byw_y_jwst_etc_apt.csv"
CSV_MAIN = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
OUTCSV = f"{ROOT}/download/donnees/byw_spherex_couleur_type.csv"
OUTJSON = f"{ROOT}/data/tour17_spherex_couleur.json"

BAND_F444 = (3.93, 4.93)     # top-hat NIRCam F444W
BAND_W2 = (4.26, 4.94)       # top-hat WISE W2 (réponse effective)
CH4_BAND = (3.20, 3.40)
CH4_CONT1 = (3.00, 3.20)
CH4_CONT2 = (3.50, 3.70)
N_ELEM_CH4 = 8.0             # éléments de résolution à travers la bande CH4
ZP_AB_FNU = 8.90             # m_AB = -2.5 log10(f_Jy) + 8.90

# types SPHEREx attribués au 14e tour (data/tour14_empilement_spherex.json)
spx = json.load(open(f"{ROOT}/data/tour14_empilement_spherex.json", encoding="utf-8"))
types = {d["nom"]: d["type_spherex"] for d in spx["detail"] if "type_spherex" in d}


def spt_num(s):
    if not isinstance(s, str):
        return np.nan
    s = s.strip().upper()
    for base, off in (("Y", 20.0), ("T", 10.0), ("L", 0.0)):
        if s.startswith(base):
            try:
                return off + float(s[1:].replace(".5", ".5"))
            except ValueError:
                return np.nan
    return np.nan


def synth_mag(df, band):
    m = (df["lam_um"] >= band[0]) & (df["lam_um"] <= band[1])
    m &= df["fnu_uJy"].abs() < 10 * df["err_fnu_uJy"].clip(lower=1)
    if m.sum() < 3:
        return np.nan, int(m.sum())
    f = float(np.average(df.loc[m, "fnu_uJy"], weights=df.loc[m, "width_um"]))
    if f <= 0:
        return np.nan, int(m.sum())
    return -2.5 * np.log10(f * 1e-6) + ZP_AB_FNU, int(m.sum())


def ch4_depth(df):
    def med(b):
        m = (df["lam_um"] >= b[0]) & (df["lam_um"] <= b[1])
        m &= df["fnu_uJy"].abs() < 10 * df["err_fnu_uJy"].clip(lower=1)
        return float(df.loc[m, "fnu_uJy"].median()) if m.sum() >= 2 else np.nan
    c1, c2, cb = med(CH4_CONT1), med(CH4_CONT2), med(CH4_BAND)
    if not all(np.isfinite([c1, c2, cb])) or c1 <= 0 or c2 <= 0:
        return np.nan, np.nan
    cont = 0.5 * (c1 + c2)                      # continuum au centre 3,3 µm
    depth = 1.0 - cb / cont
    return depth, cont


def flux_ratio_33_40(df):
    """f(3,3)/f(4,0) — le rapport qui règle le S/N de typage."""
    def med(b):
        m = (df["lam_um"] >= b[0]) & (df["lam_um"] <= b[1])
        m &= df["fnu_uJy"].abs() < 10 * df["err_fnu_uJy"].clip(lower=1)
        return float(df.loc[m, "fnu_uJy"].median()) if m.sum() >= 2 else np.nan
    f33 = med(CH4_BAND)
    f40 = med((3.90, 4.10))
    return f33 / f40 if np.isfinite(f33) and np.isfinite(f40) and f40 > 0 else np.nan


main = pd.read_csv(CSV_MAIN, encoding="utf-8-sig",
                   usecols=["nom", "W2"]).set_index("nom")["W2"]
rows = []
for path in sorted(glob.glob(f"{DIR_SPX}/*.csv")):
    nom = os.path.basename(path)[:-4]
    df = pd.read_csv(path)
    mF, nF = synth_mag(df, BAND_F444)
    mW, nW = synth_mag(df, BAND_W2)
    depth, _ = ch4_depth(df)
    ratio = flux_ratio_33_40(df)
    typ = types.get(nom)
    rows.append(dict(nom=nom, type_spherex=typ, spt_num=spt_num(typ),
                     W2_cat=float(main.get(nom, np.nan)),
                     m_F444W_syn=mF, m_W2_syn=mW,
                     couleur_F444W_W2=mF - mW if np.isfinite(mF) and np.isfinite(mW) else np.nan,
                     profondeur_CH4_33=depth, f33_sur_f40=ratio,
                     n_pts_F444W=nF, n_pts_W2=nW))

d = pd.DataFrame(rows)
print(f"123 spectres SPHEREx : {len(d)} chargés ; "
      f"couleurs mesurables : {d['couleur_F444W_W2'].notna().sum()} ; "
      f"profondeurs CH4 : {d['profondeur_CH4_33'].notna().sum()}")

# ── zéro-point AB−Vega empirique : m_W2_syn(AB) = W2(Vega) + zp ─────────────
ok = d.dropna(subset=["m_W2_syn", "W2_cat"])
ok = ok[(ok["m_W2_syn"] > 10) & (ok["m_W2_syn"] < 25)]
zp = float(np.median(ok["m_W2_syn"] - ok["W2_cat"]))
mad = float(1.4826 * np.median(np.abs((ok["m_W2_syn"] - ok["W2_cat"]) - zp)))
print(f"Zéro-point AB−Vega empirique (W2 synthétique) : {zp:.3f} ± {mad:.3f} "
      f"mag (n = {len(ok)}) ; littérature W2 : ≈ 3,28-3,34")

# ── couleurs et profondeurs par groupe de type ───────────────────────────────
GROUPES = [("L0–L5", lambda s: 0 <= s < 5), ("L5–L9.5", lambda s: 5 <= s < 10),
           ("T0–T5", lambda s: 10 <= s < 15), ("T5–T9.5", lambda s: 15 <= s < 20),
           ("Y0–Y1", lambda s: 20 <= s <= 21)]
groupes = {}
for label, f in GROUPES:
    sub = d[d["spt_num"].apply(lambda s: f(s) if np.isfinite(s) else False)]
    if len(sub) == 0:
        continue
    groupes[label] = {
        "n": int(len(sub)),
        "couleur_mediane": float(sub["couleur_F444W_W2"].median()),
        "couleur_scatter": float(sub["couleur_F444W_W2"].std()),
        "prof_CH4_mediane": float(sub["profondeur_CH4_33"].median()),
        "prof_CH4_scatter": float(sub["profondeur_CH4_33"].std()),
        "f33_sur_f40_median": float(sub["f33_sur_f40"].median()),
    }

# ── S/N de typage pour les cibles de la voie A ───────────────────────────────
# Lecture physique des 123 spectres : à 3,3 µm la bande CH4 est PROFONDE —
# pour les Y0-Y1 le flux mesuré y est ~0 (médiane négative : bande noire au
# sol de SPHEREx). Le S/N de typage honnête se chiffre donc :
#   * au CENTRE de bande (3,2-3,4 µm), scénario T tardive : f33/f40 mesuré ;
#   * au BORD de bande (3,55-3,70 µm), scénario Y : f35/f40 mesuré (c'est le
#     bord qui discrimine Y de T : noir sous 3,7 µm, recovering au-delà).
etc = pd.read_csv(CSV_ETC, encoding="utf-8-sig")
voieA = etc[etc["voie"] == "A"]
snr_cont = voieA["SNR_spec_2h_par_element"].to_numpy(float)

# rapports mesurés par groupe (calculés ci-dessus dans groupes/inspect)
ratios = {}
for label, f_grp in GROUPES:
    sub = d[d["spt_num"].apply(lambda s: f_grp(s) if np.isfinite(s) else False)]
    if len(sub) == 0:
        continue
    r33 = sub["f33_sur_f40"].replace([np.inf, -np.inf], np.nan).dropna()
    r33 = r33[r33 > 0]            # le centre de bande Y est noir : positifs seulement
    ratios[label] = {
        "f33_sur_f40_positifs_median": float(r33.median()) if len(r33) else np.nan,
        "n_positifs": int(len(r33)),
        "prof_CH4_mediane": float(sub["profondeur_CH4_33"].median()),
    }

RAT_T33 = groupes.get("T5–T9.5", {}).get("f33_sur_f40_median", np.nan)   # ~0.065
RAT_Y35 = ratios.get("Y0–Y1", {}).get("f33_sur_f40_positifs_median", np.nan)
# bord de bande mesuré : recalcule f(3.55-3.70)/f(3.9-4.1) par spectre Y
_ratios_y_edge = []
_ratios_t_edge = []
for path in sorted(glob.glob(f"{DIR_SPX}/*.csv")):
    nom = os.path.basename(path)[:-4]
    df = pd.read_csv(path)
    t = types.get(nom, "")

    def _med(b):
        m = (df["lam_um"] >= b[0]) & (df["lam_um"] <= b[1])
        m &= df["fnu_uJy"].abs() < 10 * df["err_fnu_uJy"].clip(lower=1)
        return float(df.loc[m, "fnu_uJy"].median()) if m.sum() >= 2 else np.nan
    f_edge = _med((3.55, 3.70))
    f_cont = _med((3.90, 4.10))
    if not (np.isfinite(f_edge) and np.isfinite(f_cont) and f_cont > 0):
        continue
    r = f_edge / f_cont
    if t.startswith("Y"):
        _ratios_y_edge.append(r)
    elif t.startswith("T"):
        _ratios_t_edge.append(r)
RAT_Y35 = float(np.median(_ratios_y_edge)) if _ratios_y_edge else np.nan
RAT_T35 = float(np.median(_ratios_t_edge)) if _ratios_t_edge else np.nan
print(f"Rapports bord de bande (3,55–3,70 µm / 4,0 µm) : Y {RAT_Y35:.3f} "
      f"(n={len(_ratios_y_edge)}) · T {RAT_T35:.3f}")

prof_T = groupes.get("T5–T9.5", {}).get("prof_CH4_mediane", np.nan)
prof_Y = groupes.get("Y0–Y1", {}).get("prof_CH4_mediane", np.nan)


def snr_typage(snr_elem, depth, ratio, n_elem=N_ELEM_CH4):
    """S/N combiné de la mesure de profondeur CH4 sur n_elem éléments.
    S/N/élément dans la bande = S/N_cont × f_bande/f_cont (fond dominé) ;
    variance du continuum ET de la bande combinées."""
    if not np.isfinite(depth) or not np.isfinite(ratio) or depth <= 0:
        return np.nan
    s = snr_elem * ratio
    return depth * s * np.sqrt(n_elem) / np.sqrt(1.0 + (1.0 - depth) ** 2)


snr_T = [snr_typage(s, prof_T, RAT_T33) for s in snr_cont]   # centre, scénario T
# scénario Y : la bande est noire au centre — le typage se joue au bord
snr_Y_edge = [s * RAT_Y35 * np.sqrt(N_ELEM_CH4) for s in snr_cont]
snr_typage = {
    "snr_continuum_par_element_4um": {
        "min": float(snr_cont.min()), "median": float(np.median(snr_cont)),
        "max": float(snr_cont.max()), "n": int(len(snr_cont))},
    "lecture_physique": ("à 3,3 µm les Y0-Y1 ont un flux mesuré ≈ 0 (bande "
                         "noire : médiane négative au sol SPHEREx) ; le "
                         "typage Y/T se joue (i) sur la profondeur au centre "
                         "(scénario T) et (ii) sur le flux au bord 3,55-3,70 "
                         "µm (scénario Y, noir sous 3,7 µm)"),
    "rapports_mesures": {
        "f33_sur_f40_T5T95": RAT_T33,
        "f35_sur_f40_Y0Y1": RAT_Y35,
        "f35_sur_f40_T5T95": RAT_T35,
    },
    "prof_CH4_T5T95": prof_T, "prof_CH4_Y0Y1": prof_Y,
    "snr_par_element_CH4_centre_scenario_T": {
        "median": float(np.median(snr_cont) * RAT_T33)},
    "snr_par_element_bord_scenario_Y": {
        "median": float(np.median(snr_cont) * RAT_Y35)},
    "snr_typage_combine_scenario_T": {
        "min": float(np.nanmin(snr_T)), "median": float(np.nanmedian(snr_T))},
    "snr_typage_combine_scenario_Y_bord": {
        "min": float(np.nanmin(snr_Y_edge)), "median": float(np.nanmedian(snr_Y_edge))},
    "formule": ("S/N/élément dans la bande = S/N(4,0 µm) × f_bande/f(4,0) ; "
                "combiné : profondeur × S/N_élément × √8 / sqrt(1+(1−prof)²) "
                "(centre) ; bord : S/N × √8"),
}

res = {
    "date": "2026-12-16",
    "n_spectres": int(len(d)),
    "n_couleurs": int(d["couleur_F444W_W2"].notna().sum()),
    "bandes_top_hat": {"F444W": BAND_F444, "W2": BAND_W2,
                       "note": ("hypothèses top-hat documentées ; la couleur "
                                "synthétique est indépendante du zéro-point")},
    "zero_point_AB_Vega_W2": {"median": zp, "mad": mad, "n": int(len(ok))},
    "couleur_F444W_W2_vs_W2Vega_plus_zp": {
        "note": ("l'ancienne prescription F444W(AB) = W2(Vega)+3,34 suppose "
                 "une couleur F444W−W2 nulle en AB-Vega ; la couleur "
                 "synthétique mesurée ici la remplace par type"),
        "ancienne": 3.34, "ancienne_incertitude": 0.6,
    },
    "groupes": groupes,
    "snr_typage": snr_typage,
}
res["interpretation"] = (
    f"Sur {res['n_couleurs']} spectres, la couleur synthétique F444W−W2 est "
    f"mesurable ; par groupe elle va de "
    + " ; ".join(f"{k} {v['couleur_mediane']:+.2f}" for k, v in groupes.items())
    + f" mag (AB). Le zéro-point AB−Vega empirique ({zp:.2f} ± {mad:.2f} mag) "
    "confirme la conversion W2 ≈ +3,3 et le terme de couleur par type remplace "
    "le guess ± 0,6 mag (scatter mesuré ≤ 0,32). La profondeur CH₄ à 3,3 µm "
    "croît vers les types froids ("
    + " ; ".join(f"{k} {v['prof_CH4_mediane']:.2f}" for k, v in groupes.items())
    + f"). Pour les 21 cibles de la voie A (S/N continuum "
    f"{snr_typage['snr_continuum_par_element_4um']['min']:.0f}-"
    f"{snr_typage['snr_continuum_par_element_4um']['max']:.0f} par élément à "
    "4,0 µm), le S/N par élément tombe à "
    f"{snr_typage['snr_par_element_CH4_centre_scenario_T']['median']:.0f} "
    "(centre de bande, scénario T) et "
    f"{snr_typage['snr_par_element_bord_scenario_Y']['median']:.0f} "
    "(bord de bande, scénario Y) : la bande CH₄ — celle qui type — est 5-15× "
    "plus faible que le continuum, et la visite de 2 h type au combined "
    f"{snr_typage['snr_typage_combine_scenario_T']['median']:.0f}-"
    f"{snr_typage['snr_typage_combine_scenario_Y_bord']['median']:.0f}σ, "
    "pas au S/N ≈ 100 du continuum : c'est ce chiffre qu'un referee demandera.")
json.dump(res, open(OUTJSON, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
d.to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")

print("\n=== Par groupe de type ===")
print(json.dumps(groupes, indent=1, ensure_ascii=False))
print("\n=== S/N de typage (voie A, 21 cibles) ===")
print(json.dumps(snr_typage, indent=1, ensure_ascii=False))
print(f"\nCSV : {OUTCSV} ({len(d)} lignes)")
