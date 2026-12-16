#!/usr/bin/env python3
"""Patch de generate_preparation_phase1.py — tour 6 (PM-conscient, deux voies)."""
P = '/home/z/my-project/scripts/generate_preparation_phase1.py'
src = open(P, encoding='utf-8').read()

# ---- KPI ----
src = src.replace(
    """kpi_row(story, [
    ('35', 'requêtes cône MAST exécutées'),
    ('0', 'doublon JWST sur les candidates'),
    ('28 + 7', 'cibles au format d\\u2019import APT'),
    ('≈ 70 h', 'budget Cycle 7 confirmé robuste'),
])""",
    """kpi_row(story, [
    ('36', 'requêtes cône MAST exécutées (PM-conscientes)'),
    ('0', 'doublon JWST sur les candidates'),
    ('28 + 7', 'cibles au format d\\u2019import APT (PM renseignés)'),
    ('≈ 71 h', 'budget Cycle 7 deux voies (≤ 75 h avec option MIRI)'),
])""")

# ---- En bref ----
src = src.replace(
    '"anglaise, écran de duplication MAST, calculs ETC et squelette APT. "\n'
    '     "Trois sont désormais exécutées — la traduction fait l\'objet d\'un "\n'
    '     "document séparé — et ce dossier en consigne les résultats : l\'écran "\n'
    '     "MAST a été passé <i>pour de vrai</i> via l\'API publique de l\'archive "\n'
    '     "(désormais joignable, contrairement aux sessions précédentes), le "',
    '"anglaise, écran de duplication MAST, calculs ETC et squelette APT. "\n'
    '     "Trois sont exécutées — la traduction fait l\'objet d\'un document "\n'
    '     "séparé — et ce dossier en consigne les résultats : l\'écran MAST a "\n'
    '     "été passé <i>pour de vrai</i> via l\'API publique de l\'archive, puis "\n'
    '     "<b>repassé en tenant compte des mouvements propres réels des cibles</b> "\n'
    '     "(tour 6 : les positions CatWISE2020 datent de mai 2015 et les 28 Y ont "\n'
    '     "des mouvements propres mesurés de 150 à 1 202 mas/an, d\'où des cônes "\n'
    '     "élargis à 20-35 secondes d\'arc), le "',)

# ---- §1 Méthode ----
src = src.replace(
    '''     "<b>Méthode.</b> Requêtes de cône sur le service CAOM de l'archive "
     "(Mast.Caom.Cone, API v0) : 18 secondes d'arc autour des positions "
     "CatWISE2020 pour les 27 candidates Y criblées (leurs mouvements propres "
     "sont non mesurés ou négligeables), et 94 secondes d'arc autour des "
     "positions <i>prédites à l'époque 2026,5</i> pour les 7 candidates "''',
    '''     "<b>Méthode (tour 6, PM-consciente).</b> Requêtes de cône sur le "
     "service CAOM de l'archive (Mast.Caom.Cone, API v0) : pour les 28 "
     "candidates Y, cônes de <b>20 à 35 secondes d'arc</b> autour des "
     "positions CatWISE2020 — toutes ont un mouvement propre mesuré dans la "
     "Table 1 (150 à 1 202 mas/an) et les positions datent de l'époque "
     "MJD 57170 (28 mai 2015) : le rayon couvre la dérive complète de chaque "
     "cible jusqu'à la fin du cycle 7 (2029, jusqu'à 17 secondes) plus la marge "
     "d'appariement de 18\" ; et 94 secondes d'arc autour des "
     "positions <i>prédites à l'époque 2026,5</i> pour les 7 candidates "''')

# ---- Leçon de méthode : 35 cibles ----
src = src.replace(
    '"les 35 candidates du programme sont toutes des cibles fixes — mais "',
    '"les 35 cibles du programme sont toutes des cibles fixes — mais "')

# ---- Résultat bullet ----
src = src.replace(
    'f"moins de 18\\" de {len(hst_cibles)} candidates Y ({\', \'.join(hst_cibles)}"',
    'f"moins de 18 secondes de {len(hst_cibles)} candidates Y ({\', \'.join(hst_cibles)}"')

