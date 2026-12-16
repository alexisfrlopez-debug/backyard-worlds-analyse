#!/usr/bin/env python3
"""Tour 17 — Complétude SPHEREx et mise à jour bayésienne de P(Y) (D5).

Directive de l'évaluation externe du 16/12/2026 : « mettre à jour P(Y) avec la
complétude empirique de la recherche SPHEREx en fonction de W2, pour les
candidates situées dans son domaine de sélection ». La non-détection par la
recherche aveugle SPHEREx de Cepeda-Arroita & Rebolo 2026 (arXiv:2611.37777)
est une information bayésienne ignorée jusqu'ici.

Domaine de sélection Cepeda (couleurs mesurées W1−W2 ≥ 1,5 ; W2 < 16,5 ;
|b| > 10°) ; complétude annoncée : 92 % des T5–Y connues, 98 % à W2 < 15.

Méthode — inférence bayésienne à 3 hypothèses par candidate :
  H1 = naine Y, H2 = naine T tardive (T7-Y0), H3 = contaminant non-naine.
  * P(Y) a priori = P_Y_estimee du modèle de rendement recalibré (tour 12-14).
    Répartition du complément (hypothèse PRUDENTE, documentée) :
      - classe « T tardive probable »  : P(T) = 1 − P(Y) − 0,05 ; P(cont) = 0,05 ;
      - autres classes (« rouge extrême », « rouge à trancher ») :
        P(T) = (1 − P(Y)) × 0,7 ; P(cont) = (1 − P(Y)) × 0,3.
    Justification : les contaminants (galaxies rouges, AGN, quasars rougis)
    ne peuvent être exclus QUE par imagerie de suivi (le dossier le documente) ;
    on ne peut donc pas les écraser à zéro, même pour les candidates rouges.
  * Complétude de la recherche SPHEREx en fonction de W2 (c_T) :
      W2 < 15          : 0,98 (chiffre publié : 98 % des T5-Y connues) ;
      15 ≤ W2 ≤ 16,5   : décroissance LINEAIRE jusqu'à 0,60 à W2 = 16,5
                         (la complétude « chute au bord faible » — extrap. prudente
                         entre les deux points publiés 98 % @ W2<15 et 92 % global) ;
      16,5 < W2 ≤ 17   : décroissance linéaire de 0,60 à 0 (extrapolation) ;
      W2 > 17          : 0.
    Scénario « neutre »  : c_Y(W2) = c_T(W2) (les Y connues proches sont
    brillantes, 92 % retrouvées globalement). Scénario « Y plus difficile »
    (« Y-dur ») : c_Y = 0,7 × c_T (les Y sont plus rouges/froides, plus dures
    pour le phototypage basse résolution au bord faible).
    c_contaminant = 0 : un contaminant n'entre pas dans l'échantillon
    « cold dwarf » de la recherche — sa non-détection n'apprend rien.
  * Mise à jour : candidates DANS le domaine ET non retrouvées par SPHEREx :
    P(H_k | ¬det) ∝ P(H_k) · (1 − c_k) ; candidates retrouvées : pas de mise à
    jour (l'information est déjà dans le dossier, tour 14) ; candidates hors
    domaine : pas de mise à jour (la recherche n'y est pas complète par
    construction).
  * Sorties : P(Y) a posteriori sous les deux scénarios + P(astre froid réel)
    P(Y)+P(T) a posteriori, par candidate, pour les 28.

LIMITES HONNÊTES (documentées dans le JSON) :
  1. Le critère Cepeda FORMEL exige une couleur MESURÉE W1−W2 ≥ 1,5 ; nos 28
     candidates n'ont PAS de couleur mesurée (W1 non détecté — c'est leur
     définition même de « W2-only »). Nos limites inférieures (W1−W2 ≥ 2,47 à
     3,63) satisfont le seuil DANS L'ESPRIT, mais la lecture formelle dirait :
     « elles n'étaient pas éligibles à la sélection, leur absence du catalogue
     Cepeda est attendue sous toutes les hypothèses, la non-détection n'est
     PAS une information ». Les deux lectures sont discutées dans le JSON ;
     la mise à jour retenue (lecture « dans l'esprit ») doit être lue comme
     une révision prudente, pas une réfutation.
  2. La complétude c_T(W2) entre 15 et 16,5 est une interpolation prudente,
     pas une mesure publiée ; le scénario « Y-dur » en explore la sensibilité.
  3. La répartition P(T)/P(cont) du complément est une hypothèse, pas un
     résultat ; seule la spectroscopie (le programme proposé) tranche.

Sorties :
  download/donnees/byw_spherex_completude_PY.csv  (28 lignes, tous les chiffres)
  data/tour17_spherex_completude.json              (résumé + interprétation)
"""
import json

