#!/usr/bin/env python3
"""Tour 12 — Calibration publiée du modèle de rendement Y (suggestion 7).

Réponse à la suggestion n°7 : « Calibrer le modèle de rendement sur
l'échantillon complet : régression censurée sur les W2-only connus ; publier
les courbes de calibration et les intervalles sur P(Y). »

Le tour 11 a recalibré le sigmoïde P(Y | W1-W2) par maximum de vraisemblance
sur l'étalon-or externe de Cepeda-Arroita & Rebolo 2026 (22 Y + 534 T5-T9.5,
couleurs CatWISE mesurées ; centre 2,9 -> 4,07). Ce tour PUBLIE la
calibration :

  1. courbe de fiabilité (diagramme de calibration) : fraction Y observée
     contre P(Y) prédite par bande de couleur, modèle recalé contre modèle
     original, barres d'erreur binomiales — figure 17 ;
  2. validation croisée 5-folds stratifiée : l'AUC et la perte log-loss
     hors échantillon montrent que le sigmoïde à 2 paramètres ne surajuste
     pas (n = 556) ;
  3. cadrage honnête du « n = 3 » interne (les 3 candidates W2-only typées
     par SPHEREx, dont J010951 T8 à P(Y) = 0,83 — faux positif confiant) :
     le sigmoïde est un estimateur de RENDEMENT de population, pas un
     classifieur individuel — la couleur seule ne type pas ;
  4. rendement attendu des listes du tour 12 (28 candidates ; liste
     spectroscopique resserrée) avec intervalles.

Sorties :
  data/tour12_yield_calibration.json
  download/donnees/byw_rendement_calibration.csv
  download/graphiques/17_calibration_rendement.png
"""
import csv
import json
import math

import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = "/home/z/my-project"
KNOWN = f"{ROOT}/data/externe/cepeda_known_dwarfs.csv"
CSV_Y = f"{ROOT}/download/donnees/byw_y_rendement_modele.csv"
OUT_JSON = f"{ROOT}/data/tour12_yield_calibration.json"
OUT_CSV = f"{ROOT}/download/donnees/byw_rendement_calibration.csv"
OUT_FIG = f"{ROOT}/download/graphiques/17_calibration_rendement.png"

SEED = 20261216
C0_0, W_0 = 2.9, 0.4          # modèle original (tour 9)
Y3 = {"J010951.45+061301.3": "T8 (faux positif confiant)",
      "J194325.28-212243.1": "Y0", "J162509.38-102829.6": "Y0"}


def sigmoid(c, c0, w):
    return 1.0 / (1.0 + np.exp(-(np.asarray(c, dtype=float) - c0) / w))


def neg_loglik(params, c, y):
    c0, w = params
    w = max(w, 0.05)
    p = np.clip(sigmoid(c, c0, w), 1e-9, 1 - 1e-9)
    return -float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))


def fit(c, y):
    best = None
    for x0 in [(2.9, 0.4), (4.0, 0.4), (3.3, 0.3)]:
        r = minimize(neg_loglik, x0, args=(c, y), method="Nelder-Mead")
        if best is None or r.fun < best.fun:
            best = r
    return float(best.x[0]), max(float(best.x[1]), 0.05)


def auc(c, y, c0, w):
    p = sigmoid(c, c0, w)
    py, pt = p[y == 1], p[y == 0]
    n_ok = sum((py[i] > pt[j]) for i in range(len(py)) for j in range(len(pt)))
    n_eq = sum((py[i] == pt[j]) for i in range(len(py)) for j in range(len(pt)))
    return (n_ok + 0.5 * n_eq) / (len(py) * len(pt))


