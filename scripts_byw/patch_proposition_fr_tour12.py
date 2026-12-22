#!/usr/bin/env python3
"""Patch tour 12 de generate_proposition.py (miroir FR des modifications EN)."""
import re

P = '/home/z/my-project/scripts/generate_proposition.py'
s = open(P, encoding='utf-8').read()
n0 = len(s)

EDITS = []

def E(old, new):
    EDITS.append((old, new))

# --- imports + données -------------------------------------------------------
if 'import json' not in s:
    s = s.replace('import os\nimport sys\n', 'import json\nimport os\nimport sys\n', 1)
E("""# ---------------------------------------------------------------- donnees
jw = pd.read_csv(CSV_JW, encoding='utf-8-sig')
jours = jw['jours_go_cycle7']
tot_min, tot_med, tot_max = int(jours.min()), jours.median(), int(jours.max())
n_conf = int(jw['mouvement_confirme'].sum())
n_faible = len(jw) - n_conf
assert (n_conf, n_faible) == (21, 7), (n_conf, n_faible)
H_SPEC, H_IMG, H_MIRI = 2.5, 0.6, 1.2
bA = n_conf * H_SPEC
bB = n_faible * 2 * H_IMG
bC = 4 * H_SPEC
bD = 3 * H_MIRI
print(f"Cycle 7 : {len(jw)} candidates ; fenêtres {tot_min}-{tot_max} j "
      f"(médiane {tot_med:.0f}) ; mouvement confirmé : {n_conf}, faible : "
      f"{n_faible} ; budget A+B+C = {bA + bB + bC:.1f} h (+D {bD:.1f} h)")""",
"""# ---------------------------------------------------------------- donnees
jw = pd.read_csv(CSV_JW, encoding='utf-8-sig')
ROOT = '/home/z/my-project'
liste12 = pd.read_csv(f'{ROOT}/download/donnees/byw_cycle7_liste_tour12.csv',
                      encoding='utf-8-sig')
jours = jw['jours_go_cycle7']
tot_min, tot_med, tot_max = int(jours.min()), jours.median(), int(jours.max())
n_conf = int(jw['mouvement_confirme'].sum())
n_faible = len(jw) - n_conf
assert (n_conf, n_faible) == (21, 7), (n_conf, n_faible)
N_A12 = len(liste12)
H_SPEC, H_IMG, H_MIRI = 2.5, 0.6, 1.2
bA = N_A12 * H_SPEC + N_A12 * H_IMG
bB = n_faible * 4 * H_IMG
bC = 3 * H_SPEC
bCONT = H_SPEC
bD = 3 * H_MIRI
TOT12 = bA + bB + bC + bCONT
assert abs(TOT12 - 73.3) < 0.05, TOT12
print(f"Cycle 7 (tour 12) : {len(jw)} candidates ; fenêtres {tot_min}-{tot_max} j "
      f"(médiane {tot_med:.0f}) ; voie A : {N_A12} de {n_conf} ; "
      f"budget A(snapshots)+B(4 époques)+C+contingence = {TOT12:.1f} h")""")

# --- KPI ---------------------------------------------------------------------
E("""kpi_row(story, [
    ('28', 'candidates Y W2-only (24 sans spectre public)'),
    ('21 / 7', 'mouvement confirmé ≥ 3σ / faible < 3σ'),
    ('72,6 h', 'temps demandé (catégorie Medium ≤ 75 h)'),
    ('3ᵉ époque', 'baseline pour les 7 cibles B'),
])""",
"""kpi_row(story, [
    ('28', 'candidates Y W2-only (24 sans spectre public)'),
    ('15 / 7 / 6', 'sélectionnées (voie A) / imagerie d’abord (B) / en réserve'),
    ('73,3 h', 'temps demandé (catégorie Medium ≤ 75 h)'),
    ('4 époques', 'phasées sur le facteur de parallaxe (voie B)'),
])""")

# --- tableau résumé -----------------------------------------------------------
E('''"· NIRCam — imagerie F444W, trois époques (parallaxe) · option MIRI F770W "''',
  '''"· NIRCam — imagerie F444W (snapshots d’acquisition + quatre époques "
     "phasées parallaxe) · option MIRI F770W "''')