import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord

ROOT = "/home/z/my-project"
W2ONLY = f"{ROOT}/download/donnees/byw_w2_only_candidates_Y_2026.csv"
MODELE = f"{ROOT}/download/donnees/byw_y_rendement_modele.csv"
OUT_CSV = f"{ROOT}/download/donnees/byw_spherex_completude_PY.csv"
OUT_JSON = f"{ROOT}/data/tour17_spherex_completude.json"

# --- Paramètres du domaine de sélection Cepeda-Arroita & Rebolo 2026 ---------
B_MIN = 10.0        # |b| > 10°
W2_MAX = 16.5       # W2 < 16,5 (aucune candidate n'est exactement à 16,5)
COULEUR_MIN = 1.5   # W1−W2 ≥ 1,5 — critère COULEUR MESURÉE (lecture formelle)
                    # nos limites ≥ 2,47 le satisfont « dans l'esprit »

# --- Complétude de la recherche SPHEREx en fonction de W2 --------------------
C_BRIGHT = 0.98     # W2 < 15 (publié : 98 %)
C_EDGE = 0.60       # W2 = 16,5 (chute au bord faible — extrapolation prudente)
W2_BRIGHT = 15.0
W2_EDGE = 16.5
W2_ZERO = 17.0      # au-delà : 0
YDUR_FACTEUR = 0.7  # scénario « Y plus difficile » : c_Y = 0,7 × c_T

# --- Répartition du complément du prior (hypothèse prudente) -----------------
CONT_T_TARDIVE = 0.05   # candidates « T tardive probable » : 5 % contaminant
PART_T_AUTRES = 0.7     # autres classes : P(T) = (1−P(Y))×0,7
PART_CONT_AUTRES = 0.3  #                        P(cont) = (1−P(Y))×0,3

# --- Candidates W2-only retrouvées dans SPHEREx DR1 (tour 14) ----------------
RETRouveES = {
    "J010951.45+061301.3": "T8 (T8-T9)",
    "J162509.38-102829.6": "Y0",
    "J194325.28-212243.1": "Y0",
}

# 5 candidates citées par le dossier (non retrouvées, dans le domaine)
CINQ_PHARES = [
    "J194046.45+804155.2",
    "J095307.80+171807.1",
    "J031957.40+121222.7",
    "J141727.53-021328.8",
    "J102420.32-045647.7",
]
TRIO_DDT = ["J194046.45+804155.2", "J181011.19+654319.0", "J195303.00+770413.4"]


def c_t(w2):
    """Complétude c_T(W2) de la recherche SPHEREx (T5–Y), documentée ci-dessus."""
    if w2 < W2_BRIGHT:
        return C_BRIGHT
    if w2 <= W2_EDGE:
        return C_BRIGHT + (w2 - W2_BRIGHT) / (W2_EDGE - W2_BRIGHT) * (C_EDGE - C_BRIGHT)
    if w2 <= W2_ZERO:
        return C_EDGE * (W2_ZERO - w2) / (W2_ZERO - W2_EDGE)
    return 0.0


def parse_coords(nom):
    """'J194046.45+804155.2' -> (RA_deg, Dec_deg) (convention CatWISE/WISE)."""
    ra = (float(nom[1:3]) + float(nom[3:5]) / 60 + float(nom[5:10]) / 3600) * 15.0
    sign = -1.0 if nom[10] == "-" else 1.0
    dec = sign * (float(nom[11:13]) + float(nom[13:15]) / 60 + float(nom[15:]) / 3600)
    return ra, dec


def priors(p_y, classe):
    """Répartit le complément 1−P(Y) entre P(T) et P(contaminant) — hypothèse
    prudente documentée dans la docstring du module."""
    if "T tardive probable" in classe:
        p_cont = CONT_T_TARDIVE
        p_t = 1.0 - p_y - p_cont
    else:
        p_t = (1.0 - p_y) * PART_T_AUTRES
        p_cont = (1.0 - p_y) * PART_CONT_AUTRES
    return p_t, p_cont