# ---- Un champ en attente -> deux + un ----
src = src.replace(
    '''    "<b>Un champ en attente.</b> J065229.89−595729.9 (rang 12 du classement) "
    "est dans le plan galactique : la requête serveur dépasse 250 s à tous "
    "les rayons essayés (jusqu'à 3,6\\"). À passer dans le portail MAST en "
    "phase II — procédure : recherche par position, rayon 18\\", filtre "
    "« JWST », vérifier la colonne « Instrument ».",''',
    '''    "<b>Deux champs Y en attente, plus un côté file sol.</b> "
    "J065229.89−595729.9 (rang 12, plan galactique) et "
    "J181011.19+654319.0 (proche du pôle écliptique) dépassent le délai "
    "serveur à tous les rayons essayés ; J182341.71+631525.0 (métallicité) "
    "idem. À passer dans le portail MAST en phase II — procédure : recherche "
    "par position, rayon 20-35\\", filtre « JWST », vérifier la colonne "
    "« Instrument ».",''')

# ---- caption table missions ----
src = src.replace(
    'f"Les {len(mast)} appariements des 35 requêtes, par "',
    'f"Les {len(mast)} appariements des 36 requêtes, par "')

# ---- §2 : imagerie, budget deux voies ----
src = src.replace(
    'f"époque, ≈ 34 h pour 56 époques.")',
    'f"époque — soit ≈ 8,4 h pour les 14 époques de la voie B '
    '(7 candidates à mouvement faible).")')

# ---- §3 : table fichiers APT ----
src = src.replace(
    """    ['cibles_apt_import.csv', '28', 'Aucun (W2 seule : non fiable)',
     'Aucun', 'Import APT phase II du programme Cycle 7'],""",
    """    ['cibles_apt_import.csv', '28', 'PM Table 1 (mas/an)',
     'Aucune ; époque CatWISE 2015,396',
     'Import APT phase II du programme Cycle 7'],""")

# ---- §3 : squelette ----
src = src.replace(
    '''     "<b>Squelette recommandé pour la phase II.</b> Composante A : 28 cibles "
     "× 2 époques NIRCam F444W (visites indépendantes), dither court à 4 "
     "pas sous-pixel, pose pure ~1 min, espacement contraint à ≥ 90 jours "
     "en posant chaque époque dans une fenêtre de visibilité différente "
     "(les fenêtres GO Cycle 7 de chaque cible, déjà calculées, sont dans "
     "<i>byw_y_jwst_cycle7_plan.csv</i>). Composante B : une visite NIRSpec "
     "par candidate confirmée (≤ 14), même détecteur/pente, acquisition "
     "WATA sur la source, contrainte après-composante-A. Les visites se "
     "groupent par fenêtre de visibilité pour lisser la charge annuelle.")''',
    '''     "<b>Squelette recommandé pour la phase II (deux voies).</b> Voie B : "
     "7 candidates à mouvement faible × 2 époques NIRCam F444W (visites "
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
     "pour lisser la charge annuelle.")''')

# ---- §4 checklist ----
src = src.replace(
    '"écran MAST (35 requêtes, 0 doublon, 1 champ en attente) ; dossier ETC "',
    '"écran MAST (36 requêtes PM-conscientes, 0 doublon, 3 champs en '
    'attente) ; dossier ETC "')
src = src.replace(
    '"UNWISE/NEOWISE ; écran MAST refait sur le portail (dont J065229) ; "',
    '"UNWISE/NEOWISE ; écran MAST refait sur le portail (dont J065229 et "\n'
    '    "J181011) ; "')
src = src.replace(
    '"décision DDT pour les trois premières cibles."',
    '"décision DDT pour les trois premières cibles (voie A)."')

# ---- §5 fichiers ----
src = src.replace(
    "    ['byw_mast_ecran.csv', '1107 appariements bruts de l\\u2019écran MAST (35 requêtes + validation)'],",
    "    ['byw_mast_ecran.csv', f'{len(mast)} appariements bruts de ' \n"
    "                            f'l\\u2019écran MAST v2 PM-conscient (36 requêtes, '\n"
    "                            'dont validation)'],")
src = src.replace(
    "    ['byw_y_jwst_etc_apt.csv', 'paramètres ETC et estimations des 28 cibles'],",
    "    ['byw_y_jwst_etc_apt.csv', 'paramètres ETC et estimations des 28 '\n"
    "                              'cibles, avec voie (A/B) et mouvements propres'],")

open(P, 'w', encoding='utf-8').write(src)
import ast
ast.parse(src)
print('patch phase1 OK — syntaxe OK')