E('''    ['Cibles', "28 candidates Y détectées uniquement en bande W2 "
               "(CatWISE2020) : 21 à mouvement confirmé (≥ 3σ, voie A) et 7 à "
               "mouvement faible (< 3σ, voie B) ; 24 n'ont aucun spectre public, "''',
  '''    ['Cibles', "28 candidates Y détectées uniquement en bande W2 "
               "(CatWISE2020) : 21 à mouvement confirmé (≥ 3σ), dont les 15 "
               "mieux classées par le modèle de couleur recalibré forment la "
               "voie A, 7 à mouvement faible (< 3σ) la voie B et 6 restent en "
               "réserve ; 24 n'ont aucun spectre public, "''')
E('''    ['Temps demandé',
     "72,6 h : A ≈ 52,5 h (21 spectres NIRSpec) + B ≈ 12,6 h (7 × 3 époques "
     "NIRCam, la troisième en baseline pour la parallaxe) + C ≈ 7,5 h (suivi "
     "NIRSpec de 3 cibles B confirmées) ; 75 h est la frontière "
     "Medium/Large (Medium : > 25–≤ 75 h, accès exclusif de 12 mois par "
     "défaut ; Large : > 75 h, sans accès exclusif par défaut — aucune limite "
     "de taille n'est imposée) : le programme vise la catégorie Medium, et "
     "l'option D ≈ 3,6 h (MIRI des 3 plus rouges) amènerait le total à 76,2 h — "
     "estimations à confirmer par l'ETC et l'APT"],''',
  '''    ['Temps demandé',
     "73,3 h : A ≈ 46,5 h (15 spectres NIRSpec + 15 snapshots d'acquisition "
     "NIRCam F444W) + B ≈ 16,8 h (7 × 4 époques NIRCam phasées sur le facteur "
     "de parallaxe) + C ≈ 7,5 h (suivi NIRSpec de 3 cibles B confirmées, "
     "positions connues des époques B) + 2,5 h de contingence (une revisite) ; "
     "75 h est la frontière Medium/Large (Medium : > 25–≤ 75 h, accès exclusif "
     "de 12 mois par défaut) : le programme vise la catégorie Medium ; "
     "l'option D ≈ 3,6 h (MIRI) n'est pas chiffrée dans la demande — "
     "estimations à confirmer par l'ETC et l'APT"],''')

# --- §1 ----------------------------------------------------------------------
E('''"significativité (< 3σ). Nous demandons ≈ 75 heures au cycle 7 pour (i) "
     "spectroscopier directement les 21 candidates confirmées avec NIRSpec "
     "G395H/F290LP — type spectral, température effective, place dans la séquence "
     "des naines Y —, (ii) acquérir trois époques d'imagerie NIRCam F444W sur les 7 "''',
  '''"significativité (< 3σ). Nous demandons 73,3 heures au cycle 7 pour (i) "
     "spectroscopier les 15 candidates confirmées les mieux classées — "
     "classement du modèle de couleur recalibré sur l'étalon-or externe, deux "
     "exceptions documentées sur indices spectroscopiques — chacune précédée "
     "d'un snapshot d'acquisition NIRCam F444W puis suivie d'un spectre NIRSpec "
     "G395H/F290LP — type spectral, température effective, place dans la séquence "
     "des naines Y —, (ii) acquérir quatre époques d'imagerie NIRCam F444W sur les 7 "''')

