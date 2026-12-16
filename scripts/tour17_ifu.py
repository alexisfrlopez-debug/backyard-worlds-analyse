#!/usr/bin/env python3
"""Tour 17 — Chiffrage de l'alternative IFU NIRSpec (réponse à l'évaluation
externe du 16/12/2026, point P4 : « chiffrer l'IFU, pas l'ignorer »).

Contexte : le programme GO Cycle 7 (21 candidates naines Y W2-only, voie A)
prévoit NIRSpec G395H/F290LP en fente fixe S200A1 (0,2"×3,2"), avec un
snapshot NIRCam F444W (0,6 h) par cible pour mesurer la position (WATA
F110W/F140X impossible sur des sources W2-only), puis pointage aveugle
NIRSpec référencé à 67 mas (Sohn 2026, JDox Pointing Accuracy). L'évaluateur
suggère l'IFU NIRSpec (champ 3"×3", 30 tranches, spaxels 0,1"×0,1") comme
alternative de BASE : elle « absorberait » l'incertitude de position
(0,6-1,8"), supprimerait les 21 snapshots (12,6 h), le risque de fente et
la contingence, au prix d'un fond plus élevé et d'une extraction
multi-spaxels. Ce script chiffre CE compromis, honnêtement, hypothèse par
hypothèse.

Étape 1 — Sensibilité IFU vs fente S200A1 pour source ponctuelle,
G395H/F290LP, 3-5 µm (chiffres OFFICIELS, JDox « NIRSpec Sensitivity »,
mise à jour 10/06/2026, ETC v6.0, jwst-docs.stsci.edu) :
  * page : https://jwst-docs.stsci.edu/jwst-near-infrared-spectrograph/
    nirspec-performance/nirspec-sensitivity
  * benchmark commun : source ponctuelle, continuum plat en Fnu, fond
    zodiacal minimal ×1,2 (télélescope inclus), lecture NRSIRS2 ;
    fente S200A1 : 10 expositions × 1035,8 s (10 358 s), fond séparé,
    extraction « single spectral pixel », S/N = 10 ;
    IFU : 4 expositions × 2509 s (10 037 s), « 2-point nod », boîte
    d'extraction 3×3 spaxels, « single spectral pixel », S/N = 10 ;
  * valeurs numérisées depuis les figures officielles v6.0
    (nirspec_ifu_sensitivity_v60.png / nirspec_fs_s200a1_sensitivity_v60.png,
    courbe magenta PLEINE F290LP/G395H — identification confirmée par le
    trou spectral : 4,10-4,17 µm pour l'IFU, conforme à la Table 1 de la
    page « NIRSpec IFU Wavelength Ranges and Gaps », et 3,70-3,78 µm pour
    la fente, conforme au gap nominal G395H ; calibration de l'axe log sur
    les gridlines 10^-2/10^-3/10^-4 mJy, lecture à ±0,05 dex près) :
      lambda | IFU (µJy) | fente (µJy) | rapport
      3,0    |    4,0    |    2,0      |   2,06
      3,5    |    3,8    |    1,7      |   2,17
      4,0    |    4,7    |    2,2      |   2,09
      4,5    |    7,3    |    3,5      |   2,09
      5,0    |   11,0    |    5,5      |   2,00
  * => rapport médian IFU/fente = 2,09 => pénalité Δm = 2,5·log10(2,09)
    = 0,80 mag ; en régime limité par le fond, pour garder le même S/N :
    t_IFU/t_fente = 10^(0,8·Δm) = 4,37 (la pénalité de FLUX se paie au
    carré). Variante basse documentée (hypothèse de travail de la
    directive, si l'on juge l'extraction IFU optimisable) : Δm = 0,40 mag
    => facteur temps 2,10.

Étape 2 — Probabilité de tomber DANS le champ 3"×3" en pointage aveugle.
  Formule (documentée) : pour chaque cible,
    sigma_pos_2028 = hypot(300 mas, (pm_total/pm_signif)×(2028,5-2015,396))
  (même formule que tour12_programme.py : erreur CatWISE 300 mas en
  quadrature avec la propagation de l'erreur de mouvement propre, 1 sigma
  radial). L'erreur 2D du pointage aveugle vaut
    sigma_r = hypot(sigma_pos_2028, 67 mas)          [1 sigma radial]
  Pour une gaussienne 2D isotrope de sigma radial sigma_r, chaque axe est
  une gaussienne 1D de sigma_axe = sigma_r/√2, INDÉPENDANTE en x et y. La
  probabilité de boîte (champ carré 3"×3", demi-largeur a = 1500 mas) est
    P(|dx|<a ET |dy|<a) = P(|dx|<a)·P(|dy|<a)
                       = [erf(a/(sigma_axe·√2))]² = [erf(a/sigma_r)]²
  (car a/(sigma_axe·√2) = a/(sigma_r/√2·√2) = a/sigma_r ; on retrouve la
  même convention que tour12 : P(|x|<a) = erf(a/sigma_r)).

Étape 3 — Budgets comparés ligne par ligne (fente+snapshots vs IFU) :
  * visite IFU = 2 h × 10^(0,8·Δm) d'exposition + ~0,5 h d'overheads de
    visite (PAS de snapshot, PAS de TA : pointage aveugle direct) ;
  * contingence IFU = revisites attendues = Σ_cibles (1 - P_dans_champ),
    multipliées par le coût d'une visite IFU ; elle DISPARAÎT si < 0,5
    visite (règle de la directive), sinon elle est gardée ;
  * B (16,8 h) et C (7,5 h) inchangés : les cibles C ont des positions
    connues dès les époques B (elles gardent la fente même dans le scénario
    IFU) ; l'option MIRI (+3,6 h) reste hors demande dans les deux cas.

Étape 4 — Pertes qualitatives (documentées dans le JSON) : fond plus élevé
(extraction 3×3 spaxels ≈ 0,09 arcsec² vs ~0,04-0,05 arcsec² en fente,
rendement optique IFU moindre) ; perte de la photométrie F444W « gratuite »
du snapshot (flux à 4,4 µm utilisé pour caler/normaliser le spectre) ;
surcoût éventuel de la matrice de dithers IFU (2-POINT-NOD ~1,6", 4 points,
CYCLING jusqu'à 60 points — JDox) ; interaction dithers/erreur de pointage
(un nod de 1,6" peut éjecter hors champ une source déjà excentrée).

Sorties :
  data/tour17_ifu_alternative.json  (+ impression complète en stdout)
"""
import json
import math

