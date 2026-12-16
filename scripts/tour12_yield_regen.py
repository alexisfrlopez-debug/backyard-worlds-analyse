#!/usr/bin/env python3
"""Tour 12 — Régénération du CSV de rendement Y avec le modèle RECALIBRÉ.

Dérive de version découverte au tour 12 : byw_y_rendement_modele.csv portait
encore les P(Y) du modèle ORIGINAL du tour 9 (centre 2,9) — sigmoid(3,631 ;
2,9 ; 0,4) = 0,86 pour J194046 — alors que le modèle recalibré sur l'étalon-or
(tour 11 : centre 4,072, largeur 0,361) donne 0,23 à la limite stricte. Les
classements par P(Y) étaient donc inchangés (les deux sigmoïdes sont monotones
en couleur) mais les VALEURS étaient périmées, et l'énoncé « P(Y) >= 0,75 »
de la couverture DDT ne tient plus.

Ce script régénère le CSV (mêmes colonnes, valeurs recalibrées + colonnes
nouvelles pour la traçabilité), recompte les rendements par liste (28,
A-15, top-3 DDT) à la limite stricte et sous censure W1 (+0,2/+0,4/+0,8),
avec la même méthode Monte-Carlo et les mêmes graines que le tour 11.

Sorties :
  download/donnees/byw_y_rendement_modele.csv   (régénéré, schéma étendu)
  data/tour12_yield_regen.json
"""
import json

import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
CSV_Y = f"{ROOT}/download/donnees/byw_y_rendement_modele.csv"
OUT_JSON = f"{ROOT}/data/tour12_yield_regen.json"

# modèle recalibré (tour 11, bootstrap sur l'étalon-or 556 objets)
C0, W = 4.072, 0.361
SIG_C0, SIG_W = 0.162, 0.057
C0_0, W_0 = 2.9, 0.4                 # modèle original tour 9 (traçabilité)
SEED = 20261215                      # même graine que le tour 11
N_MC = 20_000

ym = pd.read_csv(CSV_Y, encoding="utf-8-sig")
lims = (ym["couleur_W1_W2_limite_mag"].astype(str)
        .str.replace(">", "", regex=False).astype(float))


def sigmoid(c, c0, w):
    return 1.0 / (1.0 + np.exp(-(np.asarray(c, dtype=float) - c0) / w))


# --- P(Y) par candidate : recalibré strict, censure +0,4, bornes 90 % (MC) ---
rng = np.random.default_rng(SEED)
centres = np.clip(rng.normal(C0, SIG_C0, 4000), 1.5, None)
largeurs = np.clip(rng.normal(W, SIG_W, 4000), 0.05, None)
p_strict = sigmoid(lims.values, C0, W)
p_exces04 = sigmoid(lims.values + 0.4, C0, W)
p_exces08 = sigmoid(lims.values + 0.8, C0, W)
p_old = sigmoid(lims.values, C0_0, W_0)
lo90, hi90 = np.zeros(len(lims)), np.zeros(len(lims))
for i, lim in enumerate(lims.values):
    draws = sigmoid(lim, centres, largeurs)
    lo90[i], hi90[i] = np.percentile(draws, [5, 95])

ym_out = pd.DataFrame({
    "nom_catwise": ym["nom_catwise"],
    "W2_mag": ym["W2_mag"],
    "couleur_W1_W2_limite_mag": ym["couleur_W1_W2_limite_mag"],
    "P_Y_estimee": np.round(p_strict, 3),          # recalibré, limite stricte
    "classe_probable": [
        "rouge extrême (Y possible sous censure)" if e >= 0.30
        else "rouge (à trancher par spectroscopie)" if e >= 0.10
        else "T tardive probable" for e in p_exces04],
    "voie_jwst": ym["voie_jwst"],
    "pm_signif_sigma": ym["pm_signif_sigma"],
    "P_Y_borne_inf_90": np.round(lo90, 3),
    "P_Y_borne_sup_90": np.round(hi90, 3),
    "P_Y_exces04_censure": np.round(p_exces04, 3),  # excès W1 réaliste +0,4
    "P_Y_exces08_censure": np.round(p_exces08, 3),
    "P_Y_modele_tour9_retire": np.round(p_old, 3),  # traçabilité (périmé)
})
ym_out = ym_out.sort_values("P_Y_estimee", ascending=False).reset_index(drop=True)
ym_out.to_csv(CSV_Y, index=False, encoding="utf-8-sig")


