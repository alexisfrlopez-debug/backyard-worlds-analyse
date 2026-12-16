#!/usr/bin/env python3
"""Patch tour 12 de generate_preparation_phase1.py."""
P = '/home/z/my-project/scripts/generate_preparation_phase1.py'
s = open(P, encoding='utf-8').read()
EDITS = []


def E(old, new):
    EDITS.append((old, new))


# --- § imagerie : 4 époques ----------------------------------------------------
E('''     f"par l'acquisition d'étoile guide et le pointage — ≈ 0,6 h par "
     f"époque — soit ≈ 12,6 h pour les 21 époques de la voie B (7 candidates à "
     f"mouvement faible, trois époques par cible : la parallaxe est désormais "
     f"un objectif ferme).")''',
  '''     f"par l'acquisition d'étoile guide et le pointage — ≈ 0,6 h par "
     f"époque — soit ≈ 16,8 h pour les 28 époques de la voie B (7 candidates à "
     f"mouvement faible, quatre époques par cible <b>phasées sur le facteur de "
     f"parallaxe</b> : les dates optimisées par cible sont livrées dans "
     f"<i>byw_voieB_epoques_parallaxe.csv</i> et donnent σ<sub>π</sub> ≈ 8 mas "
     f"— 10 mesures, 5 paramètres, 5 degrés de liberté ; une cinquième époque "
     f"en option ne rachète que ~10 %). Aux 28 époques s'ajoutent les 15 "
     f"snapshots d'acquisition de la voie A (même coût unitaire).")''')

# --- § spectroscopie : ancre réparée -------------------------------------------
E('''     "<b>Contrôle de cohérence repris au tour 10</b> (l'ancienne "
     "formulation « conforme aux sensibilités publiées » était "
     "mathématiquement incohérente et est retirée). Par mise à l'échelle "
     "S/N ∝ F·√t, le modèle interne implique S/N = 10 par élément à "
     "AB 22,1 en 10 ks — ~2 mag de moins que le repère publié JDox "
     "(S/N = 10 vers AB 24-24,5 en 10 ks) ; à AB 24,5 le modèle ne donne "
     "que S/N ≈ 1,5. L'écart vient d'hypothèses délibérément "
     "conservatrices (rendement total 0,22, fond élevé, extraction "
     "large) : les S/N du tableau sont des <b>planchers</b>, pas des "
     "mesures, et l'ETC officiel du STScI — à exécuter à l'ouverture de "
     "l'appel — ne peut que les relever. Le budget de 2 h sur source "
     "par spectre, bâti sur ce modèle, est donc robuste par "
     "construction.")''',
  '''     "<b>Contrôle de cohérence RÉPARÉ au tour 12</b> (le contrôle du tour 10 "
     "déviait d'une erreur de mise à l'échelle, corrigée ici). L'ancre du "
     "tour 10 — « S/N = 10 à AB 22,1 en 10 ks, soit ~2 mag sous le repère "
     "JDox » — avait été dérivée par la loi S/N ∝ F·√t, qui n'est valable "
     "qu'en régime limité par le fond ; or à 47 µJy en 2 h le modèle est "
     "limité par la source (n<sub>s</sub> ≈ 107 n<sub>b</sub> : S/N ≈ "
     "√n<sub>s</sub> ∝ √F·√t). En résolvant l'équation complète "
     "n<sub>s</sub>/√(n<sub>s</sub>+n<sub>b</sub>) = 10 en 10 ks, le modèle "
     "atteint S/N = 10 par élément à <b>AB 24,5 en 10 ks — conforme au "
     "repère publié JDox</b> (S/N = 10 vers AB 24-24,5), et non « 2 mag en "
     "dessous ». Les S/N du tableau sont donc des estimations nominales "
     "d'un modèle qui reproduit le repère publié ; l'incertitude dominante "
     "est le flux estimé (F444W = W2 + 3,34 ± 0,6 mag → S/N × 0,57-1,74), "
     "et l'ETC officiel du STScI — à exécuter à l'ouverture de l'appel — "
     "reste l'arbitre. Le budget de 2 h sur source par spectre, bâti sur ce "
     "modèle, est robuste par construction. Le <b>budget de bruit par cible</b> "
     "(flux, électrons source et fond, régime, S/N à 2 h et sensibilité au "
     "flux) est publié dans <i>byw_bruit_par_cible.csv</i> pour les 28 "
     "candidates.")''')

# --- bullets ETC : feuille + TA -------------------------------------------------
E('''    "<b>À saisir dans l'ETC officiel (une fois l'appel publié)</b> — la "
    "feuille de saisie complète du 11ᵉ tour est livrée dans "
    "<i>byw_etc_jdox_saisie.csv</i> (42 lignes, une par calcul JDox : 21 "
    "NIRSpec Fixed Slit + 21 époques NIRCam, avec par cible la densité de "
    "flux, le fond, la trame et le S/N plancher attendu) ; la recette : classeur "''',
  '''    "<b>À saisir dans l'ETC officiel (une fois l'appel publié)</b> — la "
    "feuille de saisie est livrée dans "
    "<i>byw_etc_jdox_saisie.csv</i> (une ligne par calcul JDox : spectroscopie "
    "des 15 cibles de la voie A + époques NIRCam, avec par cible la densité de "
    "flux, le fond, la trame et le S/N attendu ; à étendre aux calculs "
    "d'acquisition WATA-CLEAR du tour 12) ; la recette : classeur "''')
