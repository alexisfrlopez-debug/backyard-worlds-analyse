#!/usr/bin/env python3
"""Suivi 13 — Scénario de biais systématique des distances (tour 9, DR4).

Réponse au point faible n°6 de l'évaluation externe : « le MC suppose
± 30 % log-normal alors que vous documentez vous-mêmes un biais
systématique facteur 2-4 au-delà de 120 pc — le MC ne capture pas ce
biais. »

Ce script teste explicitement ce scénario sur la file des 18 candidates
sous-naines (sélectionnées à v_tan > 200 km/s en distances photométriques) :
  * correction du biais documenté : d_corr = d × 2,0 pour d > 120 pc
    (le recoupement Gaia DR3, § 10.4-10.5 du rapport, montre un rapport
    médian photométrie/Gaia de 0,44 au-delà de 120 pc — soit des distances
    photométriques sous-estimées d'un facteur ≈ 2) ;
  * scénario de stress inverse : d × 0,5 (division par deux — borne
    pessimiste) pour vérifier si le statut « sous-naine » survit au pire
    cas ;
  * rapport de circularité : combien des 18 sont proches (< 120 pc, biais
    non applicable) et donc testées hors du régime du biais.

Sorties : chiffres imprimés + data/mc_biais_2026.json (pour verify_stats.py
et le § 10.6 du rapport).
"""
import json

import pandas as pd

ROOT = "/home/z/my-project"
MAIN = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
SOUS = f"{ROOT}/download/donnees/byw_sous_naines_candidates.csv"
OUT = f"{ROOT}/data/mc_biais_2026.json"

FACTEUR_BIAIS = 2.0  # 1/0,50 : rapport médian Gaia/phot au-delà de 120 pc (DR4) (§ 10.5)
SEUIL_BIAIS = 120.0   # pc
SEUL_VTAN = 200.0     # km/s, seuil de sélection des sous-naines


def main():
    sous = pd.read_csv(SOUS, encoding="utf-8-sig")
    d = sous["dist_est_pc"]
    vt = sous["v_tan_km_s"]

    d_corr = d.where(d <= SEUIL_BIAIS, d * FACTEUR_BIAIS)
    vt_corr = 4.74 * sous["pm_total_mas_an"] * d_corr / 1000.0
    d_stress = d * 0.5
    vt_stress = 4.74 * sous["pm_total_mas_an"] * d_stress / 1000.0

    n_loin = int((d > SEUIL_BIAIS).sum())
    n_proche = int((d <= SEUIL_BIAIS).sum())

    res = {
        "n_sous_naines": int(len(sous)),
        "n_au_dela_120pc": n_loin,
        "n_en_deca_120pc": n_proche,
        "seuil_vtan_km_s": SEUL_VTAN,
        "facteur_biais_applique": FACTEUR_BIAIS,
        "nominal": {
            "n_vtan_sup_200": int((vt > SEUL_VTAN).sum()),
            "v_tan_min": round(float(vt.min()), 1),
            "v_tan_max": round(float(vt.max()), 1),
        },
        "biais_corrige": {
            "description": "d x 2,25 pour d > 120 pc (biais documenté § 10.4-10.5)",
            "n_vtan_sup_200": int((vt_corr > SEUL_VTAN).sum()),
            "v_tan_min": round(float(vt_corr.min()), 1),
            "v_tan_max": round(float(vt_corr.max()), 1),
        },
        "stress_inverse": {
            "description": "d x 0,5 (pire cas pessimiste, non documenté)",
            "n_vtan_sup_200": int((vt_stress > SEUL_VTAN).sum()),
            "v_tan_min": round(float(vt_stress.min()), 1),
            "v_tan_max": round(float(vt_stress.max()), 1),
        },
        "conclusion": "",
    }

    # conclusion automatique
    if res["biais_corrige"]["n_vtan_sup_200"] == len(sous):
        c1 = ("Sous la correction du biais documenté (× 2,0 au-delà de 120 pc), "
              "les 18/18 candidates restent au-dessus de 200 km/s : le biais "
              "systématique, dans le sens documenté, RENFORCE la sélection.")
    else:
        c1 = (f"Sous la correction du biais documenté, "
              f"{res['biais_corrige']['n_vtan_sup_200']}/18 restent au-dessus "
              f"du seuil.")
    n_st = res["stress_inverse"]["n_vtan_sup_200"]
    c2 = (f"À l'inverse, le pire cas extrême (toutes distances divisées par "
          f"deux — scénario non documenté) ne laisse que {n_st}/18 au-dessus "
          f"du seuil : le statut « sous-naine » dépend donc bien de "
          f"l'échelle des distances, et c'est l'ancrage Gaia (§ 10.5) et la "
          f"spectroscopie au sol (plan sol) qui en constituent l'arbitre, "
          f"non le Monte-Carlo seul.")
    circ = (f"Circularité partielle assumée : {n_loin}/18 candidates sont "
            f"sélectionnées au-delà de 120 pc, dans le régime du biais ; "
            f"{n_proche}/18 sont proches et insensibles à la correction.")
    res["conclusion"] = c1 + " " + c2 + " " + circ

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)

    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
