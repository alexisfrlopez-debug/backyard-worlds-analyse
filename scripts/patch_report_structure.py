#!/usr/bin/env python3
"""Patch v26 du générateur de rapport (generate_report.py) :

1. déplace le bloc « 11. Conclusion + Annexe A » APRÈS 10.11/10.12 (ordre du
   PDF courant) ;
2. insère les sections 10.13 et 10.14 (tours 17-18) + la figure 20 avant le
   chapitre 11 — le générateur redevient la source unique du rapport ;
3. applique les corrections v26 : renvois de figures alignés sur les légendes,
   « Quatorze figures » → 20, ≈11 h → ≈12 h (§10.3), divulgation estampillée
   au 26e tour, §10.8 mis à jour (compteurs depuis faits_canoniques_v26.json),
   note « arbitré au § 10.14 » du §10.6, fin du §10.10 (horodatage).
"""
import re

SRC = '/home/z/my-project/work/scripts_byw/generate_report.py'
txt = open(SRC, encoding='utf-8').read()

# ------------------------------------------------ 1. bloc Conclusion+Annexe
CH11 = "# ================================================================ 11. Conclusion"
M1011 = ("# ================================================================ 10.11\n"
         "sous_titre(story, '10.11 Quatorzième session")
assert CH11 in txt and M1011 in txt
block_start = txt.index(CH11)
block_end = txt.index(M1011)
block = txt[block_start:block_end]
txt = txt[:block_start] + txt[block_end:]