# --- §2 parallaxe -------------------------------------------------------------
E('''"la spectroscopie directe, tandis que les 7 autres conservent le préalable "
     "astrométrique — trois époques NIRCam qui mesurent le mouvement propre en "
     "s’appuyant sur l’époque d’ancrage CatWISE (2015,40 ; base de 12,6 ans), "
     "une précision hors de portée du sol pour des sources de W2 ≈ 16 à 17. Le "
     "croisement Gaia DR4 du rapport d'analyse rappelle au passage que les "
     "distances photométriques dérivent au-delà de 120 pc (rapport médian de "
     "0,50) : pour les candidates de la voie B, l'imagerie à trois époques — "
     "l'ancre CatWISE ≈ 150-250 mas, la troisième époque NIRCam en baseline "
     "(+ 0,6 h par époque, + 4,2 h au total) — fournit un facteur de parallaxe "
     "qui fixera magnitude absolue et température.")''',
  '''"la spectroscopie directe, tandis que les 7 autres conservent le préalable "
     "astrométrique — quatre époques NIRCam phasées sur le facteur de parallaxe "
     "qui mesurent le mouvement propre en "
     "s’appuyant sur l’époque d’ancrage CatWISE (2015,40 ; base de 12,6 ans), "
     "une précision hors de portée du sol pour des sources de W2 ≈ 16 à 17. Le "
     "croisement Gaia DR4 du rapport d'analyse rappelle au passage que les "
     "distances photométriques dérivent au-delà de ~120 pc (rapport médian de "
     "0,50, cassure dominée par la sélection) : pour les candidates de la voie "
     "B, les quatre époques phasées donnent une incertitude de parallaxe de "
     "≈ 8 mas — 10 mesures pour 5 paramètres ajustés, 5 degrés de liberté — "
     "soit une parallaxe à 4-12σ pour toute naine Y à 10-30 pc, qui fixera "
     "magnitude absolue et température.")''')

# --- §2 rendement -------------------------------------------------------------
E('''"[3,95-4,25]</b>, et le rendement honnête devient <b>2 [0-6] à la limite "
     "stricte, 4-12 pour des excès W1 réalistes (+0,2 à +0,8 mag), sans "
     "exclure 0</b> — l'ancien « plancher 18 » est retiré : ce n'était pas un "
     "plancher. La demande n'en est pas affaiblie pour autant : ces sources "
     "sont les plus rouges et les plus rapides jamais criblées (W1 non "
     "détecté à ~19,8, mouvements jusqu'à 1 202 mas/an), et la calibration "
     "externe donne P(Y) > 50 % dès W1−W2 ≥ 3,7 — la borne haute des limites "''',
  '''"[3,95-4,25]</b>, et le rendement honnête devient <b>2 [0-6] à la limite "
     "stricte, 6 [2-11] pour un excès W1 réaliste de +0,4 mag (jusqu'à 12 à "
     "+0,8), sans exclure 0</b> — l'ancien « plancher 18 » est retiré : ce "
     "n'était pas un plancher. Le 12ᵉ tour publie la calibration complète "
     "(diagramme de fiabilité et validation croisée 5-folds : AUC hors "
     "échantillon 0,916, pas de surajustement à 2 paramètres pour 556 objets) "
     "et régénère le fichier par candidate, qui portait encore les valeurs "
     "périmées du 9ᵉ tour (dérive de version corrigée). La demande n'en est "
     "pas affaiblie pour autant : ces sources "
     "sont les plus rouges et les plus rapides jamais criblées (W1 non "
     "détecté à ~19,8, mouvements jusqu'à 1 202 mas/an) ; P(Y) ne dépasse "
     "50 % qu'au-delà de W1−W2 ≈ 4,1, plus rouge que toutes les limites du "
     "fichier — d'où le cadrage en intervalle et une liste classée par le "
     "même modèle. Chaque spectre tranche une candidate ; aucun nombre n'est "
     "promis. (Le contrôle interne aux 3 candidates typées SPHEREx est "
     "relativisé : 0,3 Y attendu sous le modèle recalibré contre 2 « Y0 » "
     "déclarées par les fits basse résolution — soit les vraies couleurs sont "
     "plus rouges que les limites, soit les fits sur appellent les Y ; le "
     "modèle dimensionne, le spectre type.) "''')

# --- §3 O1/O3 -----------------------------------------------------------------
E('''"l'article (3,0 à 12,6σ) confirme le drapeau du catalogue pour chacune ; pour "
    "les 7 à mouvement faible (< 3σ), trois époques NIRCam F444W mesurent le "''',
  '''"l'article (3,0 à 12,6σ) confirme le drapeau du catalogue pour chacune ; pour "
    "les 7 à mouvement faible (< 3σ), quatre époques NIRCam F444W mesurent le "''')
E('''"CatWISE 2015,40 + trois époques F444W, toutes en baseline) pour les "''',
  '''"CatWISE 2015,40 + quatre époques F444W phasées parallaxe, σ<sub>π</sub> ≈ "
    "8 mas) pour les "''')