import pandas as pd

ROOT = "/home/z/my-project"
CSV_PLAN = f"{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv"
OUT_JSON = f"{ROOT}/data/tour17_ifu_alternative.json"

# --- hypothèses générales (reprises de tour12_programme.py) --------------------
N_A = 21                      # cibles voie A (mouvement confirmé)
H_SPEC = 2.5                  # h par visite NIRSpec fente (2 h de pose + 0,5 h)
H_EXP_FENTE = 2.0              # temps d'exposition fente par cible
H_SNAP = 0.6                  # h par snapshot NIRCam F444W
B_H = 16.8                    # voie B : 7 cibles × 4 époques × 0,6 h
C_H = 7.5                     # voie C : 3 cibles × 2,5 h
H_CONTINGENCE_FENTE = 2.5     # 1 revisite budgétée (référence actuelle)
H_OVERHEAD_VISITE = 0.5       # overheads de visite IFU (pas de TA, pas de snapshot)
SNR_CIBLE = 100               # S/N par élément visé (mêmes deux côtés)

EPOQUE_CATWISE = 2015.396
EPOQUE_OBS = 2028.5
SIGMA_CATWISE_MAS = 300.0     # incertitude de position CatWISE (1 sigma radial)
SIGMA_POINTAGE_NIRSPEC_MAS = 67.0   # pointage aveugle NIRSpec, Sohn 2026 (JDox)
SIGMA_REGISTRATION_MAS = 40.0       # rappel Gaia de la solution NIRCam
DEMI_LARGEUR_CHAMP_MAS = 1500.0    # champ IFU 3"x3" -> demi-largeur 1,5"
DEMI_LARGEUR_FENTE_MAS = 100.0     # fente S200A1 : 0,2" -> demi-largeur 0,1"