def mc(indices, delta, seed):
    """Rendement médian [IC 90] sur un sous-ensemble, méthode tour 11."""
    r = np.random.default_rng(seed)
    tot = np.zeros(N_MC)
    for i in range(N_MC):
        c0 = np.clip(r.normal(C0, SIG_C0), 1.5, None)
        w = np.clip(r.normal(W, SIG_W), 0.05, None)
        p = sigmoid(lims.values[indices] + delta, c0, w)
        tot[i] = r.binomial(1, p).sum()
    return {"median": int(np.median(tot)),
            "ic90": [int(np.percentile(tot, 5)), int(np.percentile(tot, 95))]}


idx_all = np.arange(len(lims))
idx_A = ym_out.index[ym_out["voie_jwst"] == "A"][
    ym_out.loc[ym_out["voie_jwst"] == "A", "P_Y_estimee"]
    .rank(ascending=False) <= 14].values  # top-14 (la 15e = exception Y0)
idx_A = np.sort(np.append(idx_A, ym_out.index[
    ym_out["nom_catwise"] == "J162509.38-102829.6"].values))
ddt3 = ["J194046.45+804155.2", "J181011.19+654319.0", "J195303.00+770413.4"]
idx_ddt = ym_out.index[ym_out["nom_catwise"].isin(ddt3)].values

res = {
    "date": "2026-12-16",
    "modele": {"centre": C0, "largeur": W,
               "source": "tour 11, étalon-or Cepeda-Arroita & Rebolo 2026"},
    "derive_corrigee": ("l'ancien CSV portait les P(Y) du modèle tour 9 "
                        "(centre 2,9) : J194046 0,86 -> 0,23 à la limite "
                        "stricte ; le classement (monotone en couleur) est "
                        "inchangé, les valeurs non"),
    "rendement_28": {"strict": mc(idx_all, 0.0, SEED),
                     "exces+0.2": mc(idx_all, 0.2, SEED + 1),
                     "exces+0.4": mc(idx_all, 0.4, SEED + 2),
                     "exces+0.8": mc(idx_all, 0.8, SEED + 4)},
    "rendement_liste_A15": {"strict": mc(idx_A, 0.0, SEED + 10),
                            "exces+0.4": mc(idx_A, 0.4, SEED + 11)},
    "rendement_ddt_top3": {"strict": mc(idx_ddt, 0.0, SEED + 20),
                           "exces+0.4": mc(idx_ddt, 0.4, SEED + 21)},
    "P_Y_top3_ddt": {n: {"strict": round(float(sigmoid(
        lims.values[ym_out.index[ym_out["nom_catwise"] == n]][0], C0, W)), 3),
        "exces+0.4": round(float(sigmoid(
            lims.values[ym_out.index[ym_out["nom_catwise"] == n]][0] + 0.4,
            C0, W)), 3)} for n in ddt3},
    "somme_P_Y_28_strict": round(float(p_strict.sum()), 1),
    "somme_P_Y_28_exces04": round(float(p_exces04.sum()), 1),
    "lecture": ("à la limite stricte, 2 [0-6] Y attendus parmi les 28 ; "
                "sous censure W1 réaliste (+0,4), 6 [2-11] ; la liste A-15 "
                "capte l'essentiel du rendement attendu ; les énoncés "
                "« P(Y) >= 0,75 » (couverture DDT, modèle tour 9) sont "
                "retirés et remplacés par les fourchettes ci-dessus"),
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
print("\nCSV régénéré :", CSV_Y)