# --- §4 ----------------------------------------------------------------------
E('''"B) : pour ces dernières seules, l'imagerie à trois époques précède toute "''',
  '''"B) : pour ces dernières seules, l'imagerie à quatre époques précède toute "''')

# --- §5 ----------------------------------------------------------------------
E('''     "Le programme suit deux voies parallèles, ordonnées par la significativité des "
     "mouvements propres déjà mesurés. <b>Voie A — spectroscopie directe</b> : les 21 "
     "candidates à mouvement confirmé (≥ 3σ, 224 à 1 202 mas/an) reçoivent chacune "
     "un spectre NIRSpec G395H/F290LP en fente fixe S200A1 — la fente du précédent "
     "GO-2124, la fente large S1600A1 étant réservée aux sources brillantes et aux "
     "séries temporelles — le réglage éprouvé sur "
     "les naines Y les plus froides ; deux heures sur source (visite de ≈ 2,5 h avec "
     "acquisitions) délivrent un rapport signal-bruit d'environ 100 par élément de "
     "résolution d'après le modèle photonique calibré du dossier de préparation. "
     "<b>Voie B — astrométrie d'abord</b> : les 7 candidates à mouvement faible "
     "(< 3σ, 150 à 382 mas/an) reçoivent trois époques NIRCam en bande F444W, "
     "espacées d'au moins 90 jours — idéalement 6 à 12 mois — de sorte que le "
     "mouvement propre se mesure proprement, la position CatWISE 2015,40 servant "
     "d'ancre ; avec trois époques, la parallaxe devient un objectif ferme (précision "
     "d'ancre ≈ 150-250 mas) ; la pose "
     "est courte (les sources à W2 ≈ 16–17 donnent un S/N très élevé en quelques "
     "minutes à 4,4 µm), l'essentiel du coût d'une visite étant l'acquisition de "
     "guide et le pointage. <b>Voie C — suivi</b> : trois des candidates de la voie B que "
     "l'imagerie confirmera rejoignent la file NIRSpec (une quatrième confirmation, "
     "si elle survient, relèverait d'un temps discrétionnaire ou du cycle suivant). Tous les chiffrages sont des "
     "estimations de travail, à consolider avec l'Exposure Time Calculator et l'APT "
     "lors de la préparation.")''',
  '''     "Le programme suit deux voies parallèles, ordonnées par la significativité des "
     "mouvements propres déjà mesurés et classées par le modèle de couleur "
     "recalibré. <b>Voie A — spectroscopie référencée par snapshot</b> : les 15 "
     "candidates retenues (sur 21 à mouvement confirmé ; 224 à 1 202 mas/an) "
     "reçoivent chacune un snapshot d'acquisition NIRCam F444W puis, à quelques "
     "semaines, un spectre NIRSpec G395H/F290LP en fente fixe S200A1 — la fente "
     "du précédent GO-2124, la fente large S1600A1 étant réservée aux sources "
     "brillantes et aux séries temporelles — le réglage éprouvé sur "
     "les naines Y les plus froides ; deux heures sur source (visite de ≈ 2,5 h) "
     "délivrent un rapport signal-bruit d'environ 100 par élément de "
     "résolution d'après le modèle photonique du dossier de préparation, "
     "cohérent avec le repère de sensibilité JDox publié (budget de bruit par "
     "cible livré). "
     "<b>Voie B — astrométrie d'abord</b> : les 7 candidates à mouvement faible "
     "(< 3σ, 150 à 382 mas/an) reçoivent quatre époques NIRCam en bande F444W, "
     "<i>phasées sur le facteur de parallaxe</i> — les dates sont optimisées par "
     "cible (recherche exhaustive sur la grille de visibilité, "
     "tour12_parallax_epochs.py) et donnent σ<sub>π</sub> ≈ 8 mas (10 mesures, "
     "5 paramètres, 5 degrés de liberté), une parallaxe ferme pour toute naine "
     "Y à ~30 pc ; la position CatWISE 2015,40 servant "
     "d'ancre ; la pose "
     "est courte (les sources à W2 ≈ 16–17 donnent un S/N très élevé en quelques "
     "minutes à 4,4 µm), l'essentiel du coût d'une visite étant l'acquisition de "
     "guide et le pointage. <b>Voie C — suivi</b> : trois des candidates de la voie B que "
     "l'imagerie confirmera rejoignent la file NIRSpec (leurs positions sont "
     "alors connues des époques d'imagerie — pas de snapshot nécessaire). Tous les chiffrages sont des "
     "estimations de travail, à consolider avec l'Exposure Time Calculator et l'APT "
     "lors de la préparation.")
para(story,
     "<b>Acquisition des cibles — le problème W2-only et sa solution.</b> Les 28 "
     "sources n'ont aucune contrepartie optique ou proche infrarouge : "
     "l'acquisition WATA standard de NIRSpec, menée dans les filtres F110W/F140X, "
     "ne les voit pas, et les positions prédites depuis CatWISE 2015,40 et les "
     "mouvements propres portent une incertitude de 0,6 à 1,8 pouce aux époques "
     "2028-2029 (erreur de PM × 13 ans + centroïde) — face à une fente de 0,2 "
     "pouce. Le programme acquiert donc chaque cible spectroscopique par "
     "<b>pointage aveugle référencé</b> : (i) un snapshot NIRCam F444W de 0,6 h "
     "mesure la position réelle de la cible à l'époque d'observation (S/N ≈ 300 "
     "en ~76 s) sur les étoiles de référence Gaia DR4 — la requête d'archive "
     "confirme ≥ 10 références plus brillantes que G = 21,5 dans chaque champ "
     "(médiane 32 ; distorsion résolue par TweakReg) ; (ii) la visite NIRSpec "
     "pointe la position mesurée, propagée sur les quelques semaines jusqu'à la "
     "spectroscopie. Le budget d'erreur résiduel — 67 mas de pointage aveugle "
     "téléscope (Sohn 2026, JWST-STScI-009458) en quadrature avec ~40 mas de "
     "rappel de champ et ~10 mas de propagation de PM — donne ≈ 80 mas "
     "radiaux, soit ≥ 93 % de probabilité de placer la cible dans la fente par "
     "visite ; une revisite de contingence (2,5 h) est budgétée. La première "
     "pose scientifique sert de vérification (flux au niveau attendu). En "
     "alternative à tester dans l'ETC officiel, le WATA avec filtre CLEAR a "
     "réussi sur WISE 0855, la naine la plus rouge connue (Luhman et al. 2024) : "
     "nos cibles sont 2 à 3 magnitudes plus faibles, la base snapshot est "
     "conservée.")''')

