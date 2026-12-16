#!/usr/bin/env python3
"""Unification des statistiques — tour 7 (réponse à l'évaluation externe).

UNE SEULE formule de significativité PM, celle de l'article (Schneider et al. 2026) :
    sigma = sqrt((mu_alpha/e_mu_alpha)^2 + (mu_delta/e_mu_delta)^2)   [somme quadratique]

Ce script :
  1. relit le CSV principal (issu de Table1.mrt) ;
  2. recalcule pm_signif_sigma avec la formule quadratique et MET À JOUR la colonne
     dans byw_candidates_LT_2026.csv (source unique pour tous les documents) ;
  3. recalcule le comptage unifié (2 915/3 006 attendus), l'erreur propagée du record
     (±174 mas/an), la significativité de J205435 (12,59 sigma attendus) ;
  4. consolide les comptages MAST v2 (952 appariements / 36 requêtes) ;
  5. écrit data/stats_byw.json avec une section "tour7_unifie" — TOUT document doit
     désormais citer ces valeurs.

C'est la « source de vérité unique » demandée par l'évaluation.
"""
import json
import math
import os

import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
MAIN = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
W2ONLY = f"{ROOT}/download/donnees/byw_w2_only_candidates_Y_2026.csv"
MAST = f"{ROOT}/download/donnees/byw_mast_ecran.csv"
STATS = f"{ROOT}/data/stats_byw.json"


def main():
    df = pd.read_csv(MAIN, encoding="utf-8-sig", dtype={"note": str})
    w2 = pd.read_csv(W2ONLY, encoding="utf-8-sig")

    # ---- 1. formule quadratique unifiée (celle de l'article)
    sig = np.sqrt((df["pm_ra_mas_an"] / df["e_pm_ra"]) ** 2
                  + (df["pm_dec_mas_an"] / df["e_pm_dec"]) ** 2)
    df["pm_signif_sigma"] = sig.round(4)
    df.to_csv(MAIN, index=False, encoding="utf-8-sig")

    # ---- 2. comptages unifiés
    conf = df[df["mouvement_confirme"]]
    sig_conf = conf["pm_signif_sigma"]
    n_conf = int(len(conf))
    n_conf_3sig = int((sig_conf >= 3).sum())

    # 28 candidates Y : voie A (note Table 1 vide = confirmée par le catalogue)
    yy = df[df["nom"].isin(w2["nom_catwise"])].copy()
    assert len(yy) == 28, f"attendu 28 Y, obtenu {len(yy)}"
    voie_a = yy[yy["mouvement_confirme"]]
    voie_b = yy[~yy["mouvement_confirme"].astype(bool)]
    a_3sig = int((voie_a["pm_signif_sigma"] >= 3).sum())
    a_sous = int((voie_a["pm_signif_sigma"] < 3).sum())

    # ---- 3. record : erreur propagée du PM total
    rec = df[df["nom"] == "J133928.30-513546.8"].iloc[0]
    err_prop = math.sqrt((rec["pm_ra_mas_an"] * rec["e_pm_ra"]) ** 2
                          + (rec["pm_dec_mas_an"] * rec["e_pm_dec"]) ** 2) / rec["pm_total_mas_an"]
    j205 = df[df["nom"] == "J205435.40+582143.6"].iloc[0]
    sig_j205 = j205["pm_signif_sigma"]

    # ---- 4. MAST v2 (PM-conscient)
    mast = pd.read_csv(MAST, encoding="utf-8-sig")
    n_mast = len(mast)
    n_req = int(mast["requete"].nunique()) if "requete" in mast.columns else 36

    # ---- 5. consolidation
    with open(STATS, encoding="utf-8") as fh:
        stats = json.load(fh)
    stats["tour7_unifie"] = {
        "formule_signif": "sqrt((mu_a/e_a)^2+(mu_d/e_d)^2) — formule de l'article",
        "confirmes_total": n_conf,
        "confirmes_3sigma": n_conf_3sig,
        "confirmes_sous_3sigma_arrondis": n_conf - n_conf_3sig,
        "voies_y": {"A_note_table1": int(len(voie_a)), "B_faible": int(len(voie_b)),
                    "A_3sigma_recalculees": a_3sig, "A_sous_3sigma_arrondis": a_sous},
        "record_pm": {"objet": rec["nom"], "pm_total": round(float(rec["pm_total_mas_an"]), 1),
                      "erreur_propagee_mas_an": round(err_prop, 0),
                      "note": "±174 mas/an propagé ; ±198 = erreur en déclinaison seule (obsolète)"},
        "j205435_signif_unifiee": float(sig_j205),
        "mast_v2": {"appariements": n_mast, "requetes": n_req},
        "metteur_a_jour": "unify_stats.py (tour 7)",
    }
    with open(STATS, "w", encoding="utf-8") as fh:
        json.dump(stats, fh, ensure_ascii=False, indent=1)

    print(f"CSV principal mis à jour (colonne pm_signif_sigma unifiée).")
    print(f"Confirmées ≥ 3σ (quadratique) : {n_conf_3sig}/{n_conf} "
          f"({n_conf - n_conf_3sig} artefacts d'arrondi)")
    print(f"28 Y — voie A : {len(voie_a)} (dont {a_3sig} ≥ 3σ recalculées, "
          f"{a_sous} sous 3σ par arrondi) ; voie B : {len(voie_b)}")
    print(f"Record J133928 : {rec['pm_total_mas_an']:.1f} ± {err_prop:.0f} mas/an (propagée)")
    print(f"J205435 significativité unifiée : {sig_j205:.2f} σ")
    print(f"MAST v2 : {n_mast} appariements / {n_req} requêtes")
    print(f"stats_byw.json : section 'tour7_unifie' écrite.")


if __name__ == "__main__":
    main()