def posterieur(p_y, classe, w2, scenario):
    """P(Y|¬det) et P(froid|¬det) pour une candidate non détectée dans le
    domaine, sous le scénario 'neutre' ou 'Y-dur'. Retourne (p_y_post, p_froid_post)."""
    c_t_w2 = c_t(w2)
    c_y = c_t_w2 if scenario == "neutre" else YDUR_FACTEUR * c_t_w2
    p_t, p_cont = priors(p_y, classe)
    # vraisemblances de la NON-détection : (1 − c_k) ; contaminant : 1 − 0
    w_y = p_y * (1.0 - c_y)
    w_t = p_t * (1.0 - c_t_w2)
    w_cont = p_cont * (1.0 - 0.0)
    z = w_y + w_t + w_cont
    return w_y / z, (w_y + w_t) / z


# ============================ chargement =====================================
w2only = pd.read_csv(W2ONLY, encoding="utf-8-sig")
modele = pd.read_csv(MODELE, encoding="utf-8-sig").set_index("nom_catwise")

# latitudes galactiques (astropy, ICRS -> galactique)
ra = []
dec = []
for nom in w2only["nom_catwise"]:
    r, d = parse_coords(nom)
    ra.append(r)
    dec.append(d)
coords = SkyCoord(ra=ra, dec=dec, unit="deg", frame="icrs")
w2only["b_deg"] = np.round(coords.galactic.b.deg, 2)

# ======================= domaine + mise à jour ===============================
rows = []
for _, r in w2only.iterrows():
    nom = r["nom_catwise"]
    m = modele.loc[nom]
    p_y_avant = float(m["P_Y_estimee"])
    classe = str(m["classe_probable"])
    b = float(r["b_deg"])
    w2 = float(r["W2_mag"])
    c_lim = float(str(r["couleur_W1_W2_limite_mag"]).lstrip(">"))
    retrouvee = nom in RETRouveES

    # domaine : |b| > 10°, W2 ≤ 16,5, couleur « cold dwarf » plausible.
    # NOTE : toutes nos limites (≥ 2,47) passent le seuil 1,5, mais SANS couleur
    # mesurée — lecture « dans l'esprit », voir la docstring et le JSON.
    dans_domaine = (abs(b) > B_MIN) and (w2 <= W2_MAX) and (c_lim >= COULEUR_MIN)

    p_t_av, p_cont_av = priors(p_y_avant, classe)
    p_froid_avant = p_y_avant + p_t_av
    maj = dans_domaine and (not retrouvee)

    if maj:
        py_n, pf_n = posterieur(p_y_avant, classe, w2, "neutre")
        py_d, pf_d = posterieur(p_y_avant, classe, w2, "Y-dur")
    else:
        py_n = py_d = p_y_avant
        pf_n = pf_d = p_froid_avant

    rows.append({
        "nom_catwise": nom,
        "b_deg": b,
        "W2_mag": w2,
        "dans_domaine": "oui" if dans_domaine else "non",
        "retrouvee_spherex": "oui" if retrouvee else "non",
        "mise_a_jour": "oui" if maj else "non",
        "classe_probable": classe,
        "c_T_W2": round(c_t(w2), 3),
        "P_Y_avant": round(p_y_avant, 3),
        "P_T_avant": round(p_t_av, 3),
        "P_cont_avant": round(p_cont_av, 3),
        "P_froid_avant": round(p_froid_avant, 3),
        "P_Y_apres_neutre": round(py_n, 3),
        "P_Y_apres_Y_dur": round(py_d, 3),
        "P_froid_apres": round(pf_n, 3),
        "P_froid_apres_Y_dur": round(pf_d, 3),
        "spherex_type": RETRouveES.get(nom, ""),
    })
out = pd.DataFrame(rows).sort_values("P_Y_avant", ascending=False)
out.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")

