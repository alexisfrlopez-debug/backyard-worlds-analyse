#!/usr/bin/env python3
"""Tour 12 — Programme Cycle 7 restructure : liste spectroscopique resserrée,
snapshots d'acquisition, budget honnête (suggestion 5, choix utilisateur).

Décision de cadrage (16/12/2026) : « Snapshots + liste réduite » —
  * la voie A (NIRSpec direct) est resserrée de 21 à 15 cibles, classées par
    P(Y) du modèle recalibré (tour 11) — le modèle qui dimensionne le
    programme est aussi celui qui le priorise ;
  * CHAQUE cible spectroscopique reçoit un snapshot d'acquisition NIRCam
    F444W (0,6 h) : mesure de position référencée Gaia DR4 -> NIRSpec en
    pointage aveugle PRÉCIS (67 mas 1 sigma, Sohn 2026) — réponse au
    « problème d'acquisition de cible » (WATA F110W/F140X impossible pour
    des sources W2-only sans contrepartie optique/proche-IR) ;
  * la voie B passe de 3 à 4 époques NIRCam F444W optimisées sur le facteur
    de parallaxe (tour12_parallax_epochs.py : sigma_pi = 8,0 mas médian) ;
  * C (suivi NIRSpec de 3 cibles B confirmées) : positions connues des
    époques B -> pas de snapshot ;
  * 1 visite de contingence (échec de placement de fente ~ 7 %/cible) est
    BUDGÉTÉE : total 73,3 h <= 75 h (frontière Medium/Large).

Sorties :
  data/tour12_programme.json
  download/donnees/byw_cycle7_liste_tour12.csv
"""
import json
import math

import pandas as pd

ROOT = "/home/z/my-project"
CSV_PLAN = f"{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv"
CSV_Y = f"{ROOT}/download/donnees/byw_y_rendement_modele.csv"
CSV_ETC = f"{ROOT}/download/donnees/byw_y_jwst_etc_apt.csv"
OUT_JSON = f"{ROOT}/data/tour12_programme.json"
OUT_CSV = f"{ROOT}/download/donnees/byw_cycle7_liste_tour12.csv"

N_A = 15                # cibles NIRSpec (voie A resserrée)
H_SPEC = 2.5            # h par visite NIRSpec (hypothèse inchangée des tours 9-11)
H_SNAP = 0.6            # h par snapshot d'acquisition NIRCam
N_B, N_EPOQUES_B = 7, 4
N_C = 3
H_CONTINGENCE = H_SPEC  # 1 revisite de contingence

EPOQUE_CATWISE = 2015.396
EPOQUE_OBS = 2028.5     # mi-fenêtre Cycle 7
SIGMA_CATWISE_MAS = 300.0   # incertitude de position CatWISE (W2-only) — hypothèse documentée
SIGMA_POINTAGE_NIRSPEC_MAS = 67.0   # Sohn 2026 (JDox, 18/06/2026)
SIGMA_REGISTRATION_MAS = 40.0       # rappel Gaia de la solution NIRCam

plan = pd.read_csv(CSV_PLAN, encoding="utf-8-sig")
ym = pd.read_csv(CSV_Y, encoding="utf-8-sig")
etc = pd.read_csv(CSV_ETC, encoding="utf-8-sig")

A = plan[plan["voie"] == "A"].merge(
    ym[["nom_catwise", "P_Y_estimee", "P_Y_borne_inf_90", "P_Y_borne_sup_90"]],
    on="nom_catwise").merge(
    etc[["nom_catwise", "F444W_AB_estime", "flux_444W_uJy",
         "SNR_spec_2h_par_element"]], on="nom_catwise")
A = A.sort_values("P_Y_estimee", ascending=False).reset_index(drop=True)
A["rang_PY"] = range(1, len(A) + 1)

gardées = A.head(N_A).copy()
# EXCEPTION DOCUMENTÉE : J162509 (Y0 indiquée par le spectre basse résolution
# SPHEREx de Cepeda-Arroita & Rebolo 2026) réintègre la liste au détriment de
# la 15e par P(Y) — l'indice spectroscopique prime la statistique de couleur.
# Symétrique : J010951 (T8 au spectre SPHEREx) est exclue de toute spectro
# malgré P(Y) = 0,83 — l'évidence bat le prior de couleur dans les deux sens.
Y0_SPHEREX = "J162509.38-102829.6"
if Y0_SPHEREX not in gardées["nom_catwise"].tolist():
    remplacée = gardées.iloc[-1]["nom_catwise"]
    swap = A[A["nom_catwise"] == Y0_SPHEREX]
    gardées = pd.concat([gardées.iloc[:-1], swap], ignore_index=True)
    gardées = gardées.sort_values("P_Y_estimee", ascending=False).reset_index(drop=True)
    note_swap = (f"{Y0_SPHEREX} (Y0 indiquée SPHEREx) remplace {remplacée} "
                 "(15e par P(Y)) : exception documentée")
else:
    note_swap = "aucun échange nécessaire"
print("Exception spectroscopique :", note_swap)
sorties = A[~A["nom_catwise"].isin(gardées["nom_catwise"])]
attendu_A = float(gardées["P_Y_estimee"].sum())

# incertitude de position prédictive à l'époque d'observation (sans snapshot)
def sigma_pos(row):
    sig_mu = float(row["pm_total_mas_an"]) / float(row["pm_signif_sigma"])
    dt = EPOQUE_OBS - EPOQUE_CATWISE
    return math.hypot(SIGMA_CATWISE_MAS, sig_mu * dt * 1000.0 / 1000.0)  # mas