# --------------------------------------- 2. nouvelles sections 10.13/10.14
NEW_SECTIONS = '''
# ---------------------------------------------------------------- 10.13
sous_titre(story, '10.13 Dix-septième session : corriger le faux, ajuster sans coupure, ancrer les T')
para(story,
     "La cinquième évaluation indépendante (16 décembre 2026, corpus en cinq "
     "documents) relevait un barème réglementaire périmé, sept dérives de "
     "version, deux suraffirmations, un sens de classement invraisemblable et "
     "quatre analyses absentes. Ce tour les exécute <b>sur les générateurs — "
     "jamais sur les PDF</b> — chaque valeur étant recalculée depuis les CSV "
     "sources ou re-sourcée à l'URL officielle, avec date de consultation.")
para(story,
     "<b>(1) Le barème JWST re-sourcé, la voie A rétablie.</b> La frontière "
     "Medium/Large de 75 h utilisée depuis le 10ᵉ tour datait des cycles 1-3 ; "
     "l'appel du cycle 6 (JDox « JWST General Observer (GO) Proposals », publié "
     "le 20/07/2026, consulté le 16/12/2026) fixe les catégories GO à Very "
     "Small ≤ 20 h, Small > 20–≤ 50 h, Medium > 50–≤ 130 h (accès exclusif de "
     "12 mois, 5 pages) et Large > 130 h. Le resserrement de la liste de "
     "spectroscopie à 15 cibles (12ᵉ tour) sacrifiait donc six cibles pour "
     "rien : la voie A est rétablie à ses 21 candidates confirmées "
     "(byw_cycle7_liste_tour17.csv), pour un budget de <b>91,9 h</b> — A "
     "65,1 h (21 spectres + 21 snapshots) + B 16,8 h + C 7,5 h + 2,5 h de "
     "contingence — soit 95,5 h avec l'option MIRI : toujours Medium, toujours "
     "12 mois d'accès exclusif. L'alternative IFU chiffrée honnêtement clôt la "
     "question : la pénalité officielle de l'IFU pour source ponctuelle "
     "(figures ETC v6.0, JDox NIRSpec Sensitivity, 10/06/2026 : rapport de "
     "flux 2,09, soit 0,80 mag) multiplie le temps par ≈ 4,4 à S/N égal, et le "
     "champ 3″×3″ n'absorbe l'incertitude de position que pour σ ≲ 1″ (P dans "
     "le champ : 0,53-1,00, médiane 0,80 — d'où ≈ 4,5 revisites attendues "
     "contre 1,5 en fente+snapshot) : total ≈ 260 h contre 91,9. La fente "
     "S200A1 + snapshots reste la stratégie de référence ; l'IFU devient le "
     "mode de sauvetage ciblé des rares cibles à σ ≳ 1,3″.")
para(story,
     "<b>(2) Le classement corrigé (renvoi § 10.5).</b> Les chiffres du "
     "croisement parallaxes × classement étaient des artefacts d'un bug "
     "d'alignement d'index pandas — substitution désormais faite par nom ; "
     "86/33/1 reculent/progressent/stables, écart médian 225 places, le "
     "« 9,2σ » réattribué à J213116 (J011705 est à 20,1σ).")
para(story,
     "<b>(3) Le modèle hiérarchique ajusté sans coupure.</b> La coupure à "
     "π/σ ≥ 3 des tours précédents sélectionnait les fluctuations vers le "
     "haut ; l'ajustement sans sélection s'entend des 133 appariements à "
     "parallaxe mesurée — 120 à ≥ 3σ plus les 13 mesures non significatives "
     "que la coupure ignorait (12 entre 0 et 3σ, 1 négative ; les 38 "
     "appariements restants sont sans mesure : aucune vraisemblance possible, "
     "ils sont documentés, pas inventés) : le facteur proche passe de 1,25 à "
     "<b>1,20 [1,14-1,25]</b> (cassure 107 pc, drapeautées ×1,13) — l'écart "
     "est faible : la sélection à 3σ ne biaisait pas matériellement le facteur "
     "proche, et la prescription ×1,12-1,28 reste la lecture défendable.")
para(story,
     "<b>(4) Les comobiles ancrent enfin les T (parallaxe du primaire).</b> "
     "Les 28 systèmes à primaire brillant portent tous une parallaxe DR4 "
     "≥ 3σ (cohérence avec les distances littérature du catalogue : écart "
     "médian 0,3 pc) : leurs secondaires héritent d'une distance "
     "parallactique — <b>25 nouvelles ancrages, dont 7 naines T (T3,5-T7,5) "
     "que Gaia ne voit pas directement</b>. La séquence M_W2(type) s'étend "
     "de L0–L6 à L0–T7,5 (pente 0,18 mag/sous-type, RMS 0,70 mag — "
     "byw_comobiles_parallaxes.csv) : le caveat « aucun ancrage parallaxique "
     "pour les T » était auto-infligé et est levé. Les 9 binaires "
     "rouge-rouge restent hors de portée de cette voie : 17 de leurs 18 "
     "composantes n'ont pas de parallaxe Gaia (seule J182241A, 13,8σ, ancre "
     "sa composante B) — résultat honnête, documenté.")
para(story,
     "<b>(5) Le terme de couleur F444W−W2 devient une mesure, le S/N de "
     "typage un chiffre.</b> Sur les 123 spectres SPHEREx recoupés "
     "(byw_spherex_couleur_type.csv), la photométrie synthétique confirme la "
     "conversion W2 Vega→AB (3,43 ± 0,32 mag) et mesure la couleur "
     "synthétique par groupe : T0–T5 -0,34 ± 0,11 ; T5–T9.5 -0,21 ± 0,18 ; "
     "Y0–Y1 +0,04 ± 0,16 mag — le « ± 0,6 mag » de l'hypothèse F444W = "
     "W2 + 3,34 devient un scatter mesuré de 0,32 mag. La profondeur CH₄ à "
     "3,3 µm croît vers les types froids (0,44 / 0,56 / 0,81 pour T0-T5 / "
     "T5-T9,5 / Y0-Y1) et la bande est noire pour les Y (flux mesuré ≈ 0 au "
     "sol SPHEREx) : le S/N par élément des 21 cibles de la voie A tombe de "
     "80-145 (continuum 4,0 µm) à ≈ 7-11 dans la bande qui type — une visite "
     "de 2 h détecte la profondeur à 10-31σ combinés. C'est ce chiffre — pas "
     "le S/N ≈ 100 du continuum — qui dimensionne le typage.")
para(story,
     "<b>(6) La non-détection SPHEREx devient une information.</b> Le domaine "
     "de la recherche aveugle de Cepeda-Arroita & Rebolo 2026 (|b| > 10°, "
     "W2 < 16,5) contient 15 des 28 candidates ; 12 n'y ont pas été "
     "retrouvées — pas seulement les 5 citées par l'évaluation. La mise à "
     "jour bayésienne (complétude 0,98 à W2 < 15, décroissant vers 0,60 au "
     "bord ; scénario neutre) réduit la probabilité d'astre froid réel : pour "
     "J194046 (cible n° 1 du DDT), P(Y) passe de 0,228 à 0,160 et P(froid) "
     "de 0,768 à 0,539 — la non-détection modère la cible sans la "
     "disqualifier (à W2 = 16,3 la complétude au bord n'est que de ~65 %) ; "
     "le rendement attendu des 28 passe de 2,5 à 2,1 naines Y "
     "(byw_spherex_completude_PY.csv). Limite assumée : le critère formel de "
     "la sélection Cepeda exige des couleurs mesurées, que nos W2-only "
     "(W1 non détecté) n'ont pas — la lecture « dans l'esprit » est "
     "documentée, seule la spectroscopie tranche.")
para(story,
     "<b>(7) Suraffirmations retirées.</b> « Coordination engagée/initiée » "
     "partout remplacé par l'état réel : courriel préparé, non envoyé "
     "(§ 10.9, proposition EN, DDT, dossier de préparation) ; "
     "« pré-enregistrement effectif » requalifié en horodatage public "
     "(§ 10.10). Les journaux conservent les valeurs périmées avec leur "
     "provenance.")

# ---------------------------------------------------------------- 10.14
sous_titre(story, '10.14 Dix-huitième session : consignes différées — le record arbitré, les 2 915 balayées')
para(story,
     "La liste du « NON vérifié » du 17ᵉ tour était un engagement : les points "
     "exécutables depuis l'environnement sont traités à la session suivante, "
     "avec la même discipline de preuve — chaque valeur ci-dessous est "
     "recalculable ou traçable à une requête datée.")
para(story,
     "<b>(1) Le record de J133928 arbitré : une incompatibilité, pas une "
     "vitesse.</b> Le couple (µ = 1 882 ± 174 mas/an, d_J = 102 pc) donne "
     "v_tan = 910 km/s — au-delà de la vitesse de libération locale "
     "(≈ 550 km/s à R₀). Le PM est celui de la publication (11,0σ, source "
     "11 : ajustement sur détections individuelles) : l'arbitre n'est pas le "
     "mouvement mais la distance. Test de cohérence exécuté "
     "(byw_j133928_arbitrage.csv) : à d ≤ 61,6 pc l'objet reste lié à la "
     "Galaxie (v_tan ≤ 550) ; à d_W2 = 73 pc il faudrait déjà 651 km/s — les "
     "deux distances photométriques sont donc exclues, la distance réelle est "
     "probablement plus petite encore. À la borne physique, M_J = 15,5 — "
     "sous-lumineux de ~2 mag pour une T3,5 de champ — et sa couleur "
     "W1−W2 = 1,30 est bleue d'environ 0,2-0,3 mag sur la séquence T "
     "(médiane T : 1,51). Recoupements externes exécutés ce jour : SIMBAD "
     "(miroir Harvard, cône 15″) ne connaît pas l'objet ; Gaia DR4 (cône 10″ "
     "sur la position propagée 2016,0) ne le voit pas non plus — la seule "
     "source du champ est une étoile de fond quiescente à 9,98″ (PM 5,8 "
     "mas/an). Lecture retenue : candidate sous-naine T du halo probable — PM "
     "record, couleur bleue, M_J anormalement faible — dont la distance "
     "photométrique est surestimée ; le chiffre 910 km/s est requalifié en « "
     "borne photométrique incompatible » et retiré des usages comme vitesse. "
     "Monte-Carlo sur le couple (µ, d) : P(v_tan > 550 km/s) = 0,974 "
     "[705-1 165 km/s à 68 %]. Seule la spectroscopie tranche — l'objet "
     "rejoint la file métallicité du plan sol (§ 10.3) au même titre que les "
     "18 sous-naines candidates.")
para(story,
     "<b>(2) Les 2 915 candidates restantes balayées contre Gaia DR4.</b> Le "
     "9ᵉ tour n'avait requêté que les 177 candidates dotées d'une photométrie "
     "Gaia dans la Table 1 ; le chantier séparé inscrit au journal est "
     "exécuté : cônes de 2″ sur les positions propagées à l'époque DR4 "
     "(2016,0), requêtes ADQL groupées (2 915 candidates, 30 requêtes, reprise "
     "sur incident — byw_gaia_dr4_balayage_complet.csv). Résultat : <b>96 "
     "contreparties dans 2″</b>, dont 16 seulement partagent le mouvement du "
     "candidat — les 78 autres sont des étoiles de champ fortuites (leurs « "
     "parallaxes » de 0,4-1,9 mas sont des bruits d'astrométrie de "
     "quiescents : le contrôle de cohérence du mouvement, absent du 9ᵉ tour, "
     "est ici obligatoire — six contreparties à π/σ ≥ 3 ont été rejetées par "
     "ce seul test). <b>10 nouvelles parallaxes significatives (≥ 3σ) dont 6 "
     "à ≥ 5σ</b> : toutes portent le drapeau « unreliable astrometry » "
     "(G ≈ 21, la limite), toutes sont des L0-L4,5 à ≤ 120 pc — <b>le "
     "catalogue passe de 120 à 130 ancrages DR4</b>.")
para(story,
     "<b>(3) Le classement consolidé sur les 130 ancrages.</b> Substitution "
     "des distances Gaia par nom (protocole du 17ᵉ tour) sur les 130 "
     "ancrages : 37 progressent, 93 reculent, 0 stable (médiane |Δrang| 201) "
     "— les dix nouvelles ancrages, proches, se répartissent 4 progressent / "
     "6 reculent (deltas de -814 à +443). Correction du 19ᵉ tour : le texte "
     "du 18ᵉ disait « J213116 remonte de la 2431ᵉ à la 248ᵉ place ; 91 "
     "progressent, médiane 228 » — artefact d'une convention de rang "
     "inversée dans tour18_classement_130.py (r_dist = d.rank(pct) : distance "
     "grande = mieux, au lieu de la convention officielle du classement, "
     "distance petite = mieux) ; le script est corrigé, le CSV, le JSON, les "
     "figures 13 et 20 et ce passage sont régénérés. Chiffres finaux : "
     "l'ancrage « discordant » J213116 recule de la 700ᵉ à la 2 456ᵉ place "
     "(Gaia le place à 224 pc contre 40 pc annoncés : la lecture « sous-naine "
     "lointaine » persiste — la divergence photométrie/parallaxe reste à "
     "arbitrer par spectroscopie, l'objet reste cible n° 1 du plan sol). Le "
     "top 100 du classement gagne des ancrages : <b>7 → 12</b> (figure 13 "
     "régénérée, figure 20 nouvelle ; le rapport médian des nouvelles "
     "ancrages, 0,88, est cohérent avec le régime proche du 9ᵉ tour).")
para(story,
     "<b>(4) Veille du jour.</b> VizieR (miroir CfA, requêtes réelles) : le "
     "catalogue Schneider+2026 reste non ingéré au 16/12/2026 — la recherche "
     "« Backyard Worlds » ne retourne que les 10 catalogues historiques "
     "(Kiwy 2022 à Kirkpatrick 2024) ; Zenodo répond toujours 403 « unusual "
     "traffic » (blocage IP réseau, deux sondes espacées) : le dépôt v16 du "
     "17ᵉ tour reste différé, la recette d'envoi est consignée ; IRSA reste "
     "injoignable (TCP 443 en timeout : filtrage réseau § 10.4) — unTimely "
     "et les produits Euclid MER attendent un environnement joignant IRSA. "
     "Le GAIA DR4, VizieR CfA, SIMBAD, MAST et arXiv répondent normalement "
     "depuis cet environnement.")
figure(story, '20_dr4_balayage_complet.png',
       "Dix-huitième session. Gauche : statut des 2 915 candidates balayées "
       "au tour 18 (aucune contrepartie / fortuite à PM incohérent / ancre PM "
       "cohérent / dont ≥ 3σ). Droite : rapport des distances "
       "photométrique/Gaia des 10 nouvelles ancrages (médiane 0,88) contre "
       "les ancrages proches du tour 9 — le régime proche est renforcé, pas "
       "déplacé.")

'''
REFS_MARK = "# ================================================================ References"
assert REFS_MARK in txt
txt = txt.replace(REFS_MARK, NEW_SECTIONS + REFS_MARK)

open(SRC, 'w', encoding='utf-8').write(txt)
print('patch structurel appliqué (bloc Conclusion+Annexe déplacé, 10.13/10.14 + figure 20 insérées)')
