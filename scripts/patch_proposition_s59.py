#!/usr/bin/env python3
"""Patch §5-§9 de generate_proposition.py : budget deux voies, garde-fous,
calendrier, risques, note IA, prochaines étapes."""

P = '/home/z/my-project/scripts/generate_proposition.py'
src = open(P, encoding='utf-8').read()

# ============================== §5 ==============================
new_s5 = '''# ---------------------------------------------------------------- 5
chapter(story, '5. Plan d\\u2019observation et budget de temps')
para(story,
     "Le programme suit deux voies parallèles, ordonnées par la significativité des "
     "mouvements propres déjà mesurés. <b>Voie A — spectroscopie directe</b> : les 21 "
     "candidates à mouvement confirmé (≥ 3σ, 224 à 1 202 mas/an) reçoivent chacune "
     "un spectre NIRSpec G395H/F290LP en fente fixe S1600A1, le réglage éprouvé sur "
     "les naines Y les plus froides ; deux heures sur source (visite de ≈ 2,5 h avec "
     "acquisitions) délivrent un rapport signal-bruit d'environ 100 par élément de "
     "résolution d'après le modèle photonique calibré du dossier de préparation. "
     "<b>Voie B — astrométrie d'abord</b> : les 7 candidates à mouvement faible "
     "(< 3σ, 150 à 382 mas/an) reçoivent deux époques NIRCam en bande F444W, "
     "espacées d'au moins 90 jours — idéalement 6 à 12 mois — de sorte que mouvement "
     "propre et parallaxe se séparent proprement le long de l'écliptique ; la pose "
     "est courte (les sources à W2 ≈ 16–17 donnent un S/N très élevé en quelques "
     "minutes à 4,4 µm), l'essentiel du coût d'une visite étant l'acquisition de "
     "guide et le pointage. <b>Voie C — suivi</b> : les candidates de la voie B que "
     "l'imagerie confirme rejoignent la file NIRSpec. Tous les chiffrages sont des "
     "estimations de travail, à consolider avec l'Exposure Time Calculator et l'APT "
     "lors de la préparation.")
data_table(story,
           ['Composante', 'Configuration', 'Cibles', 'Temps unitaire', 'Total'],
           [
               ['A — Spectroscopie directe',
                'NIRSpec G395H/F290LP, fente S1600A1', '21 (PM ≥ 3σ)',
                '≈ 2,5 h (2 h sur source)', '≈ 52,5 h'],
               ['B — Imagerie astrométrique',
                'NIRCam F444W, 2 époques espacées ≥ 90 j', '7 (PM < 3σ)',
                '≈ 0,6 h par époque', '≈ 8,4 h'],
               ['C — Suivi spectroscopique',
                'NIRSpec G395H/F290LP des cibles B confirmées', '≤ 4 (hypothèse)',
                '≈ 2,5 h', '≈ 10 h'],
               ['D — Option MIRI (les plus rouges)',
                'MIRI F770W, W1−W2 > 3,5', '3 (option)',
                '≈ 1,2 h', '≈ 3,6 h'],
               ['<b>Total A+B+C</b>', '—', '28 + confirmées', '—', '<b>≈ 71 h</b>'],
           ],
           [0.20, 0.30, 0.13, 0.20, 0.17],
           caption="Budget de temps indicatif (pré-ETC), deux voies. L'hypothèse de "
                   "travail du suivi C — quatre confirmations sur sept — sera "
                   "ajustée après la composante B ; le temps non consommé est rendu "
                   "à l'observatoire, et l'option MIRI (D) ne sera exécutée que si le "
                   "budget global le permet (total ≤ 75 h).",
           aligns=['l', 'l', 'c', 'c', 'c'])
para(story,
     "Trois garde-fous structurants. D'abord, la séparation des voies protège le "
     "temps télescope : les 21 candidates à mouvement confirmé ne risquent pas "
     "l'échec astrométrique — leur mouvement est déjà mesuré — et aucune heure de "
     "NIRSpec n'est engagée sur la voie B avant que l'imagerie n'ait écarté les "
     "contaminants ; l'échec d'une cible de la voie B ne coûte que deux visites "
     "d'imagerie (≈ 1,2 h). Ensuite, les composantes sont échelonnables : les "
     "fenêtres de visibilité s'étalent sur toute l'année GO, ce qui lisse la charge "
     "et laisse une marge de replanification si une époque est manquée. Enfin, pour "
     "les trois premières candidates du classement — toutes à mouvement confirmé, "
     "dont la deuxième source la plus rapide du catalogue — une demande de temps "
     "discrétionnaire du directeur (DDT, une quinzaine d'heures au plus) sur les "
     "fenêtres 2027 pourrait devancer le cycle 7 ; le plan correspondant figure "
     "dans la même feuille de calcul.")

'''
start = src.index('# ---------------------------------------------------------------- 5')
end = src.index('# ---------------------------------------------------------------- 6')
src = src[:start] + new_s5 + src[end:]

# ============================== §6 : ligne DDT ==============================
old_ddt = "'DDT 2027 (≤ ~15 h, à tout moment) pour les 3 premières cibles'"
if old_ddt in src:
    src = src.replace(
        old_ddt,
        "'DDT 2027 (≤ ~15 h, à tout moment) pour les 3 premières cibles (voie A)'")
    print('OK : ligne DDT §6')

