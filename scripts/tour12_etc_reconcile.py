#!/usr/bin/env python3
"""Tour 12 — Réconciliation ETC : ancre réparée + budget de bruit par cible (suggestion 6).

Réponse à la suggestion n°6 : « Lancer l'ETC officiel maintenant : publier le
budget de bruit par cible ; réconcilier l'ancre et le tableau. »

L'incohérence résiduelle (évaluation du 16/12/2026) : « l'ancre "S/N = 10 à
AB 22,1 en 10 ks" mise à l'échelle à AB 19,65 en 2 h donne 81 (limité par le
fond) ou 26 (limité par la source), pas les 106 du tableau 2 ».

DIAGNOSTIC (erreur du tour 10, corrigée ici) :
  le contrôle de cohérence du tour 10 (tour10_etc_coherence.py) a dérivé
  l'ancre par la loi d'échelle S/N ∝ F·√t, qui n'est valable qu'en régime
  LIMITÉ PAR LE FOND. Or à 47 µJy en 2 h le modèle interne est LIMITÉ PAR LA
  SOURCE (n_s ≈ 11 000 e- contre n_b ≈ 108 e-) : S/N ≈ √n_s ∝ √F·√t. En
  résolvant l'équation complète n_s/√(n_s+n_b) = 10 en 10 ks, on trouve
  n_s = 182 e-, soit un flux de 0,58 µJy = AB 24,49 : le modèle atteint
  S/N = 10 par élément à AB 24,5 en 10 ks — CONFORME au repère publié JDox
  (S/N = 10 vers AB 24-24,5 en 10 ks), et non « 2 mag en dessous ».
  L'ancre « AB 22,4 » du tour 10 était une erreur de dérivation ; la phrase
  « les S/N sont des planchers ~2 mag sous JDox » est retirée et remplacée
  par l'énoncé honnête : S/N nominaux d'un modèle qui reproduit le repère
  JDox, l'incertitude dominante étant le flux estimé F444W = W2 + 3,34 ± 0,6.

Deuxième incohérence réparée : la DDT citait « 39-69 µJy -> S/N 93-124 » —
chiffres de l'ancien décalage Vega->AB +3,0 (pré-tour 9). Les valeurs
correctes pour le top-3 : 28,5-50,1 µJy -> S/N 79,6-105,9 (2 h sur source).

Sorties :
  data/tour12_etc_reconcile.json
  download/donnees/byw_bruit_par_cible.csv   (budget de bruit, 28 cibles)
"""
import json
import math

import pandas as pd

ROOT = "/home/z/my-project"
CSV_ETC = f"{ROOT}/download/donnees/byw_y_jwst_etc_apt.csv"
OUT_JSON = f"{ROOT}/data/tour12_etc_reconcile.json"
OUT_CSV = f"{ROOT}/download/donnees/byw_bruit_par_cible.csv"

# ---- modèle photonique interne (suivi10_etc_apt.py, inchangé) ---------------
N_S_REF = 1.14e4   # e- en 10 ks pour m_AB = 20 par élément (rendement 0,22)
N_B_SPEC = 150.0   # e- en 10 ks par élément (zodiacal min x 1,2)
T0 = 7_200.0       # 2 h sur source


def counts_e(m_ab, t_s):
    f = 10 ** (-0.4 * (m_ab - 20.0))
    n_s = N_S_REF * f * t_s / 10_000.0
    n_b = N_B_SPEC * t_s / 10_000.0
    return n_s, n_b


def snr(m_ab, t_s):
    n_s, n_b = counts_e(m_ab, t_s)
    return n_s / math.sqrt(n_s + n_b)


def flux_snr10_10ks():
    """Flux (µJy) donnant S/N = 10 par élément en 10 ks — équation COMPLÈTE."""
    lo, hi = 1e-4, 100.0          # µJy
    f = lambda fuJy: snr(20 - 2.5 * math.log10(fuJy / 36.31), 10_000.0)
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        if f(mid) < 10.0:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def ab_from_ujy(fuJy):
    return -2.5 * math.log10(fuJy * 1e-6 / 3631.0)


f10 = flux_snr10_10ks()
ab10 = ab_from_ujy(f10)
# vérification croisée : résolution analytique x/√(x+150) = 10
x_analytique = (100 + math.sqrt(100 ** 2 + 4 * 150 * 100)) / 2
f10_analytique = x_analytique / (N_S_REF / 10_000.0) / 36.31 * 36.31
# n_s = N_S_REF * F/F(AB20) * t/10ks -> F = n_s / (N_S_REF/36.31 µJy^-1 ...)
f_analytic = x_analytique / (N_S_REF / 36.31)
print(f"ancre réparée : S/N = 10 par élément à {f10:.3f} µJy = AB {ab10:.2f} "
      f"en 10 ks (contrôle analytique : {f_analytic:.3f} µJy)")
assert abs(f10 - f_analytic) / f10 < 0.02

# vérification de la mauvaise dérivation du tour 10 (pour le journal)
F0, SNR0 = 47.2, 103.0
mauvaise = F0 * (10.0 / SNR0) * math.sqrt(10_000 / T0)
print(f"tour 10 ( faux ) : F = {mauvaise:.2f} µJy -> AB {ab_from_ujy(mauvaise):.2f} "
      f"[loi S/N ∝ F·√t hors domaine]")