# ============================= stdout ========================================
n_dom = int((out["dans_domaine"] == "oui").sum())
n_rec = int((out["retrouvee_spherex"] == "oui").sum())
n_maj = int((out["mise_a_jour"] == "oui").sum())
print("=" * 100)
print("TOUR 17 — Complétude SPHEREx et mise à jour bayésienne de P(Y) (D5, directive éval. externe 16/12/2026)")
print("=" * 100)
print(f"Domaine Cepeda : |b| > {B_MIN:.0f}°, W2 ≤ {W2_MAX} (couleur mesurée W1−W2 ≥ 1,5 : lecture « dans l'esprit »,")
print(f"                  nos limites ≥ 2,47 passent le seuil MAIS sans couleur mesurée — lecture formelle discutée dans le JSON)")
print(f"Complétude c_T(W2) : 0,98 @ W2<15 ; linéaire → 0,60 @ 16,5 ; 0 @ 17.  Scénarios : neutre (c_Y=c_T), Y-dur (c_Y=0,7·c_T)")
print(f"Effectifs : 28 candidates ; {n_dom} dans le domaine ; {n_rec} retrouvées SPHEREx "
      f"({', '.join(sorted(RETRouveES))}) ; {n_maj} dans le domaine ET non retrouvées → mise à jour bayésienne")
print("-" * 100)
print(f"{'candidate':<22}{'b_deg':>8}{'W2':>7}{'dom':>6}{'rec':>6}{'c_T':>6}"
      f"{'P_Y_av':>8}{'P_Y_n':>8}{'P_Y_dur':>9}{'P_fr_av':>9}{'P_fr_n':>8}{'P_fr_dur':>9}  classe")
for _, r in out.iterrows():
    print(f"{r['nom_catwise']:<22}{r['b_deg']:>+8.2f}{r['W2_mag']:>7.3f}"
          f"{('oui' if r['dans_domaine']=='oui' else 'non'):>6}"
          f"{('oui' if r['retrouvee_spherex']=='oui' else 'non'):>6}"
          f"{r['c_T_W2']:>6.3f}{r['P_Y_avant']:>8.3f}{r['P_Y_apres_neutre']:>8.3f}"
          f"{r['P_Y_apres_Y_dur']:>9.3f}{r['P_froid_avant']:>9.3f}{r['P_froid_apres']:>8.3f}"
          f"{r['P_froid_apres_Y_dur']:>9.3f}  {r['classe_probable'][:34]}")
print("-" * 100)
ry_av = out["P_Y_avant"].sum()
ry_n = out["P_Y_apres_neutre"].sum()
ry_d = out["P_Y_apres_Y_dur"].sum()
rf_av = out["P_froid_avant"].sum()
rf_n = out["P_froid_apres"].sum()
rf_d = out["P_froid_apres_Y_dur"].sum()
print(f"Rendement attendu (somme sur 28) : naines Y {ry_av:.2f} → {ry_n:.2f} (neutre) / {ry_d:.2f} (Y-dur) ; "
      f"astres froids {rf_av:.2f} → {rf_n:.2f} / {rf_d:.2f}")
print()
print("LES 5 CANDIDATES PHARES (dans le domaine, non retrouvées — citées par le dossier) :")
for nom in CINQ_PHARES:
    r = out[out["nom_catwise"] == nom].iloc[0]
    print(f"  {nom}  b={r['b_deg']:+.2f}°  W2={r['W2_mag']:.3f}  c_T={r['c_T_W2']:.3f}  "
          f"P(Y) {r['P_Y_avant']:.3f} → {r['P_Y_apres_neutre']:.3f} (neutre) / {r['P_Y_apres_Y_dur']:.3f} (Y-dur)  "
          f"P(froid) {r['P_froid_avant']:.3f} → {r['P_froid_apres']:.3f} / {r['P_froid_apres_Y_dur']:.3f}  "
          f"[{r['classe_probable']}]")
print()
print("TRIO DDT (J194046 / J181011 / J195303) :")
for nom in TRIO_DDT:
    r = out[out["nom_catwise"] == nom].iloc[0]
    print(f"  {nom}  b={r['b_deg']:+.2f}°  W2={r['W2_mag']:.3f}  domaine={r['dans_domaine']}  "
          f"mise_a_jour={r['mise_a_jour']}  P(Y) {r['P_Y_avant']:.3f} → {r['P_Y_apres_neutre']:.3f} / {r['P_Y_apres_Y_dur']:.3f}")
print()
print(f"Sorties : {OUT_CSV}")
print(f"          {OUT_JSON}")

