#!/usr/bin/env python3
"""Tour 17 — Rétablissement de la voie A à 21 cibles (directive A de la 5e
évaluation indépendante, 16/12/2026).

Contexte : le resserrement de la voie A de 21 à 15 cibles (12e tour) était
justifié par une frontière Medium/Large de 75 h — un barème PÉRIMÉ. Depuis
l'appel du Cycle 6, les catégories JWST GO sont (JDox « JWST General
Observer (GO) Proposals », publié 20/07/2026, consulté le 16/12/2026) :
Very Small ≤ 20 h · Small > 20–≤ 50 h · Medium > 50–≤ 130 h (accès exclusif
12 mois, 5 pages) · Large > 130 h. Un budget de 91,9 h (95,5 h avec l'option
MIRI) reste en catégorie Medium : les 6 cibles sacrifiées le sont pour rien.

Ce script produit la liste spectroscopique COMPLÈTE des 21 cibles à
mouvement confirmé (l'exception J162509 devient inutile : les 21 sont dans
la voie A), les probabilités de capture restant celles du 12e tour
(snapshot + pointage aveugle).

Sorties :
  data/tour17_programme.json
  download/donnees/byw_cycle7_liste_tour17.csv
"""
import json
import math

import pandas as pd

ROOT = "/home/z/my-project"
CSV_PLAN = f"{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv"
CSV_Y = f"{ROOT}/download/donnees/byw_y_rendement_modele.csv"
CSV_ETC = f"{ROOT}/download/donnees/byw_y_jwst_etc_apt.csv"
OUT_JSON = f"{ROOT}/data/tour17_programme.json"
OUT_CSV = f"{ROOT}/download/donnees/byw_cycle7_liste_tour17.csv"

N_A = 21                # TOUTES les cibles NIRSpec confirmées (≥ 3σ)
H_SPEC = 2.5            # h par visite NIRSpec (hypothèse inchangée des tours 9-12)
H_SNAP = 0.6            # h par snapshot d'acquisition NIRCam
N_B, N_EPOQUES_B = 7, 4
N_C = 3
H_CONTINGENCE = H_SPEC  # 1 revisite de contingence
H_MIRI = 1.2            # option D : 3 plus rouges

EPOQUE_CATWISE = 2015.396
EPOQUE_OBS = 2028.5
SIGMA_CATWISE_MAS = 300.0
SIGMA_POINTAGE_NIRSPEC_MAS = 67.0   # Sohn 2026 (JDox Pointing Accuracy, 18/06/2026)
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
assert len(A) == N_A, len(A)

gardées = A.copy()
attendu_A = float(gardées["P_Y_estimee"].sum())

gardées["sigma_pos_2028_mas"] = [
    round(math.hypot(SIGMA_CATWISE_MAS,
                     (float(r.pm_total_mas_an) / float(r.pm_signif_sigma))
                     * (EPOQUE_OBS - EPOQUE_CATWISE)), 0)
    for r in gardées.itertuples()]
gardées["sigma_avec_snapshot_mas"] = [
    round(math.hypot(SIGMA_POINTAGE_NIRSPEC_MAS,
                     math.hypot(SIGMA_REGISTRATION_MAS,
                                (float(r.pm_total_mas_an) / float(r.pm_signif_sigma)) / 12.0)), 0)
    for r in gardées.itertuples()]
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
budget["option_MIRI_D"] = round(3 * H_MIRI, 1)
budget["total_avec_MIRI"] = round(budget["total"] + 3 * H_MIRI, 1)
assert 50.0 < budget["total"] <= 130.0, budget   # catégorie Medium (JDox Cycle 6)

res = {
    "date": "2026-12-16",
    "motif": ("barème Cycle 1-5 « Medium > 25-75 h » périmé ; Cycle 6 (JDox, "
              "20/07/2026) : Medium > 50-130 h — la voie A revient à 21 cibles, "
              "les 6 sacrifiées au 12e tour réintégrées pour rien qu'elles "
              "n'avaient été exclues"),
    "categorie_jwst_cycle6": {
        "very_small": "≤ 20 h", "small": "> 20–≤ 50 h",
        "medium": "> 50–≤ 130 h (12 mois d'accès exclusif, 5 pages)",
        "large": "> 130 h",
        "source": ("JDox « JWST General Observer (GO) Proposals », publié "
                   "20/07/2026, consulté le 16/12/2026 : "
                   "jwst-docs.stsci.edu/jwst-opportunities-and-policies/"
                   "jwst-call-for-proposals-for-cycle-6/jwst-proposal-types-"
                   "and-categories/jwst-general-observer-go-proposals"),
    },
    "liste_A_21": gardées["nom_catwise"].tolist(),
    "P_Y_attendu_liste_A21": round(attendu_A, 2),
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
                    "fente S200A1 : 0,2 × 3,2 arcsec"),
    },
    "acquisition": {
        "p_capture_min": float(gardées["p_capture_fente"].min()),
        "p_capture_mediane": float(gardées["p_capture_fente"].median()),
        "visites_contingence": 1,
    },
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)

gardées["role"] = "voie A (NIRSpec + snapshot)"
gardées[["rang_PY", "nom_catwise", "W2_mag", "couleur_W1_W2_limite_mag",
         "P_Y_estimee", "P_Y_borne_inf_90", "P_Y_borne_sup_90",
         "pm_total_mas_an", "pm_signif_sigma",
         "F444W_AB_estime", "flux_444W_uJy", "SNR_spec_2h_par_element",
         "sigma_pos_2028_mas", "sigma_avec_snapshot_mas",
         "p_capture_fente", "role"]].to_csv(OUT_CSV, index=False,
                                            encoding="utf-8-sig")

print("Liste A complète (21 cibles confirmées ≥ 3σ) :")
for r in gardées.itertuples():
    print(f"  {r.rang_PY:2d}. {r.nom_catwise}  P(Y)={r.P_Y_estimee:.2f}  "
          f"W2={r.W2_mag:.2f}  capture={r.p_capture_fente:.2f}")
print("Exclues de la spectroscopie : J010951 (T8 au spectre SPHEREx, voie B)")
print("P(Y) attendu voie A 21 :", round(attendu_A, 2))
print("Budget :", json.dumps(budget, ensure_ascii=False))
print("Catégorie : Medium (> 50–≤ 130 h, accès exclusif 12 mois, 5 pages)")