E('''               ['A — Spectroscopie directe',
                'NIRSpec G395H/F290LP, fente S200A1', '21 (PM ≥ 3σ)',
                '≈ 2,5 h (2 h sur source)', '≈ 52,5 h'],
               ['B — Imagerie astrométrique',
                'NIRCam F444W, 3 époques espacées ≥ 90 j', '7 (PM < 3σ)',
                '≈ 0,6 h par époque', '≈ 12,6 h'],
               ['C — Suivi spectroscopique',
                'NIRSpec G395H/F290LP des cibles B confirmées', '3 (choix Medium)',
                '≈ 2,5 h', '≈ 7,5 h'],
               ['D — Option MIRI (les plus rouges)',
                'MIRI F770W, W1−W2 > 3,5', '3 (option)',
                '≈ 1,2 h', '≈ 3,6 h'],
               ['<b>Total A+B+C</b>', '—', '24 + 3 confirmées', '—', '<b>≈ 72,6 h</b>'],
           ],
           [0.20, 0.30, 0.13, 0.20, 0.17],
           caption="Budget de temps indicatif (pré-ETC), deux voies. Le suivi C est "
                   "dimensionné à trois cibles confirmées — le budget naturel à "
                   "quatre (10,0 h) porterait le total à 75,1 h, franchissant la "
                   "frontière Medium/Large de 75 h : le programme reste en "
                   "catégorie Medium (> 25–≤ 75 h, accès exclusif de 12 mois par "
                   "défaut) ; le temps non consommé est rendu à l'observatoire, et "
                   "l'option MIRI (D, total avec option 76,2 h) n'est pas chiffrée "
                   "dans la demande.",''',
  '''               ['A — Spectroscopie',
                'NIRSpec G395H/F290LP, fente S200A1', '15 (sur 21 PM ≥ 3σ)',
                '≈ 2,5 h (2 h sur source)', '≈ 37,5 h'],
               ['A’ — Snapshots d’acquisition',
                'NIRCam F444W, position référencée', '15 (mêmes cibles)',
                '≈ 0,6 h', '≈ 9,0 h'],
               ['B — Imagerie astrométrique',
                'NIRCam F444W, 4 époques phasées parallaxe', '7 (PM < 3σ)',
                '≈ 0,6 h par époque', '≈ 16,8 h'],
               ['C — Suivi spectroscopique',
                'NIRSpec G395H/F290LP des cibles B confirmées', '3 (positions connues)',
                '≈ 2,5 h', '≈ 7,5 h'],
               ['Contingence',
                'une revisite (échec de placement de fente)', '1', '≈ 2,5 h', '≈ 2,5 h'],
               ['D — Option MIRI (les plus rouges)',
                'MIRI F770W, W1−W2 > 3,5', '3 (option, non chiffrée)',
                '≈ 1,2 h', '≈ 3,6 h'],
               ['<b>Total A+A’+B+C+cont.</b>', '—', '15 + 7 + 3 + 1', '—', '<b>≈ 73,3 h</b>'],
           ],
           [0.20, 0.30, 0.13, 0.20, 0.17],
           caption="Budget de temps indicatif (pré-ETC), 12ᵉ tour : liste de "
                   "spectroscopie resserrée à 15 (modèle de couleur recalibré), "
                   "snapshot d'acquisition par cible spectroscopique, quatre "
                   "époques phasées parallaxe pour la voie B, une revisite de "
                   "contingence budgétée. Le programme reste en "
                   "catégorie Medium (> 25–≤ 75 h, accès exclusif de 12 mois par "
                   "défaut) ; le temps non consommé est rendu à l'observatoire, et "
                   "l'option MIRI (D) n'est pas chiffrée "
                   "dans la demande.",''')