E('''    "benchmark JDox (S/N = 10 en ~10 ks) qui permet de recaler nos "
    "estimations ; classeur « NIRCam Imaging », F444W, trame complète, "
    "S/N attendu > 300 en pose de l'ordre de la minute.",
    "<b>Acquisition de cible NIRSpec</b> : pas de contrepartie optique — "
    "l'acquisition (WATA) se fera sur la source elle-même, détectable à "
    "F444W ≈ AB 18,6-19,9 ; à valider dans APT lors de la phase II.",
])''',
  '''    "benchmark JDox (S/N = 10 en ~10 ks) que le modèle reproduit désormais "
    "exactement (AB 24,5) ; classeur « NIRCam Imaging », F444W, trame complète, "
    "S/N attendu > 300 en pose de l'ordre de la minute ; classeur "
    "« NIRSpec Target Acquisition » : test WATA filtre CLEAR par cible de la "
    "voie A (précédent WISE 0855 — Luhman et al. 2024 : CLEAR, NRSRAPID, "
    "SUB2048 — source ~2-3 mag plus brillante que les nôtres : faisabilité à "
    "trancher par l'ETC).",
])''')

# --- squelette APT : 15 + snapshots + 4 époques + TA ----------------------------
E('''     "<b>Squelette recommandé pour la phase II (deux voies).</b> Voie B : "
     "7 candidates à mouvement faible × 3 époques NIRCam F444W (visites "
     "indépendantes), dither court à 4 pas sous-pixel, pose pure ~1 min, "
     "espacement contraint à ≥ 90 jours en posant chaque époque dans une "
     "fenêtre de visibilité différente (les fenêtres GO Cycle 7 de chaque "
     "cible, déjà calculées, sont dans "
     "<i>byw_y_jwst_cycle7_plan.csv</i>). Voie A : une visite NIRSpec par "
     "candidate à mouvement confirmé (21), plus les candidates de la voie B "
     "que l'imagerie confirme (≤ 4) — même détecteur/pente, acquisition "
     "WATA sur la source (détectable à F444W ≈ AB 18,6-19,9). Option MIRI "
     "F770W pour les 3 candidates les plus rouges (W1−W2 > 3,5). Les "
     "mouvements propres sont renseignés dans les fichiers d'import, à "
     "l'époque du catalogue : APT propage les positions à la date "
     "d'observation. Les visites se groupent par fenêtre de visibilité "
     "pour lisser la charge annuelle.")''',
  '''     "<b>Squelette recommandé pour la phase II (12ᵉ tour).</b> Voie B : "
     "7 candidates à mouvement faible × 4 époques NIRCam F444W (visites "
     "indépendantes), dither court à 4 pas sous-pixel, pose pure ~1 min, "
     "les dates PHASÉES SUR LE FACTEUR DE PARALLAXE livrées par cible dans "
     "<i>byw_voieB_epoques_parallaxe.csv</i> (chaque combinaison vérifiée "
     "contre les fenêtres GO Cycle 7 de "
     "<i>byw_y_jwst_cycle7_plan.csv</i>). Voie A : par cible spectroscopique "
     "(15), d'abord une visite NIRCam F444W d'acquisition (snapshot, ~1 min "
     "de pose, S/N ≈ 300), puis à quelques semaines la visite NIRSpec — "
     "le pointage aveugle à la position mesurée et propagée remplace la "
     "WATA, impossible ici (sources invisibles dans les filtres "
     "d'acquisition F110W/F140X ; incertitude de position prédictive "
     "0,6-1,8\" à 2028-2029, contre une demi-fente de 0,1\") ; le budget "
     "d'erreur résiduel (67 mas pointage Sohn 2026 + ~40 mas rappel Gaia "
     "DR4 + ~10 mas propagation) donne ≥ 93 % de capture par visite, une "
     "revisite de contingence est budgétée ; chaque champ NIRCam compte "
     "≥ 10 étoiles de référence G ≤ 21,5 (médiane 32 — "
     "<i>byw_champs_references_gaia.csv</i>). Les candidates de la voie B "
     "que l'imagerie confirme (≤ 3) rejoignent la file NIRSpec sans "
     "snapshot (positions connues des époques B). Option MIRI "
     "F770W pour les 3 candidates les plus rouges (W1−W2 > 3,5). Les "
     "mouvements propres sont renseignés dans les fichiers d'import, à "
     "l'époque du catalogue : APT propage les positions à la date "
     "d'observation. Les visites se groupent par fenêtre de visibilité "
     "pour lisser la charge annuelle.")''')

# --- calendrier : DDT refondue --------------------------------------------------
E('''    ['Voie rapide', 'DDT 2027 (≤ ~15 h, à tout moment)', 'décision pour le top-3'],''',
  '''    ['Voie rapide', 'pilote DDT 2027 refondé (~12 h, demande séparée)',
     'test du modèle de rendement (trio le plus rouge)'],''')

# --- checklist : 1 champ en attente (dérive 3 vs 1 corrigée) ---------------------
E('''    "<b>Fait (déc. 2026)</b> : traduction anglaise (brouillon de dépôt) ; "
    "écran MAST (36 requêtes PM-conscientes, 0 doublon, 3 champs en attente) ; dossier ETC "
    "complet avec estimations calibrées ; fichiers d'import APT (28 + 7).",''',
  '''    "<b>Fait (déc. 2026)</b> : traduction anglaise (brouillon de dépôt) ; "
    "écran MAST (36 requêtes PM-conscientes, 0 doublon, 34/35 champs criblés, "
    "1 en attente au portail — J065229) ; dossier ETC "
    "complet avec budget de bruit par cible publié ; fichiers d'import APT "
    "(28 + 7) ; feuille de saisie JDox ; époques phasées parallaxe et champs "
    "de référence Gaia vérifiés (tour 12).",''')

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