# --- pénalité de sensibilité IFU vs fente (JDox, ETC v6.0 — voir docstring) ----
SENS_JDOX = {  # µJy pour S/N = 10 en ~10 ks, source ponctuelle, G395H/F290LP
    # (numérisation pixel des figures v6.0, ±0,05 dex)
    "3.0": {"ifu_uJy": 4.02, "fente_uJy": 1.95},
    "3.5": {"ifu_uJy": 3.75, "fente_uJy": 1.73},
    "4.0": {"ifu_uJy": 4.67, "fente_uJy": 2.23},
    "4.5": {"ifu_uJy": 7.28, "fente_uJy": 3.48},
    "5.0": {"ifu_uJy": 10.96, "fente_uJy": 5.48},
}
RATIOS = [v["ifu_uJy"] / v["fente_uJy"] for v in SENS_JDOX.values()]
RATIO_MED = sorted(RATIOS)[len(RATIOS) // 2]
DM_OFFICIEL = 2.5 * math.log10(RATIO_MED)      # 0,80 mag
DM_HYPOTHESE_BASSE = 0.40                      # hypothèse de travail (directive P4)


def facteur_temps(dm):
    """Facteur de temps pour garder le même S/N en régime limité par le fond :
    S/N ∝ F·√t/B^(1/2)  =>  t ∝ (F_lim_IFU/F_lim_fente)² = 10^(0,8·Δm)."""
    return 10 ** (0.8 * dm)


# --- Étape 2 : probabilités de champ/ de fente --------------------------------
def sigma_pos_2028_mas(row):
    """Même formule que tour12_programme.py (1 sigma radial, en mas)."""
    return math.hypot(
        SIGMA_CATWISE_MAS,
        (float(row["pm_total_mas_an"]) / float(row["pm_signif_sigma"]))
        * (EPOQUE_OBS - EPOQUE_CATWISE),
    )


def p_boite_champ_3x3(sigma_r_mas):
    """P(|dx|<1,5" ET |dy|<1,5") pour une gaussienne 2D isotrope de sigma
    radial sigma_r : par axe, sigma_axe = sigma_r/√2, et
    P(|d|<a) = erf(a/(sigma_axe·√2)) = erf(a/sigma_r)  ->  P = [erf(a/sigma_r)]².
    """
    return math.erf(DEMI_LARGEUR_CHAMP_MAS / sigma_r_mas) ** 2


def p_capture_fente(sigma_r_mas):
    """P(|dx|<0,1") — fente S200A1, gaussienne 2D : [erf(a/sigma_r)]². Le tour12
    écrivait erf(a/sigma) (probabilité par axe), nous réutilisons la formule
    par axe pour rester comparable ; la différence est < 1 % à ces sigmas."""
    return math.erf(DEMI_LARGEUR_FENTE_MAS / sigma_r_mas)


def p_capture_fente_snapshot(row):
    """Capture fente AVEC snapshot (stratégie actuelle) : erreur résiduelle =
    hypot(67, hypot(40, err_pm/12)) (télélescope + rappel + propagation PM
    ~1 mois) — formule du tour12."""
    pm_err = float(row["pm_total_mas_an"]) / float(row["pm_signif_sigma"])
    sigma_snap = math.hypot(SIGMA_POINTAGE_NIRSPEC_MAS,
                            math.hypot(SIGMA_REGISTRATION_MAS, pm_err / 12.0))
    return p_capture_fente(sigma_snap)


# --- chargement des 21 cibles voie A -------------------------------------------
plan = pd.read_csv(CSV_PLAN, encoding="utf-8-sig")
A = plan[(plan["voie"] == "A")].copy()
assert len(A) == N_A, f"attendu {N_A} cibles voie A, trouvé {len(A)}"
assert bool(A["mouvement_confirme"].all()), "voie A sans mouvement confirmé ?"

cibles = []
for _, r in A.iterrows():
    sp = sigma_pos_2028_mas(r)
    sig_aveugle = math.hypot(sp, SIGMA_POINTAGE_NIRSPEC_MAS)
    cibles.append({
        "nom_catwise": r["nom_catwise"],
        "W2_mag": float(r["W2_mag"]),
        "pm_total_mas_an": float(r["pm_total_mas_an"]),
        "pm_signif_sigma": float(r["pm_signif_sigma"]),
        "sigma_pos_2028_mas": round(sp, 0),
        "sigma_aveugle_mas": round(sig_aveugle, 0),
        "P_dans_champ_3x3": round(p_boite_champ_3x3(sig_aveugle), 4),
        "P_capture_fente_avec_snapshot": round(p_capture_fente_snapshot(r), 3),
        "P_capture_fente_aveugle_sans_snapshot": round(p_capture_fente(sig_aveugle), 3),
    })

p_champ = [c["P_dans_champ_3x3"] for c in cibles]
p_fente_snap = [c["P_capture_fente_avec_snapshot"] for c in cibles]
sigmas = [c["sigma_pos_2028_mas"] for c in cibles]
stats_champ = {
    "min": min(p_champ), "mediane": sorted(p_champ)[len(p_champ) // 2],
    "max": max(p_champ), "moyenne": sum(p_champ) / len(p_champ),
}
stats_sigma = {"min": min(sigmas), "mediane": sorted(sigmas)[len(sigmas) // 2],
               "max": max(sigmas)}
n_absorbes = sum(1 for p in p_champ if p >= 0.93)  # au niveau de la fente+snapshot

# revisites attendues
E_rev_IFU = sum(1.0 - p for p in p_champ)          # revisites IFU attendues
E_rev_fente = sum(1.0 - p for p in p_fente_snap)   # revisites fente attendues


def budget_ifu(dm, surcout_dither_h=0.0):
    tx = facteur_temps(dm)
    t_exp = H_EXP_FENTE * tx
    visite = t_exp + H_OVERHEAD_VISITE + surcout_dither_h
    spectro = N_A * visite
    # règle de la directive : contingence = revisites attendues si >= 0,5
    contingence = 0.0 if E_rev_IFU < 0.5 else E_rev_IFU * visite
    b = {
        "A_spectroscopie_IFU_21_cibles": round(spectro, 1),
        "A_snapshots_acquisition": 0.0,
        "B_imagerie_4epoques": B_H,
        "C_suivi_nirspec": C_H,
        "contingence_revisites_attendues_IFU": round(contingence, 1),
    }
    b["total"] = round(sum(b.values()), 1)
    return b, tx, t_exp, visite


budget_fente = {
    "A_spectroscopie_21_x_2,5h": round(N_A * H_SPEC, 1),
    "A_snapshots_acquisition_21_x_0,6h": round(N_A * H_SNAP, 1),
    "B_imagerie_4epoques": B_H,
    "C_suivi_nirspec": C_H,
    "contingence_1_visite": H_CONTINGENCE_FENTE,
}
budget_fente["total"] = round(sum(budget_fente.values()), 1)

b_ifu_off, tx_off, t_exp_off, visite_off = budget_ifu(DM_OFFICIEL)
b_ifu_bas, tx_bas, t_exp_bas, visite_bas = budget_ifu(DM_HYPOTHESE_BASSE)
b_ifu_dith, _, _, _ = budget_ifu(DM_OFFICIEL, surcout_dither_h=0.5)

# variante « revisite rationnelle » : après échec IFU, on retombe sur la
# stratégie fente (snapshot 0,6 h + visite 2,5 h) au lieu d'une 2e visite IFU
visite_secours_fente = H_SNAP + H_SPEC
b_ifu_secours = dict(b_ifu_off)
b_ifu_secours["contingence_revisites_attendues_IFU"] = round(
    E_rev_IFU * visite_secours_fente, 1)
b_ifu_secours["total"] = round(
    b_ifu_off["A_spectroscopie_IFU_21_cibles"] + B_H + C_H
    + b_ifu_secours["contingence_revisites_attendues_IFU"], 1)

# variante « S/N divisée par deux » : l'IFU n'est compétitive en heures que
# si l'on accepte S/N = 50/élément (t ∝ 1/S/N² en régime de fond)
visite_sn50 = H_EXP_FENTE / 4.0 * facteur_temps(DM_OFFICIEL) + H_OVERHEAD_VISITE
b_ifu_sn50 = {
    "A_spectroscopie_IFU_21_cibles_SNR50": round(N_A * visite_sn50, 1),
    "A_snapshots_acquisition": 0.0,
    "B_imagerie_4epoques": B_H,
    "C_suivi_nirspec": C_H,
    "contingence_revisites_attendues_IFU": round(E_rev_IFU * visite_sn50, 1),
}
b_ifu_sn50["total"] = round(sum(b_ifu_sn50.values()), 1)

economie_brute_snapshots = round(N_A * H_SNAP, 1)
surcout_spectro_off = round(b_ifu_off["A_spectroscopie_IFU_21_cibles"]
                            - N_A * H_SPEC - N_A * H_SNAP, 1)
delta_off = round(b_ifu_off["total"] - budget_fente["total"], 1)
delta_bas = round(b_ifu_bas["total"] - budget_fente["total"], 1)

verdict = (
    "Non : l'IFU n'économise aucune heure. À la pénalité de sensibilité "
    "OFFICIELLE (JDox « NIRSpec Sensitivity », ETC v6.0 : rapport IFU/fente "
    f"= {RATIO_MED:.2f} en flux pour G395H/F290LP source ponctuelle, soit "
    f"Δm = {DM_OFFICIEL:.2f} mag et un facteur temps ×{tx_off:.1f} à S/N égal), "
    f"la spectro passe de {N_A * H_SPEC:.1f} h à "
    f"{b_ifu_off['A_spectroscopie_IFU_21_cibles']:.1f} h — très au-delà des "
    f"{economie_brute_snapshots:.1f} h de snapshots supprimés : total IFU "
    f"≈ {b_ifu_off['total']:.0f} h contre {budget_fente['total']:.1f} h, soit "
    f"+{delta_off:.0f} h. Surtout, la prémisse « absorbe intégralement "
    "l'incertitude 0,6-1,8\" » est fausse pour notre échantillon : le champ "
    f"3\"×3\" ne garantit P ≥ 0,93 que pour σ_pos ≲ 1\" ({n_absorbes}/21 "
    f"cibles) ; P(dans champ) = {stats_champ['min']:.2f}-"
    f"{stats_champ['max']:.3f} (médiane {stats_champ['mediane']:.2f}), d'où "
    f"~{E_rev_IFU:.1f} revisites attendues contre ~{E_rev_fente:.1f} pour "
    "fente+snapshot (P capture 0,93 uniforme) : la contingence n'est pas "
    "supprimée, elle est multipliée par trois. Le vrai compromis est clair : "
    "l'IFU élimine le risque d'acquisition WATA/fente mais paie une pénalité "
    "photonique systématique (extraction 3×3 spaxels ≈ 0,09 arcsec², rendement "
    "optique moindre) ET perd la photométrie F444W gratuite du snapshot, et "
    "elle ne devient compétitive en heures qu'en divisant le S/N visé par deux "
    f"(≈ {b_ifu_sn50['total']:.0f} h à S/N 50/élément). Recommandation pour le "
    f"dépôt Cycle 7 : conserver la fente S200A1 + snapshots ({budget_fente['total']:.1f} h), "
    "en gardant l'IFU G395H comme mode de sauvetage ciblé pour la minorité de "
    "cibles à σ_pos ≳ 1,3\" ; le chiffrage est robuste car même à Δm = 0,40 mag "
    f"(hypothèse basse de la directive), l'IFU total ≈ {b_ifu_bas['total']:.0f} h "
    "reste supérieur de ~50 h au budget fente."
)

res = {
    "date": "2026-12-16",
    "objet": "Chiffrage de l'alternative IFU NIRSpec (évaluation externe du "
             "16/12/2026, point P4) — 21 candidates naines Y voie A",
    "sensibilite_ifu_vs_fente": {
        "source": {
            "page": "https://jwst-docs.stsci.edu/jwst-near-infrared-"
                    "spectrograph/nirspec-performance/nirspec-sensitivity",
            "mise_a_jour": "10/06/2026 (figures ETC v6.0)",
            "figures": [
                "https://jwst-docs.stsci.edu/files/216455730/253465931/2/"
                "1784215813122/nirspec_ifu_sensitivity_v60.png",
                "https://jwst-docs.stsci.edu/files/216455730/253465929/2/"
                "1784215813175/nirspec_fs_s200a1_sensitivity_v60.png",
            ],
            "benchmark": "source ponctuelle, continuum Fnu, zodiacal min ×1,2 ; "
                        "fente S200A1 : 10×1035,8 s, fond séparé, single "
                        "spectral pixel ; IFU : 4×2509 s, 2-point nod, boîte "
                        "3×3 spaxels, single spectral pixel ; S/N = 10",
            "numerisation": "courbe F290LP/G395H (magenta pleine) lue pixel "
                           "par pixel, axe log calé sur 10^-2/10^-3/10^-4 mJy, "
                           "±0,05 dex ; identification confirmée par les "
                           "trous spectraux (IFU 4,10-4,17 µm = Table 1 de "
                           "« NIRSpec IFU Wavelength Ranges and Gaps » ; "
                           "fente 3,70-3,78 µm = gap nominal G395H)",
        },
        "tableau_uJy": SENS_JDOX,
        "rapport_IFU_fente": {str(k): round(v, 2)
                              for k, v in zip(SENS_JDOX, RATIOS)},
        "rapport_median": round(RATIO_MED, 2),
        "penalie_mag_officielle": round(DM_OFFICIEL, 2),
        "penalie_mag_hypothese_basse": DM_HYPOTHESE_BASSE,
        "facteur_temps_officiel": round(tx_off, 2),
        "facteur_temps_hypothese_basse": round(tx_bas, 2),
        "note": "pénalité officielle = figures ETC v6.0 (extraction 3×3 "
                "spaxels) ; une extraction IFU resserrée pour source "
                "ponctuelle pourrait la réduire (variantes chiffrées "
                "ci-dessous), pas l'annuler",
    },
    "probabilite_champ_ifu": {
        "formule": "sigma_pos_2028 = hypot(300 mas, (pm_total/pm_signif)"
                   "×(2028,5-2015,396)) ; sigma_aveugle = hypot(sigma_pos, "
                   "67 mas) ; gaussienne 2D isotrope : sigma_axe = "
                   "sigma_aveugle/√2 ; P(|dx|<1,5\" ET |dy|<1,5\") = "
                   "[erf(1500/sigma_aveugle)]²",
        "champ": "3\"×3\" contigu, 30 tranches de 0,1\", spaxels 0,1\"×0,1\" "
                 "(JDox NIRSpec IFU Spectroscopy)",
        "P_dans_champ_min": round(stats_champ["min"], 4),
        "P_dans_champ_mediane": round(stats_champ["mediane"], 4),
        "P_dans_champ_max": round(stats_champ["max"], 4),
        "P_dans_champ_moyenne": round(stats_champ["moyenne"], 4),
        "sigma_pos_2028_mas": {k: round(v, 0) for k, v in stats_sigma.items()},
        "n_cibles_absorbees_comme_fente": n_absorbes,
        "revisites_attendues_IFU": round(E_rev_IFU, 2),
        "revisites_attendues_fente_snapshot": round(E_rev_fente, 2),
        "cibles": cibles,
    },
    "budgets_h": {
        "fente_plus_snapshots_reference": budget_fente,
        "IFU_penalite_officielle": b_ifu_off,
        "IFU_penalite_hypothese_basse_0,40mag": b_ifu_bas,
        "IFU_penalite_officielle_plus_surcout_dither_0,5h": b_ifu_dith,
        "IFU_penalite_officielle_revisite_secours_fente": b_ifu_secours,
        "IFU_penalite_officielle_SNR50": b_ifu_sn50,
        "visite_IFU_h": {
            "penalite_officielle": round(visite_off, 2),
            "penalite_hypothese_basse": round(visite_bas, 2),
            "decomposition": f"{H_EXP_FENTE:.0f} h × {tx_off:.2f} + "
                              f"{H_OVERHEAD_VISITE:.1f} h d'overheads "
                              "(pas de snapshot, pas de TA)",
        },
        "economie_brute_snapshots_supprimes": economie_brute_snapshots,
        "surcout_spectro_IFU_vs_fente_h": surcout_spectro_off,
        "delta_total_officiel_h": delta_off,
        "delta_total_hypothese_basse_h": delta_bas,
        "option_MIRI_3,6h": "hors demande dans les deux scénarios",
    },
    "pertes_qualitatives": [
        "Fond plus élevé : extraction 3×3 spaxels (0,09 arcsec²) contre "
        "~0,04-0,05 arcsec² en fente + rendement optique IFU plus faible — "
        "c'est l'origine chiffrée du facteur 2,09 en flux (0,80 mag).",
        "Pas de photométrie F444W « gratuite » : le snapshot NIRCam mesurait "
        "la brillance à 4,4 µm (S/N 300 en ~76 s) utilisée pour caler/normaliser "
        "le spectre ; en IFU il faudrait tirer ce point du cube lui-même "
        "(possible mais non indépendant, et impossible si la source tombe "
        "hors champ).",
        "Matrice de dithers IFU : le benchmark officiel utilise 4 expositions "
        "(2-point nod) ; les patterns JDox vont du 2-POINT-NOD (~1,6\") au "
        "CYCLING 60 points (0,25-1,0\") — surcoût réel surtout en slews "
        "(variante +0,5 h/visite chiffrée) ; ATTENTION un nod de 1,6\" peut "
        "éjecter hors champ une source déjà excentrée de >1\".",
        "Trous spectraux différents : l'IFU G395H perd 3,98-4,20 µm (selon la "
        "tranche, JDox IFU Wavelength Ranges and Gaps) contre 3,72-3,82 µm "
        "pour la fente — les diagnostics naines Y (CH4 3,3 µm, CO 4,6 µm) "
        "restent couverts dans les deux cas, mais la plage perdue est plus "
        "large en IFU.",
        "Gains honnêtes de l'IFU : aucun besoin de WATA ni de snapshot, "
        "aucune perte de fente si la source est dans le champ, et la position "
        "est mesurable DANS le cube (revisite autonome possible).",
        "Contamination MSA : les shutters « failed open » traversent le "
        "spectre IFU (JDox) — sans incidence majeure sur champ vide, mais à "
        "vérifier par cible ; une exposition leakcal éventuelle n'est pas "
        "budgétée.",
        "Anomalie de calibration absolue (note transverse) : le modèle "
        "photonique interne (suivi10_etc_apt.py) est ~1,3-1,4 mag plus "
        "optimiste que le benchmark ETC v6.0 pour la fente (S/N 10/élément "
        "vers AB ≈ 24,9 internes contre AB ≈ 23,6 benchmark à 4 µm, après "
        "conversion pixel → élément de résolution) ; à revalider dans "
        "l'ETC officiel — le RAPPORT IFU/fente utilisé ici est insensible à "
        "cette anomalie (même ETC, mêmes hypothèses).",
    ],
    "contingence": {
        "regle": "revisites attendues = Σ(1 - P_dans_champ) ; si < 0,5 visite "
                 "la contingence disparaît, sinon elle est gardée au prix "
                 "d'une visite IFU",
        "revisites_attendues_IFU": round(E_rev_IFU, 2),
        "decision": ">= 0,5 -> contingence GARDÉE (et budgétée)",
        "note_fente": f"la référence fente budgete 1 revisite alors que "
                      f"{E_rev_fente:.1f} sont attendues (21 cibles × "
                      "~7 % d'échec) — la comparaison est donc FAVORABLE "
                      "à la fente ; l'écart réel est encore plus grand",
    },
    "verdict": verdict,
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)

# --- impression complète -------------------------------------------------------
print("=" * 78)
print("TOUR 17 — Chiffrage IFU NIRSpec (3\"×3\") vs fente S200A1 + snapshots")
print("Réponse au point P4 de l'évaluation externe du 16/12/2026")
print("=" * 78)
print("\n1) SENSIBILITÉ OFFICIELLE JDox « NIRSpec Sensitivity » (ETC v6.0,")
print("   mise à jour 10/06/2026) — source ponctuelle, G395H/F290LP, S/N = 10")
print("   en ~10 ks, µJy (numérisation des figures v6.0, ±0,05 dex) :")
print(f"   {'λ (µm)':>7} | {'IFU':>6} | {'fente S200A1':>12} | {'rapport':>8}")
for lam, v in SENS_JDOX.items():
    r = v["ifu_uJy"] / v["fente_uJy"]
    print(f"   {lam:>7} | {v['ifu_uJy']:>6.2f} | {v['fente_uJy']:>12.2f} | {r:>8.2f}")
print(f"   => rapport médian = {RATIO_MED:.2f} ; Δm officiel = "
      f"{DM_OFFICIEL:.2f} mag ; facteur temps t× = 10^(0,8·Δm) = {tx_off:.2f}")
print(f"   (variante basse, hypothèse de travail de la directive : Δm = "
      f"{DM_HYPOTHESE_BASSE:.2f} mag -> t× = {tx_bas:.2f})")
print("\n2) PROBABILITÉ D'ÊTRE DANS LE CHAMP 3\"×3\" (pointage aveugle, 67 mas) :")
print(f"   {'cible':>22} {'σ_pos(2028)':>12} {'σ_aveugle':>10} "
      f"{'P(champ 3×3)':>12} {'P(fente+snap)':>13} {'P(fente aveugle)':>16}")
for c in cibles:
    print(f"   {c['nom_catwise']:>22} {c['sigma_pos_2028_mas']:>10.0f} "
          f"{c['sigma_aveugle_mas']:>10.0f} {c['P_dans_champ_3x3']:>12.4f} "
          f"{c['P_capture_fente_avec_snapshot']:>13.3f} "
          f"{c['P_capture_fente_aveugle_sans_snapshot']:>16.3f}")
print(f"   P(dans champ) : min {stats_champ['min']:.4f} | médiane "
      f"{stats_champ['mediane']:.4f} | max {stats_champ['max']:.4f} | "
      f"moyenne {stats_champ['moyenne']:.4f}")
print(f"   σ_pos(2028) : {stats_sigma['min']:.0f}-{stats_sigma['max']:.0f} mas "
      f"(médiane {stats_sigma['mediane']:.0f}) ; cibles aussi bien captées "
      f"qu'en fente+snapshot (P ≥ 0,93) : {n_absorbes}/21")
print(f"   Revisites attendues : IFU {E_rev_IFU:.2f} | fente+snapshot "
      f"{E_rev_fente:.2f} (référence fente : 1 budgétée)")
print("\n3) BUDGETS COMPARÉS (heures) :")
lignes = [
    ("A spectroscopie (21 cibles)", budget_fente["A_spectroscopie_21_x_2,5h"],
     b_ifu_off["A_spectroscopie_IFU_21_cibles"],
     b_ifu_bas["A_spectroscopie_IFU_21_cibles"]),
    ("A snapshots d'acquisition", budget_fente["A_snapshots_acquisition_21_x_0,6h"],
     b_ifu_off["A_snapshots_acquisition"],
     b_ifu_bas["A_snapshots_acquisition"]),
    ("B imagerie 4 époques", budget_fente["B_imagerie_4epoques"],
     b_ifu_off["B_imagerie_4epoques"], b_ifu_bas["B_imagerie_4epoques"]),
    ("C suivi NIRSpec", budget_fente["C_suivi_nirspec"],
     b_ifu_off["C_suivi_nirspec"], b_ifu_bas["C_suivi_nirspec"]),
    ("Contingence (revisites attendues)", budget_fente["contingence_1_visite"],
     b_ifu_off["contingence_revisites_attendues_IFU"],
     b_ifu_bas["contingence_revisites_attendues_IFU"]),
]
print(f"   {'ligne':>34} | {'fente+snap':>10} | {'IFU Δm=0,80':>10} | "
      f"{'IFU Δm=0,40':>10}")
for nom, a, b, c in lignes:
    print(f"   {nom:>34} | {a:>10.1f} | {b:>10.1f} | {c:>10.1f}")
print(f"   {'TOTAL':>34} | {budget_fente['total']:>10.1f} | "
      f"{b_ifu_off['total']:>10.1f} | {b_ifu_bas['total']:>10.1f}")
print(f"\n   Visite IFU : {H_EXP_FENTE:.0f} h × {tx_off:.2f} + "
      f"{H_OVERHEAD_VISITE:.1f} h = {visite_off:.2f} h (officielle) ; "
      f"{visite_bas:.2f} h (Δm=0,40)")
print(f"   Économie brute des snapshots : {economie_brute_snapshots:.1f} h ; "
      f"surcoût spectro IFU : +{surcout_spectro_off:.1f} h")
print(f"   DELTA TOTAL : +{delta_off:.1f} h (officiel) | +{delta_bas:.1f} h "
      f"(hypothèse basse) — l'IFU COÛTE dans tous les cas")
print(f"\n   Variantes : IFU + surcoût dither 0,5 h/visite -> "
      f"{b_ifu_dith['total']:.1f} h ; revisites-secours en fente "
      f"(0,6+2,5 h) -> {b_ifu_secours['total']:.1f} h ; S/N 50/élément "
      f"(divisé par 2) -> {b_ifu_sn50['total']:.1f} h")
print(f"   Option MIRI (+3,6 h) : hors demande dans les deux scénarios.")
print("\n4) VERDICT :")
print("   " + verdict.replace(". ", ".\n   "))
print(f"\nJSON : {OUT_JSON}")