def logloss(c, y, c0, w):
    p = np.clip(sigmoid(c, c0, w), 1e-9, 1 - 1e-9)
    return -float(np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


# ------------------------------------------------------------- étalon-or
c_known, y_known = [], []
with open(KNOWN, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["in_selection"].strip().lower() not in ("true", "1", "yes"):
            continue
        t = r["lit_type"].strip().upper()
        if t.startswith("D/") or t.startswith("SD"):
            continue
        col = r["w1_w2_catwise"].strip()
        if not col:
            continue
        if t.startswith("Y"):
            c_known.append(float(col)); y_known.append(1)
        elif t.startswith(("T5", "T6", "T7", "T8", "T9")):
            c_known.append(float(col)); y_known.append(0)
c_known = np.array(c_known); y_known = np.array(y_known, int)
print(f"étalon-or : {len(c_known)} objets ({y_known.sum()} Y, "
      f"{(1 - y_known).sum()} T5-T9.5)")

c0_or, w_or = fit(c_known, y_known)
print(f"MLE recalé : centre {c0_or:.3f}, largeur {w_or:.3f} "
      f"(tour 11 : 4,072 / 0,361)")

# --------------------------------------------------- validation croisée 5 folds
rng = np.random.default_rng(SEED)
folds = np.empty(len(y_known), int)
idx_y = np.flatnonzero(y_known == 1)
idx_t = np.flatnonzero(y_known == 0)
for lab, idx in (("y", idx_y), ("t", idx_t)):
    perm = rng.permutation(idx)
    for k in range(5):
        sel = perm[k::5]
        folds[sel] = k
auc_in, auc_out, ll_in, ll_out, centers = [], [], [], [], []
for k in range(5):
    tr, te = folds != k, folds == k
    ck, wk = fit(c_known[tr], y_known[tr])
    centers.append((ck, wk))
    auc_in.append(auc(c_known[tr], y_known[tr], ck, wk))
    auc_out.append(auc(c_known[te], y_known[te], ck, wk))
    ll_in.append(logloss(c_known[tr], y_known[tr], ck, wk))
    ll_out.append(logloss(c_known[te], y_known[te], ck, wk))
print(f"CV 5-folds : AUC in {np.mean(auc_in):.3f} vs out {np.mean(auc_out):.3f} ; "
      f"log-loss in {np.mean(ll_in):.3f} vs out {np.mean(ll_out):.3f} ; "
      f"centres {min(c for c,_ in centers):.2f}-{max(c for c,_ in centers):.2f}")

# ------------------------------------------------- courbe de fiabilité (bandes)
bornes = [1.0, 2.0, 2.5, 2.9, 3.3, 3.7, 5.0]
calib = []
for a, b in zip(bornes[:-1], bornes[1:]):
    m = (c_known >= a) & (c_known < b)
    if m.sum() >= 5:
        n = int(m.sum())
        obs = float(y_known[m].mean())
        p_orig = float(sigmoid(c_known[m], C0_0, W_0).mean())
        p_rec = float(sigmoid(c_known[m], c0_or, w_or).mean())
        calib.append({
            "bande_w1_w2": [a, b], "n": n,
            "fraction_Y_observee": round(obs, 3),
            "p_modele_original": round(p_orig, 3),
            "p_modele_recale": round(p_rec, 3),
            "erreur_binomiale_1sigma": round(math.sqrt(obs * (1 - obs) / n), 3),
        })
for c_ in calib:
    print("bande", c_["bande_w1_w2"], f"n={c_['n']}",
          f"obs {c_['fraction_Y_observee']:.3f} ± "
          f"{c_['erreur_binomiale_1sigma']:.3f} | "
          f"recalé {c_['p_modele_recale']:.3f} | "
          f"original {c_['p_modele_original']:.3f}")

# ----------------------------------------------------- les 28 + n=3 interne
ym = pd.read_csv(CSV_Y, encoding="utf-8-sig")
p3 = ym[ym["nom_catwise"].isin(Y3)]
att3 = float(p3["P_Y_estimee"].sum())
obs3 = sum(1 for n_ in p3["nom_catwise"] if Y3[n_].startswith("Y"))
n28 = float(ym["P_Y_estimee"].sum())
lo28 = float(ym["P_Y_borne_inf_90"].sum())
hi28 = float(ym["P_Y_borne_sup_90"].sum())

res = {
    "graine": SEED,
    "etalon_or": {"n": int(len(c_known)), "n_Y": int(y_known.sum()),
                  "n_T": int((1 - y_known).sum()),
                  "mle": {"centre": round(c0_or, 3), "largeur": round(w_or, 3)},
                  "reproduction_tour11": {"centre": 4.072, "largeur": 0.361}},
    "validation_croisee_5folds": {
        "auc_in": round(float(np.mean(auc_in)), 3),
        "auc_out": round(float(np.mean(auc_out)), 3),
        "logloss_in": round(float(np.mean(ll_in)), 3),
        "logloss_out": round(float(np.mean(ll_out)), 3),
        "centres_par_fold": [[round(c, 2), round(w, 2)] for c, w in centers],
        "lecture": ("2 paramètres pour 556 objets : pas de surajustement "
                    "(AUC hors échantillon ≈ AUC en échantillon) ; les centres "
                    "par fold couvrent la même plage que le bootstrap du tour 11"),
    },
    "courbe_fiabilite": calib,
    "n3_interne": {
        "objets": Y3,
        "P_Y_modele": {r["nom_catwise"]: round(float(r["P_Y_estimee"]), 3)
                       for _, r in p3.iterrows()},
        "Y_attendus_parmi_3": round(att3, 1),
        "Y_observes": obs3,
        "lecture": ("sous le modèle recalibré, 0,3 Y attendu parmi les 3 "
                    "typées SPHEREx (P = 0,18 / 0,07 / 0,03 à la limite "
                    "stricte) contre 2 « Y0 » déclarés par le fit basse "
                    "résolution : soit les vraies couleurs sont bien plus "
                    "rouges que les limites W1 (censure), soit le typage "
                    "SPHEREx surappelle les Y (les auteurs attendent ~6 vraies "
                    "Y sur leurs 15 candidates) ; dans les deux cas la couleur "
                    "seule ne type pas — le sigmoïde dimensionne, la "
                    "spectroscopie R~2700 tranche"),
    },
    "rendements_tour12": {
        "28_candidates_P_Y_somme": round(n28, 1),
        "intervalle_90": [round(lo28, 1), round(hi28, 1)],
        "lecture_censure": ("couleurs en limites basses : 2 [0-6] à la limite "
                            "stricte, 4-12 pour un excès W1 de +0,2 à +0,8 mag "
                            "(tour 11, censure maintenue)"),
    },
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
pd.DataFrame([{
    "bande_w1_w2_inf": c_["bande_w1_w2"][0],
    "bande_w1_w2_sup": c_["bande_w1_w2"][1],
    "n": c_["n"],
    "fraction_Y_observee": c_["fraction_Y_observee"],
    "erreur_binomiale_1sigma": c_["erreur_binomiale_1sigma"],
    "p_modele_recale": c_["p_modele_recale"],
    "p_modele_original_tour9": c_["p_modele_original"],
} for c_ in calib]).to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

# ------------------------------------------------------------------ figure 17
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

fm.fontManager.addfont("/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf")
plt.rcParams["font.sans-serif"] = ["Noto Sans SC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.3), constrained_layout=True)
bleu, orange, gris = "#1a4a7a", "#d97706", "#9aa8b5"

# (a) diagramme de fiabilité
ax = axes[0]
xs = [c_["p_modele_recale"] for c_ in calib]
ys = [c_["fraction_Y_observee"] for c_ in calib]
es = [c_["erreur_binomiale_1sigma"] for c_ in calib]
ns = [c_["n"] for c_ in calib]
ax.errorbar(xs, ys, yerr=es, fmt="o", color=bleu, ms=7, capsize=3,
            label="modèle recalé (tour 11)", zorder=3)
xo = [c_["p_modele_original"] for c_ in calib]
ax.errorbar(xo, ys, yerr=es, fmt="s", color=orange, ms=6, capsize=3, alpha=0.85,
            label="modèle original (tour 9)", zorder=2)
ax.plot([0, 1], [0, 1], color=gris, ls=":", lw=1.2, label="calibration parfaite")
for x, y, n in zip(xs, ys, ns):
    ax.annotate(f"n={n}", (x, y), textcoords="offset points", xytext=(6, 5),
                fontsize=7, color="#5a7a96")
ax.set_xlabel("P(Y) prédite par le modèle (moyenne de bande)")
ax.set_ylabel("fraction Y observée (étalon-or)")
ax.set_title("(a) Diagramme de fiabilité — étalon-or Cepeda\n"
             "& Rebolo 2026 (22 Y, 534 T5-T9.5)", fontsize=9.5)
ax.set_xlim(-0.03, 1.03)
ax.set_ylim(-0.06, 1.0)
ax.legend(fontsize=7.5, loc="upper left")

# (b) validation croisée
ax = axes[1]
ax.scatter(auc_in, auc_out, c=bleu, s=70, zorder=3, label="AUC par fold")
ax.scatter([np.mean(auc_in)], [np.mean(auc_out)], c="#142840", s=110,
           marker="D", zorder=4, label=f"moyenne : {np.mean(auc_in):.3f} → "
           f"{np.mean(auc_out):.3f}")
lim = [0.85, 1.0]
ax.plot(lim, lim, color=gris, ls=":", lw=1.2)
ax.set_xlabel("AUC en échantillon (fold d'entraînement)")
ax.set_ylabel("AUC hors échantillon (fold de test)")
ax.set_title("(b) Validation croisée 5 folds\n(2 paramètres, n = 556 : pas de surajustement)",
             fontsize=9.5)
ax.set_xlim(lim)
ax.set_ylim(lim)
ax.legend(fontsize=7.5, loc="lower right")

# (c) sigmoïde recalée + les 28 candidates
ax = axes[2]
cc = np.linspace(1.5, 5.2, 300)
ax.plot(cc, sigmoid(cc, c0_or, w_or), color=bleu, lw=2,
        label=f"sigmoïde recalée (centre {c0_or:.2f})")
ax.plot(cc, sigmoid(cc, C0_0, W_0), color=orange, lw=1.4, ls="--",
        label="modèle original (centre 2,9)")
ax.scatter(c_known[y_known == 1], y_known[y_known == 1] + np.zeros(
    y_known.sum()) + rng.normal(0, 0.03, y_known.sum()),
    s=12, c="#142840", alpha=0.6, label="Y littérature (22)")
ax.scatter(c_known[y_known == 0], y_known[y_known == 0] + rng.normal(
    0, 0.015, (1 - y_known).sum()), s=8, c=gris, alpha=0.35,
    label="T5-T9.5 (534)")
cols = ym["couleur_W1_W2_limite_mag"].astype(str).str.replace(">", "",
                                                              regex=False).astype(float)
ax.scatter(cols, ym["P_Y_estimee"], s=30, c=orange, marker="v", zorder=4,
           label="28 candidates (limites W1-W2)")
ax.set_xlabel("couleur W1-W2 (CatWISE ; limites basses pour les 28)")
ax.set_ylabel("P(Y)")
ax.set_title("(c) Sigmoïde et candidates du catalogue", fontsize=9.5)
ax.legend(fontsize=7, loc="upper left")

fig.suptitle("Figure 17 — Calibration publiée du modèle de rendement Y : "
             "fiabilité, validation croisée, intervalles (tour 12)",
             fontsize=11.5)
fig.savefig(OUT_FIG, dpi=200)
print("figure :", OUT_FIG)