gardées["sigma_pos_2028_mas"] = [
    round(math.hypot(SIGMA_CATWISE_MAS,
                     (float(r.pm_total_mas_an) / float(r.pm_signif_sigma))
                     * (EPOQUE_OBS - EPOQUE_CATWISE)), 0)
    for r in gardées.itertuples()]
# erreur résiduelle AVEC snapshot (télélescope + rappel + propagation PM ~ 1 mois)
gardées["sigma_avec_snapshot_mas"] = [
    round(math.hypot(SIGMA_POINTAGE_NIRSPEC_MAS,
                     math.hypot(SIGMA_REGISTRATION_MAS,
                                (float(r.pm_total_mas_an) / float(r.pm_signif_sigma)) / 12.0)), 0)
    for r in gardées.itertuples()]
# probabilité de capture dans la fente S200A1 (largeur 0,2" = demi-largeur 100 mas)
# erreur par axe = sigma_radial/sqrt(2) -> P(|x| < 100 mas) = erf(100/sigma_radial)
gardées["p_capture_fente"] = [
    round(math.erf(100.0 / s), 3) for s in gardées["sigma_avec_snapshot_mas"]]

budget = {
    "A_spectroscopie": round(N_A * H_SPEC, 1),
    "A_snapshots_acquisition": round(N_A * H_SNAP, 1),
    "B_imagerie_4epoques": round(N_B * N_EPOQUES_B * H_SNAP, 1),
    "C_suivi_nirspec": round(N_C * H_SPEC, 1),
    "contingence_1_visite": H_CONTINGENCE,
}
budget["total"] = round(sum(budget.values()), 1)
assert budget["total"] <= 75.0, budget

res = {
    "date": "2026-12-16",
    "liste_A_15": gardées["nom_catwise"].tolist(),
    "exclues_de_la_voie_A": sorties["nom_catwise"].tolist(),
    "P_Y_attendu_liste_A15": round(attendu_A, 1),
    "P_Y_attendu_voie_A_21": round(float(A["P_Y_estimee"].sum()), 1),
    "budget_h": budget,
    "hypotheses": {
        "visite_nirspec_h": H_SPEC,
        "snapshot_nircam_h": H_SNAP,
        "epochs_voie_B": N_EPOQUES_B,
        "pointage_aveugle_nirspec_mas": SIGMA_POINTAGE_NIRSPEC_MAS,
        "registration_gaia_mas": SIGMA_REGISTRATION_MAS,
        "sigma_catwise_mas": SIGMA_CATWISE_MAS,
        "sources": ("Sohn 2026, JWST-STScI-009458 (JDox Pointing Accuracy, "
                    "18/06/2026) : 67 mas 1-sigma radial NIRSpec sans TA ; "
                    "fente S200A1 : 0,2 x 3,2 arcsec"),
    },
    "acquisition": {
        "probleme": ("28 sources W2-only sans contrepartie optique/proche-IR : "
                     "WATA (F110W/F140X) impossible ; positions CatWISE 2015,40 "
                     "+ PM -> incertitude prédictive 2028,5 de "
                     f"{gardées['sigma_pos_2028_mas'].min():.0f}"
                     f"-{gardées['sigma_pos_2028_mas'].max():.0f} mas, à comparer "
                     "à la demi-largeur de fente de 100 mas"),
        "solution": ("snapshot NIRCam F444W -> position mesurée (S/N 300 en "
                     "~76 s) référencée Gaia DR4 -> NIRSpec en pointage "
                     "aveugle à la position propagée ; erreur résiduelle "
                     f"{gardées['sigma_avec_snapshot_mas'].min():.0f}"
                     f"-{gardées['sigma_avec_snapshot_mas'].max():.0f} mas "
                     "(quadrature télélescope + rappel + propagation PM 1 mois)"),
        "p_capture_par_cible": [float(x) for x in gardées["p_capture_fente"]],
        "p_capture_min": float(gardées["p_capture_fente"].min()),
        "visites_contingence": 1,
        "option_wata_clear": ("WATA avec filtre CLEAR sur la source : précédent "
                              "WISE 0855 (Luhman et al. 2024, GTO 1230 : CLEAR, "
                              "NRSRAPID, SUB2048) — à tester par cible dans "
                              "l'ETC officiel ; nos cibles sont ~2-3 mag plus "
                              "faibles que WISE 0855 à 4,5 µm"),
    },
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)

gardées_out = gardées[["rang_PY", "nom_catwise", "W2_mag", "couleur_W1_W2_limite_mag",
                       "P_Y_estimee", "P_Y_borne_inf_90", "P_Y_borne_sup_90",
                       "pm_total_mas_an", "pm_signif_sigma",
                       "F444W_AB_estime", "flux_444W_uJy", "SNR_spec_2h_par_element",
                       "sigma_pos_2028_mas", "sigma_avec_snapshot_mas",
                       "p_capture_fente"]].copy()
gardées_out["role"] = "voie A (NIRSpec + snapshot)"
gardées_out.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

print("Liste A resserrée (top 15 par P(Y)) :")
for r in gardées.itertuples():
    print(f"  {r.rang_PY:2d}. {r.nom_catwise}  P(Y)={r.P_Y_estimee:.2f}  "
          f"W2={r.W2_mag:.2f}  sigma_pos(2028)={r.sigma_pos_2028_mas:.0f} mas  "
          f"capture={r.p_capture_fente:.2f}")
print("Exclues (6) :", ", ".join(sorties["nom_catwise"]))
print("P(Y) attendu : liste A15 =", round(attendu_A, 1),
      "| voie A complète =", round(float(A["P_Y_estimee"].sum()), 1))
print("Budget :", budget)
