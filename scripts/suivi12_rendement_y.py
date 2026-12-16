#!/usr/bin/env python3
"""Suivi 12 — Modèle de rendement des 28 candidates W2-only (tour 7).

Réponse à la suggestion de l'évaluation externe : « Chiffrez le rendement
attendu : sur 28 candidates W2-only, combien sont probablement Y vs T
tardives ? Un petit modèle de couleurs/SED renforce l'argumentaire
scientifique bien plus qu'un empilement de "potentiellement". »

Méthode — modèle logistique heuristique, transparent et volontairement
conservateur :
  * observable : la limite BASSE de couleur W1-W2 (2,47 à 3,63) — la vraie
    couleur est SUPERIEURE ou égale à cette limite (W1 non détecté) ;
  * repères de la littérature : les T les plus tardives (T8-T9) ont
    W1-W2 ≈ 2,0-2,4 ; les naines Y connues de WISE ont W1-W2 ≈ 2,6-3,8
    (Cushing et al. 2011 ; Kirkpatrick et al. 2019 ; Schneider et al.
    2026 pour la population du catalogue lui-même) ;
  * P(Y) = sigmoide((c_limite - 2,9) / 0,4), centre posé à mi-chemin entre
    la queue rouge des T (≈ 2,4) et le domaine établi des Y (≈ 3,4) ;
  * classes : P ≥ 0,70 « Y probable » ; 0,50 ≤ P < 0,70 « Y/T tardive —
    à trancher par spectroscopie » ; P < 0,50 « T tardive probable » ;
  * le rendement attendu est la somme des P(Y) — un nombre, pas un
    empilement d'adverbes.

Limites documentées : la limite de couleur est une borne inférieure (donc
P(Y) est prudent) ; une faible métallicité peut aussi rougir W1-W2 (les
sous-naines T existent dans le catalogue, § 10.2 du rapport) — seule la
spectroscopie (le programme proposé) tranche.

Sortie : download/donnees/byw_y_rendement_modele.csv
"""
import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
W2ONLY = f"{ROOT}/download/donnees/byw_w2_only_candidates_Y_2026.csv"
PLAN = f"{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv"
OUT = f"{ROOT}/download/donnees/byw_y_rendement_modele.csv"

CENTRE, LARGEUR = 2.9, 0.4


def p_y(c_lim):
    return 1.0 / (1.0 + np.exp(-(c_lim - CENTRE) / LARGEUR))


w = pd.read_csv(W2ONLY, encoding="utf-8-sig")
plan = pd.read_csv(PLAN, encoding="utf-8-sig")
voies = plan.set_index("nom_catwise")["voie"].to_dict()
sigs = plan.set_index("nom_catwise")["pm_signif_sigma"].to_dict()

rows = []
for _, r in w.iterrows():
    c = float(str(r["couleur_W1_W2_limite_mag"]).lstrip(">"))
    p = p_y(c)
    if p >= 0.70:
        classe = "Y probable"
    elif p >= 0.50:
        classe = "Y / T tardive (spectroscopie requise)"
    else:
        classe = "T tardive probable"
    rows.append({
        "nom_catwise": r["nom_catwise"],
        "W2_mag": r["W2_mag"],
        "couleur_W1_W2_limite_mag": r["couleur_W1_W2_limite_mag"],
        "P_Y_estimee": round(float(p), 3),
        "classe_probable": classe,
        "voie_jwst": voies.get(r["nom_catwise"], ""),
        "pm_signif_sigma": round(sigs.get(r["nom_catwise"], np.nan), 2),
    })
out = pd.DataFrame(rows).sort_values("P_Y_estimee", ascending=False)
out.to_csv(OUT, index=False, encoding="utf-8-sig")

n_y = int((out["classe_probable"] == "Y probable").sum())
n_lim = int((out["classe_probable"] == "Y / T tardive (spectroscopie requise)").sum())
n_t = int((out["classe_probable"] == "T tardive probable").sum())
attendu = out["P_Y_estimee"].sum()
# incertitude binomiale approximative sur le nombre attendu
sigma = np.sqrt((out["P_Y_estimee"] * (1 - out["P_Y_estimee"])).sum())

print(f"Modèle de rendement (28 candidates W2-only) : {OUT}")
print(f"  Y probables (P ≥ 0,70)          : {n_y}")
print(f"  Y/T tardives à trancher (0,5-0,7): {n_lim}")
print(f"  T tardives probables (P < 0,50)  : {n_t}")
print(f"  Rendement attendu en naines Y     : {attendu:.1f} ± {sigma:.1f} "
      f"sur 28 candidates")
print(f"  Par voie JWST : A = "
      f"{int((out['voie_jwst'] == 'A').sum())} candidates, B = "
      f"{int((out['voie_jwst'] == 'B').sum())} ; rendement moyen voie A = "
      f"{out[out['voie_jwst'] == 'A']['P_Y_estimee'].mean():.2f}, voie B = "
      f"{out[out['voie_jwst'] == 'B']['P_Y_estimee'].mean():.2f}")
print("Références-seuils : T8-T9 ≈ 2,0-2,4 ; Y ≈ 2,6-3,8 "
      "(Cushing et al. 2011 ; Kirkpatrick et al. 2019)")