E('''"Trois garde-fous structurants. D'abord, la séparation des voies protège le "
     "temps télescope : les 21 candidates à mouvement confirmé ne risquent pas "
     "l'échec astrométrique — leur mouvement est déjà mesuré — et aucune heure de "
     "NIRSpec n'est engagée sur la voie B avant que l'imagerie n'ait écarté les "
     "contaminants ; l'échec d'une cible de la voie B ne coûte que deux visites "
     "d'imagerie (≈ 1,2 h).''',
  '''"Trois garde-fous structurants. D'abord, la séparation des voies protège le "
     "temps télescope : les 15 cibles à mouvement confirmé ne risquent pas "
     "l'échec astrométrique — leur mouvement est déjà mesuré — et aucune heure de "
     "NIRSpec n'est engagée sur la voie B avant que l'imagerie n'ait écarté les "
     "contaminants ; l'échec d'une cible de la voie B ne coûte que des visites "
     "d'imagerie (≈ 2,4 h), et les 6 candidates en réserve absorbent les "
     "décisions de déscope."''')

E('''"au plus) sur les fenêtres 2027 pourrait devancer le cycle 7 pour le trio le "
     "mieux noté par le modèle de rendement — J194046.45+804155.2, "
     "J181011.19+654319.0 et J195303.00+770413.4 (P(Y) ≥ 0,75, toutes trois à "
     "mouvement confirmé, fenêtres 2027 de 217 à 365 jours ; ≈ 11 h pour trois "
     "spectres NIRSpec charges comprises) — d'autant que la seule fenêtre qui se "
     "referme est spectroscopique et à 3–5 µm : SPHEREx livre déjà des naines "
     "froides (Rustamkulov et al. 2026 ; Cepeda-Arroita & Rebolo 2026 : 452 "
     "nouvelles T/Y dont 3 de nos candidates, à R ≈ 40-130), sans atteindre la "
     "résolution R ≈ 2 700 du typage ; Euclid DR1 et LSST DR1, elles, ne voient ''',
  '''"refondée (~12 h, demande séparée) sur le trio le plus rouge — "
     "J194046.45+804155.2, "
     "J181011.19+654319.0 et J195303.00+770413.4 (toutes trois à "
     "mouvement confirmé, fenêtres 2027 de 217 à 365 jours) — testerait le "
     "modèle de rendement qui dimensionne cette demande : 1 [0-3] Y attendues "
     "sous le modèle recalibré ; une Y0 confirmée soutient le scénario censuré "
     "et la voie A à 15 cibles, un trio tout-T plaide pour un déscope vers les "
     "6-8 plus rouges — dans les deux cas, les spectres convertissent une "
     "statistique de couleur en types avant l'échéance du cycle 7 (≈ fin "
     "septembre 2027). Contexte factuel : SPHEREx livre des naines "
     "froides (Rustamkulov et al. 2026 ; Cepeda-Arroita & Rebolo 2026 : 452 "
     "nouvelles T/Y dont 3 de nos candidates, à R ≈ 40-130), sans atteindre la "
     "résolution R ≈ 2 700 du typage ; Euclid DR1 et LSST DR1, elles, ne voient ''')