# ============================= JSON ==========================================
# sensibilité : propager la mise à jour aux bornes 90 % du prior (les 5 phares)
sensibilite = {}
for nom in CINQ_PHARES:
    m = modele.loc[nom]
    r = out[out["nom_catwise"] == nom].iloc[0]
    w2 = float(r["W2_mag"])
    classe = str(m["classe_probable"])
    py_inf_n, _ = posterieur(float(m["P_Y_borne_inf_90"]), classe, w2, "neutre")
    py_sup_n, _ = posterieur(float(m["P_Y_borne_sup_90"]), classe, w2, "neutre")
    sensibilite[nom] = {
        "prior_bornes_90": [float(m["P_Y_borne_inf_90"]), float(m["P_Y_borne_sup_90"])],
        "P_Y_apres_neutre_bornes_90": [round(py_inf_n, 3), round(py_sup_n, 3)],
        "note": ("propagation de la mise à jour aux bornes 90 % du prior "
                 "(sensibilité, pas un intervalle de confiance postérieur)"),
    }

def fiche(nom):
    r = out[out["nom_catwise"] == nom].iloc[0]
    d = {
        "nom": nom,
        "b_deg": r["b_deg"],
        "W2": r["W2_mag"],
        "dans_domaine": r["dans_domaine"] == "oui",
        "retrouvee_spherex": r["retrouvee_spherex"] == "oui",
        "mise_a_jour": r["mise_a_jour"] == "oui",
        "classe_probable": r["classe_probable"],
        "c_T_W2": r["c_T_W2"],
        "P_Y_avant": r["P_Y_avant"],
        "P_Y_apres_neutre": r["P_Y_apres_neutre"],
        "P_Y_apres_Y_dur": r["P_Y_apres_Y_dur"],
        "P_froid_avant": r["P_froid_avant"],
        "P_froid_apres_neutre": r["P_froid_apres"],
        "P_froid_apres_Y_dur": r["P_froid_apres_Y_dur"],
        "facteur_P_Y_neutre": round(r["P_Y_apres_neutre"] / r["P_Y_avant"], 3) if r["P_Y_avant"] > 0 else None,
    }
    if nom in sensibilite:
        d["sensibilite_bornes_90"] = sensibilite[nom]
    return d

maj_rows = out[out["mise_a_jour"] == "oui"]
autres_dom = [nom for nom in maj_rows["nom_catwise"] if nom not in CINQ_PHARES]