# ============================== §7 : risques ==============================
new_s7 = '''# ---------------------------------------------------------------- 7
chapter(story, '7. Risques, duplication et exigences')
bullets(story, [
    "<b>Contamination (voie B seulement).</b> 7 candidates sur 28 ont un mouvement "
    "propre de faible significativité (< 3σ) : des quasars ou des galaxies rouges "
    "peuvent encore imiter une source W2-only. Atténuation : l'imagerie à deux "
    "époques précède toute spectroscopie pour elles ; une candidate non confirmée "
    "n'aura consommé que ≈ 1,2 h. Les 21 candidates à mouvement confirmé (≥ 3σ) "
    "sont, elles, affranchies de ce risque — une source extragalactique est "
    "immobile.",
    "<b>Duplication.</b> Les 28 candidates sont inédites (0/28 dans l'UltraCoolSheet ; "
    "0/48 dans les cônes SIMBAD) et les programmes GO-2124 et 2302 ciblaient d'autres "
    "objets. L'écran de duplication MAST a été repassé en décembre 2026 en tenant "
    "compte des mouvements propres réels — cônes élargis de 20 à 35 secondes d'arc "
    "pour couvrir la trace 2015-2029 des cibles — sans observation JWST ni HST "
    "pointée ; les programmes retenus du cycle 6 (annoncés fin mars 2027) seront "
    "passés en revue avant dépôt.",
    "<b>Astrométrie et éphémérides.</b> Les positions CatWISE2020 datent de l'époque "
    "MJD 57170 (mai 2015) ; les mouvements propres de 150 à 1 202 mas/an déplacent "
    "les cibles de 2 à 17 secondes d'arc d'ici 2029 — un enjeu pour une fente de "
    "0,2\". Les fichiers d'import APT du dossier de préparation portent les "
    "mouvements propres à l'époque du catalogue, et APT propagera les positions ; "
    "les centroïdes F444W (résolution ≈ 0,14\") des visées NIRCam serviront de "
    "référence absolue pour la voie B.",
    "<b>Planification.</b> La voie B exige deux époques par cible dans des fenêtres "
    "(ou fenêtres longues) compatibles ; toutes les configurations ouvertes de "
    "l'année GO le permettent. Une époque manquée bascule sur la fenêtre suivante "
    "sans perte scientifique majeure.",
])

'''
start = src.index('# ---------------------------------------------------------------- 7')
end = src.index('# ---------------------------------------------------------------- 8')
src = src[:start] + new_s7 + src[end:]

# ============================== §8 : note IA ==============================
anchor = 'en fait un exemple direct de la valeur scientifique des relevés participatifs.")'
assert anchor in src
src = src.replace(
    anchor,
    anchor + '''
para(story,
     "<i>Note de transparence.</i> Ce brouillon a été préparé avec l'assistance "
     "d'outils d'intelligence artificielle (rédaction assistée ; calculs "
     "reproductibles par les scripts fournis avec le rapport d'analyse source). Le "
     "contenu scientifique, les choix d'observation et la stratégie relèvent de "
     "l'équipe soumissionnaire, qui en assume la responsabilité ; la note est "
     "formulée de manière compatible avec le double anonymat de l'appel.")''')
print('OK : note IA §8')

# ============================== §9 : prochaines étapes ==============================
new_s9 = '''# ---------------------------------------------------------------- 9
chapter(story, '9. Prochaines étapes')
bullets(story, [
    "Exécuter l'Exposure Time Calculator pour chaque cible : rapport signal-bruit "
    "astrométrique F444W (voie B) et spectres G395H par élément de résolution "
    "(voies A et C), afin de consolider les ≈ 71 h demandées (75 h avec l'option "
    "MIRI).",
    "Construire le squelette APT : liste de cibles (mouvements propres et époque "
    "renseignés dans les fichiers d'import livrés), modes, motifs de dither, "
    "contraintes à deux époques pour la voie B et groupes de visites alignés sur "
    "les fenêtres calculées.",
    "Passer en revue les programmes du cycle 6 retenus (annoncés fin mars 2027) et "
    "refaire l'écran MAST officiel juste avant le dépôt.",
    "Suivre la publication de l'appel Cycle 7 (attendu vers juillet 2027) et "
    "traduire ce brouillon dans le gabarit officiel ; la version anglaise est déjà "
    "prête.",
    "Consolider d'ici 2027 les mouvements propres au sol à partir des empilements "
    "multi-époques UNWISE/NEOWISE, pour renforcer la voie B avant le dépôt.",
    "Décider, pour les trois premières cibles (voie A), d'une éventuelle demande "
    "DDT 2027 — fenêtres 2027 déjà calculées dans la feuille du plan.",
])

'''
start = src.index('# ---------------------------------------------------------------- 9')
end = src.index('# ---------------------------------------------------------------- Références')
src = src[:start] + new_s9 + src[end:]

open(P, 'w', encoding='utf-8').write(src)
print('OK : §5, §6, §7, §8, §9 remplacés')