# --- §7 risques ---------------------------------------------------------------
E('''"peuvent encore imiter une source W2-only. Atténuation : l'imagerie à trois "
    "époques précède toute spectroscopie pour elles ; une candidate non confirmée "
    "n'aura consommé que ≈ 1,2 h. Les 21 candidates à mouvement confirmé (≥ 3σ) "
    "sont, elles, affranchies de ce risque — une source extragalactique est "
    "immobile.",''',
  '''"peuvent encore imiter une source W2-only. Atténuation : l'imagerie à quatre "
    "époques précède toute spectroscopie pour elles ; une candidate non confirmée "
    "n'aura consommé que ≈ 2,4 h. Les 21 candidates à mouvement confirmé (≥ 3σ) "
    "sont, elles, affranchies de ce risque — une source extragalactique est "
    "immobile.",
    "<b>Acquisition des cibles.</b> Les sources W2-only sont invisibles dans les "
    "filtres d'acquisition F110W/F140X et leurs positions prédites portent 0,6 à "
    "1,8 pouce d'incertitude — la stratégie d'acquisition (section 5) le résout "
    "par snapshots NIRCam et pointages aveugles référencés (≥ 93 % de capture "
    "par visite, une revisite de contingence budgétée) ; l'option WATA-CLEAR "
    "(précédent WISE 0855) sera testée par cible dans l'ETC officiel.",''')
E('''"les centroïdes F444W (résolution ≈ 0,14 pouce) des visées NIRCam serviront de "
    "référence absolue pour la voie B.",''',
  '''"les centroïdes F444W (résolution ≈ 0,14 pouce), rappelés à Gaia DR4 par la "
    "solution de distorsion TweakReg, serviront de "
    "référence absolue pour la voie B et les snapshots d'acquisition.",''')
E('''"<b>Planification.</b> La voie B exige trois époques par cible dans des fenêtres "
    "(ou fenêtres longues) compatibles ; toutes les configurations ouvertes de "
    "l'année GO le permettent. Une époque manquée bascule sur la fenêtre suivante "
    "sans perte scientifique majeure.",''',
  '''"<b>Planification.</b> La voie B exige quatre époques par cible dans des fenêtres "
    "compatibles ; l'optimisation du facteur de parallaxe (section 5) a vérifié "
    "qu'une combinaison valide de 4 dates existe pour chaque cible sur la grille "
    "de visibilité. Une époque manquée bascule sur la fenêtre suivante au prix "
    "d'une perte modérée de précision de parallaxe (une cinquième époque, en "
    "option, rachète ~10 %).",''')

# --- §8 transparence -----------------------------------------------------------
E('''"jour du 10ᵉ tour (15/12/2026) : qualification Medium/Large du budget, "
     "spectres SPHEREx existants explicités, argument DDT recentré sur la fenêtre "
     "3–5 µm.")''',
  '''"jour du 12ᵉ tour (16/12/2026) : stratégie d'acquisition (snapshots NIRCam + "
     "pointages aveugles référencés), quatre époques phasées parallaxe pour la "
     "voie B, liste de spectroscopie resserrée à 15 par le modèle de couleur "
     "recalibré, ancre ETC réconciliée avec le repère publié, plan de réduction "
     "ajouté ; le protocole d'anonymisation (retirer noms d'auteurs et liens de "
     "dépôt de la version soumise) est détaillé dans le dossier de préparation.")''')