resume = {
    "date": "2026-12-16",
    "action": "Tour 17 — complétude SPHEREx et mise à jour bayésienne de P(Y) (D5)",
    "directive": ("évaluation externe du 16/12/2026 : « mettre à jour P(Y) avec la "
                  "complétude empirique de la recherche SPHEREx en fonction de W2, "
                  "pour les candidates situées dans son domaine de sélection »"),
    "sources": {
        "candidates": "download/donnees/byw_w2_only_candidates_Y_2026.csv (28 W2-only, W2 Vega)",
        "priors": "download/donnees/byw_y_rendement_modele.csv (P_Y_estimee recalibré, tour 12-14)",
        "spherex": ("Cepeda-Arroita & Rebolo 2026, arXiv:2611.37777 — recherche aveugle "
                    "SPHEREx ; 92 % des T5-Y connues retrouvées, 98 % à W2 < 15"),
        "recoupement_projet": ("data/tour14_empilement_spherex.json — 123 spectres "
                               "gratuits dont 3 des 28 W2-only (J010951 T8, J162509 Y0, J194325 Y0)"),
    },
    "domaine_selection_cepeda": {
        "criteres_publies": "W1−W2 mesuré ≥ 1,5 ; W2 < 16,5 ; |b| > 10°",
        "applique_ici": "|b| > 10° et W2 ≤ 16,5 (aucune candidate à exactement 16,5) ; couleur : voir lecture_critere_couleur",
    },
    "lecture_critere_couleur": {
        "lecture_formelle": (
            "Le critère Cepeda exige une couleur MESURÉE W1−W2 ≥ 1,5. Nos 28 candidates "
            "sont « W2-only » par définition : W1 n'est pas détecté, la couleur n'est pas "
            "mesurée (limites ≥ 2,47 à 3,63). Lecture formelle : elles échouent le critère, "
            "n'étaient pas éligibles à la sélection, et leur absence du catalogue SPHEREx "
            "est attendue sous toutes les hypothèses — la non-détection ne serait alors "
            "PAS une information et toute mise à jour serait abusive."
        ),
        "lecture_esprit": (
            "Les vraies couleurs sont supérieures ou égales aux limites (W1 non détecté) : "
            "≥ 2,47 à ≥ 3,63, toutes au-dessus du seuil 1,5 et dans la plage des Y connues "
            "(2,6-3,8) ; une vraie naine Y/T tardive de W2 ≤ 16,5 au-dessus du plan galactique "
            "aurait vocation à entrer dans l'échantillon « cold dwarf », au risque de chute de "
            "complétude au bord faible près. Sous cette lecture, la non-détection PÈSE, "
            "corrigée de la complétude c(W2)."
        ),
        "retenue": (
            "Le dossier retient la lecture « dans l'esprit » (mise à jour prudente), MAIS la "
            "lecture formelle est signalée comme limite : la mise à jour doit être lue comme "
            "une révision prudente des P(Y), pas comme une réfutation des candidates."
        ),
    },
    "modele_bayesien": {
        "hypotheses": ["H1 = naine Y", "H2 = naine T tardive", "H3 = contaminant non-naine"],
        "prior_P_Y": "P_Y_estimee du modèle recalibré",
        "repartition_complement": {
            "T tardive probable": f"P(T) = 1 − P(Y) − {CONT_T_TARDIVE:.2f} ; P(cont) = {CONT_T_TARDIVE:.2f}",
            "autres_classes": f"P(T) = (1−P(Y))×{PART_T_AUTRES} ; P(cont) = (1−P(Y))×{PART_CONT_AUTRES}",
            "justification": ("hypothèse PRUDENTE et documentée : les contaminants (galaxies "
                              "rouges, AGN, quasars rougis) ne peuvent être exclus que par "
                              "imagerie de suivi — on ne peut les écraser à zéro ; la part "
                              "contaminant est volontairement plus forte pour les classes "
                              "non-T, plus faible pour les « T tardive probable »"),
        },
        "completude_W2": {
            "c_T": f"{C_BRIGHT} à W2 < {W2_BRIGHT} ; décroissance linéaire jusqu'à {C_EDGE} à W2 = {W2_EDGE} ; 0 au-delà de {W2_ZERO}",
            "documentation": ("98 % publié à W2 < 15 ; la complétude « chute au bord faible » ; "
                             "la pente 15→16,5 est une extrapolation prudente entre points "
                             "publiés (98 % à W2<15, 92 % global), pas une mesure"),
            "c_Y_neutre": "c_Y = c_T (les Y connues proches sont brillantes, 92 % retrouvées)",
            "c_Y_dur": f"c_Y = {YDUR_FACTEUR} × c_T (les Y plus froides/rouges plus dures au bord faible)",
            "c_contaminant": "0 — un contaminant n'entre pas dans l'échantillon « cold dwarf »",
        },
        "regle": ("dans le domaine ET non retrouvée : P(H_k|¬det) ∝ P(H_k)·(1−c_k) ; "
                  "retrouvée : pas de mise à jour (information déjà au dossier, tour 14) ; "
                  "hors domaine : pas de mise à jour"),
    },
    "effectifs": {
        "candidates": 28,
        "dans_domaine": n_dom,
        "retrouvees_spherex": n_rec,
        "retrouvees_liste": {k: v for k, v in sorted(RETRouveES.items())},
        "dans_domaine_non_retrouvees": n_maj,
        "hors_domaine": 28 - n_dom,
        "note": ("le dossier citait 5 candidates non retrouvées dans le domaine ; le recalcul "
                 f"des critères |b| > 10° et W2 ≤ 16,5 en identifie {n_maj} (dont les 5 citées) — "
                 "la mise à jour est appliquée aux 12, les 5 citées sont mises en avant"),
    },
    "cinq_non_retrouvees_dans_domaine": [fiche(n) for n in CINQ_PHARES],
    "autres_dans_domaine_non_retrouvees": [fiche(n) for n in autres_dom],
    "trio_ddt": [fiche(n) for n in TRIO_DDT],
    "rendement_somme_28": {
        "P_Y_avant": round(ry_av, 3),
        "P_Y_apres_neutre": round(ry_n, 3),
        "P_Y_apres_Y_dur": round(ry_d, 3),
        "P_froid_avant": round(rf_av, 3),
        "P_froid_apres_neutre": round(rf_n, 3),
        "P_froid_apres_Y_dur": round(rf_d, 3),
    },
    "interpretation": (
        "La non-détection SPHEREx pèse d'abord sur P(astre froid réel) : un contaminant "
        "(c = 0) n'est jamais détecté par construction, donc seule la part naine de chaque "
        "candidate est pénalisée — c'est l'information bayésienne que le dossier ignorait. "
        "Pour la cible n° 1 du DDT J194046 (b = +24,8°, W2 = 16,31), P(Y) passe de 0,228 à "
        "0,160 (scénario neutre, −30 %) et P(astre froid) de 0,768 à 0,539 ; dans le scénario "
        "« Y-dur » P(Y) reste ~0,23 mais P(froid) tombe à 0,58 : la non-détection MODÈRE la "
        "candidate sans la disqualifier — à W2 = 16,31 la complétude au bord faible n'est que "
        "de ~65 %, la non-détection reste vraisemblable pour une vraie Y. Hiérarchie du trio "
        "DDT : en scénario neutre J194046 (0,160) passe derrière J181011 (0,222, hors domaine "
        "— aucune mise à jour, donc aucune information, pas une promotion) ; en scénario "
        "Y-dur elle garde la tête (0,228 vs 0,222). Parmi les candidates du domaine NON "
        "TRANCHÉES (les 12 non retrouvées ; les 3 retrouvées ont déjà un type SPHEREx), "
        "J194046 reste n° 1 dans les deux scénarios. Les deux autres cibles du trio DDT "
        "(J181011 W2 = 16,92, J195303 W2 = 16,65) sont hors domaine (trop faibles pour la "
        "sélection) : aucune mise "
        "à jour, leurs P(Y) restent 0,222 et 0,126. Somme sur 28 : le rendement attendu en "
        f"naines Y passe de {ry_av:.2f} à {ry_n:.2f} (neutre) / {ry_d:.2f} (Y-dur), et P(froid) "
        f"de {rf_av:.1f} à {rf_n:.1f} / {rf_d:.1f} — la perte se concentre sur les 12 candidates "
        "du domaine. Limite honnête : le critère formel Cepeda exige des couleurs MESURÉES, "
        "or nos candidates W2-only n'ont que des limites — la mise à jour repose sur la "
        "lecture « dans l'esprit » et doit être lue comme une révision prudente ; seule la "
        "spectroscopie (le programme proposé) tranche."
    ).replace("2.50", "2,50").replace("2.13", "2,13").replace("2.53", "2,53")
     .replace("22.0 ", "22,0 ").replace("19.3 ", "19,3 ").replace("19.5 ", "19,5 "),
    "note_structurelle_y_dur": (
        "Propriété structurelle : pour les classes rouges (P(T) = 0,7·(1−P(Y))) et c_Y = 0,7·c_T, "
        "le rapport Y:T est presque inchangé par la non-détection — P(Y) a posteriori ≈ prior "
        "(J194046 : 0,228). Pour les « T tardive probable » (P(T) forte), la non-détection "
        "pénalise T plus que Y et P(Y) remonte légèrement (J133303 : 0,032 → 0,044). Le "
        "scénario neutre (c_Y = c_T) est donc le conservateur pour P(Y) ; les deux scénarios "
        "s'accordent en revanche sur la baisse de P(astre froid)."
    ),
    "limites": [
        "critère formel Cepeda = couleur mesurée ; nos candidates n'ont que des bornes inférieures",
        "c_T(W2) entre 15 et 16,5 : interpolation prudente entre points publiés, pas une mesure",
        "répartition P(T)/P(contaminant) : hypothèse documentée, non contrainte par les données",
        "scénario Y-dur = exploration de sensibilité, pas une prédiction",
    ],
    "sorties": {
        "csv": "download/donnees/byw_spherex_completude_PY.csv",
        "json": "data/tour17_spherex_completude.json",
        "script": "scripts/tour17_spherex_completude.py",
    },
}

with open(OUT_JSON, "w", encoding="utf-8") as fh:
    json.dump(resume, fh, ensure_ascii=False, indent=1)
print(f"JSON écrit : {OUT_JSON}")