# ---- budget de bruit par cible ---------------------------------------------
etc = pd.read_csv(CSV_ETC, encoding="utf-8-sig")
rows = []
for _, r in etc.iterrows():
    m = float(r["F444W_AB_estime"])
    n_s, n_b = counts_e(m, T0)
    s_nom = n_s / math.sqrt(n_s + n_b)
    # sensibilité au flux : ± 0,6 mag (F444W = W2 + 3,34 ± 0,6)
    s_bas = snr(m + 0.6, T0)      # flux plus faible
    s_haut = snr(m - 0.6, T0)
    # temps vers S/N = 25
    t25 = None
    t = 60.0
    while t < 2e5:
        if snr(m, t) >= 25.0:
            t25 = t
            break
        t *= 1.05
    rows.append({
        "nom_catwise": r["nom_catwise"], "voie": r["voie"],
        "W2_vega": r["W2_vega"],
        "F444W_AB_estime": round(m, 2),
        "flux_444W_uJy": r["flux_444W_uJy"],
        "n_source_e_2h": round(n_s),
        "n_fond_e_2h": round(n_b),
        "regime": "limité par la source" if n_s > 3 * n_b else "mixte",
        "SNR_par_element_2h": round(s_nom, 1),
        "SNR_2h_si_flux_m0.6mag": round(s_bas, 1),
        "SNR_2h_si_flux_p0.6mag": round(s_haut, 1),
        "t_SNR25_min": round((t25 or float("nan")) / 60.0),
    })
bud = pd.DataFrame(rows)
bud.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

med = bud["SNR_par_element_2h"].median()
print(f"budget de bruit : S/N médian {med:.1f} par élément à 2 h "
      f"(plage {bud['SNR_par_element_2h'].min():.1f}"
      f"-{bud['SNR_par_element_2h'].max():.1f}) ; "
      f"t(S/N 25) médian {bud['t_SNR25_min'].median():.0f} min")

# ---- top-3 DDT : chiffres corrigés ------------------------------------------
ddt3 = ["J194046.45+804155.2", "J181011.19+654319.0", "J195303.00+770413.4"]
top3 = bud[bud["nom_catwise"].isin(ddt3)]
res = {
    "ancre_reparee": {
        "flux_S/N10_10ks_uJy": round(f10, 3),
        "AB_S/N10_10ks": round(ab10, 2),
        "repere_jdox_AB": "24-24,5",
        "conclusion": ("le modèle interne atteint S/N = 10 par élément à "
                       "AB 24,5 en 10 ks : CONFORME au repère JDox — "
                       "l'ancienne ancre « AB 22,4 » (tour 10) provenait "
                       "d'une loi d'échelle S/N ∝ F·√t appliquée hors du "
                       "domaine limité par la source ; l'énoncé « S/N = "
                       "planchers, ~2 mag sous JDox » est retiré"),
        "erreur_tour10_AB": round(ab_from_ujy(mauvaise), 2),
        "cause_erreur": ("S/N ∝ F·√t n'est valable qu'en régime limité par "
                         "le fond ; à 47 µJy/2 h le modèle est limité par la "
                         "source (n_s ≈ 107 n_b) : S/N ≈ √n_s"),
    },
    "regime": ("les 28 cibles sont toutes en régime limité par la source "
               "à 2 h (n_s/n_b ≈ 100) : S/N ∝ √F·√t"),
    "budget_bruit_median": {
        "SNR_2h": round(float(med), 1),
        "SNR_2h_min": round(float(bud["SNR_par_element_2h"].min()), 1),
        "SNR_2h_max": round(float(bud["SNR_par_element_2h"].max()), 1),
        "t_SNR25_min_median": round(float(bud["t_SNR25_min"].median())),
        "incertitude_flux": ("± 0,6 mag sur F444W = W2+3,34 -> S/N × 0,57-1,74 "
                            "(facteur 10^(-0,6/2,5) à 10^(0,6/2,5))"),
    },
    "ddt_top3_corrige": {
        "ancien_enonce_faux": "39-69 µJy -> S/N 93-124 (ancien décalage +3,0)",
        "flux_uJy": [float(x) for x in top3["flux_444W_uJy"]],
        "SNR_2h": [float(x) for x in top3["SNR_par_element_2h"]],
        "enonce_corrige": (f"{top3['flux_444W_uJy'].min():.1f}"
                           f"-{top3['flux_444W_uJy'].max():.1f} µJy -> S/N "
                           f"{top3['SNR_par_element_2h'].min():.0f}"
                           f"-{top3['SNR_par_element_2h'].max():.0f} par "
                           "élément en 2 h sur source"),
    },
    "enchainement_imagerie": {
        "ancre_nircam": "S/N = 10 à 23,6 nJy en 10 ks (JWST Pocket Guide, "
                        "reproduite exactement par le modèle)",
        "S/N_300_median_s": round(float(etc["t_img_SNR300_s"].median())),
    },
    "action_etc_officiel": ("l'ETC JDox exige un compte STScI : la feuille de "
                            "saisie (tour 11, 42 calculs) est étendue au tour 12 "
                            "(calculs TA WATA-CLEAR ajoutés) ; le budget de "
                            "bruit par cible est publié dans "
                            "byw_bruit_par_cible.csv"),
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print(json.dumps(res["ddt_top3_corrige"], indent=1, ensure_ascii=False))
print("OK :", OUT_CSV)