# --- §9 ------------------------------------------------------------------------
E('''"(voies A et C), afin de consolider les 72,6 h demandées (catégorie Medium "
    "visée ; l'option MIRI).",''',
  '''"(voies A et C), afin de consolider les 73,3 h demandées (catégorie Medium "
    "visée) ; les tests WATA-CLEAR s'ajoutent à la feuille de saisie JDox.",''')
E('''"contraintes à trois époques pour la voie B et groupes de visites alignés sur "''',
  '''"contraintes à quatre époques phasées parallaxe, snapshots d'acquisition et "
    "groupes de visites alignés sur "''')

# --- nouvelle section réduction (insérée avant la section Données/anonymat) ----
E('''# ---------------------------------------------------------------- 8
chapter(story, '8. Données, anonymat et communauté')''',
  '''# ---------------------------------------------------------------- 8
chapter(story, '8. Plan de réduction et d’analyse des données')
para(story,
     "<b>Spectroscopie NIRSpec.</b> Les données sont traitées avec le pipeline "
     "STScI (jwst, version figée en phase II) : detector1 (darks, linéarité, "
     "détection de sauts), spec2 (flat-field, corrections de path-loss et "
     "bar-shadow pour source ponctuelle, calibration photométrique, extraction "
     "1-D optimale), spec3 (rejet des valeurs aberrantes, rééchantillonnage, "
     "combinaison des poses nodded). Observant depuis l'espace, le programme "
     "n'a aucune correction tellurique à appliquer ; le bruit 1/f noté dans "
     "les premières réductions à fente fixe est pris en charge par le pipeline "
     "et vérifié sur les trames 2-D. Produits : un spectre calibré en flux par "
     "cible (2,9–5,1 µm, R ≈ 2 700), calibration systématique ~5 %. Le typage "
     "utilise les indices de bandes H<sub>2</sub>O/CH<sub>4</sub>/CO de la "
     "séquence de référence, recoupés sur les grilles Sonora (Marley et al. "
     "2021) ; la caractérisation atmosphérique (température effective, "
     "gravité, métallicité, chimie hors équilibre) procède par retrieval "
     "spectral avec un cadre standard (modèles directs de classe "
     "petitRADTRANS), validé sur des spectres simulés au S/N atteint avant "
     "application — la même chaîne récemment appliquée aux naines Y les plus "
     "froides.")
para(story,
     "<b>Astrométrie et photométrie NIRCam.</b> calwebb_image2/image3 avec la "
     "solution astrométrique TweakReg rappelée à Gaia DR4 (chaque champ compte "
     "≥ 10 étoiles de référence, médiane 32 — vérifié par requête d'archive) ; "
     "photométrie PSF avec les modèles WebbPSF, photométrie d'ouverture en "
     "contrôle. L'ajustement à cinq paramètres (position, mouvement propre, "
     "parallaxe) sur les quatre époques et l'ancre CatWISE 2015,40 (σ<sub>π</sub> "
     "≈ 8 mas) est mené avec les scripts livrés ; les magnitudes absolues "
     "combinent parallaxes et types spectraux. <b>Livrables et calendrier.</b> Les "
     "spectres réduits et la table astrométrique rejoignent MAST sous la règle "
     "des douze mois de droits exclusifs puis deviennent publics ; les scripts "
     "d'analyse, les produits intermédiaires et le catalogue final (types, "
     "distances, cinématique) sont publiés avec les données sur le dépôt du "
     "projet, comme tous ses produits depuis la première livraison. Les "
     "premiers spectres sont attendus dans les semaines qui suivent les "
     "premières fenêtres 2028B ; le programme complet tient dans l'année du "
     "cycle 7.")

# ---------------------------------------------------------------- 9
chapter(story, '9. Données, anonymat et communauté')''')
E('''# ---------------------------------------------------------------- 9
chapter(story, '9. Prochaines étapes')''',
  '''# ---------------------------------------------------------------- 10
chapter(story, '10. Prochaines étapes')''')

ok, ko = 0, []
for old, new in EDITS:
    if old in s:
        s = s.replace(old, new, 1)
        ok += 1
    else:
        ko.append(old[:70])
open(P, 'w', encoding='utf-8').write(s)
print(f'{ok}/{len(EDITS)} remplacements appliqués')
for k in ko:
    print('ÉCHEC :', k)
