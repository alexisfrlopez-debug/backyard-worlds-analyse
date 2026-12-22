#!/usr/bin/env python3
"""Réinsère le bloc « 11. Conclusion + Annexe A » perdu lors du
déplacement (il doit venir après 10.14, avant les Références).
Contenu restitué à l'identique du PDF courant du 25e tour."""
SRC = '/home/z/my-project/work/scripts_byw/generate_report.py'
txt = open(SRC, encoding='utf-8').read()

BLOCK = '''
# ================================================================ 11. Conclusion
chapter(story, '11. Conclusion et perspectives')
para(story,
     "Avec 3 006 candidates naines L et T à mouvement confirmé sur une seule publication, "
     "le projet Backyard Worlds : Planet 9 signe le plus grand échantillon de découvertes "
     "de naines brunes jamais rassemblé — plus que le double des 2 930 naines L, T et Y "
     "recensées jusqu'ici dans l'UltracoolSheet, si l'ensemble se confirme par spectroscopie. "
     "Le communiqué de la NASA parle d'une décennie d'efforts d'environ 200 000 volontaires, "
     "ayant pour effet de doubler la population connue de naines brunes.")
para(story,
     "Le catalogue ouvre un programme de suivi considérable — désormais hiérarchisé, "
     "planifié et éprouvé au chapitre 10 : confirmation spectroscopique "
     "des types, distances parallactiques, caractérisation des 28 compagnons comobiles et "
     "des 9 candidates binaires ultracools, suivi des outliers de couleur — jeunes, "
     "sous-naines, fusions —, et étude des membres d'amas et de groupes mobiles. Les auteurs "
     "identifient LSST (Rubin), les télescopes spatiaux Roman et Euclid, et SPHEREx comme "
     "les instruments de la décennie à même de exploiter cet héritage, chaque objet étant "
     "déjà positionné et daté pour ces relevés.")
para(story,
     "La leçon dépasse l'astronomie : des dizaines de milliers de regards humains, outillés "
     "et crédités, détectent dans des images publiques ce que les traitements automatiques "
     "manquent encore. Le projet poursuit son exploration sur backyardworlds.org, tandis "
     "que de nouvelles données WISE et NEOWISE restent à trier.")

# ================================================================ Annexe A
chapter(story, 'Annexe A — Dictionnaire des données')
para(story,
     "Le fichier principal <b>byw_candidates_LT_2026.csv</b> (3 086 lignes) contient les "
     "colonnes suivantes. Les magnitudes proviennent des catalogues indiqués au chapitre 3 ; "
     "les colonnes dérivées portent un astérisque.")
dico = [
    ['nom', '—', 'Désignation CatWISE2020 (ex. J000002.09+443725.2)'],
    ['ra_deg, dec_deg *', 'degrés', 'Coordonnées équatoriales ICRS décodées depuis la désignation'],
    ['lon_gal_deg, lat_gal_deg *', 'degrés', 'Coordonnées galactiques correspondantes'],
    ['lat_ecl_deg *', 'degrés', 'Latitude écliptique (sensibilité WISE)'],
    ['pm_ra_mas_an, e_pm_ra', 'mas/an', "Mouvement propre en ascension droite et son erreur"],
    ['pm_dec_mas_an, e_pm_dec', 'mas/an', 'Mouvement propre en déclinaison et son erreur'],
    ['pm_total_mas_an *', 'mas/an', 'Norme du mouvement propre'],
    ['pm_signif_sigma *', 'σ', "Signification quadratique du mouvement : √((µα/σα)² + (µδ/σδ)²) — formule de l'article (tour 6) ; 3 004/3 006 confirmées à ≥ 3σ (2 artefacts d'arrondi), 80/80 note 2 sous 3σ"],
    ['source_pm', 'code', 'Origine du mouvement propre (1-11 : CatWISE2020, Gaia DR3, NSC DR2, UHS, mesures des auteurs...)'],
    ['G_gaia, BP_gaia, RP_gaia (+ e_*)', 'mag', 'Photométrie Gaia DR3 (177 objets)'],
    ['g, r, i, z, y (+ e_*)', 'mag', 'Photométrie optique (Pan-STARRS, DES, NSC DR2)'],
    ['Y_nir, J, H, K (+ e_*)', 'mag', 'Photométrie proche infrarouge (UKIDSS/UHS, 2MASS, VHS, VIKING, VVV...)'],
    ['source_opt / source_ir', 'code', 'Origine des photométries optique / proche infrarouge'],
    ['W1, W2 (+ e_*)', 'mag', 'Photométrie CatWISE2020 (3,4 et 4,6 µm), W2 pour 100 % des objets'],
    ['couleur_W1_W2, couleur_J_W2, couleur_J_K, couleur_z_J *', 'mag', 'Couleurs dérivées'],
    ['type_spectral', '—', 'Type spectral photométrique estimé (L0 à T9,5)'],
    ['spt_num *', '—', 'Type spectral numérique (L0 = 10, T0 = 20, demi-sous-types en 0,5)'],
    ['dist_J_pc, dist_W2_pc', 'pc', 'Distances photométriques estimées (relations Kirkpatrick et al. 2021)'],
    ['dist_est_pc *', 'pc', "Meilleure estimation disponible (J, sinon W2)"],
    ['v_tan_km_s *', 'km/s', 'Vitesse tangentielle estimée v = 4,74 × µ × d'],
    ['decouvreurs / decouvreurs_noms', 'codes', 'Codes des bénévoles découvreurs et leurs noms'],
    ['n_decouvreurs *', '—', "Nombre de bénévoles crédités (0 à 9)"],
    ['mouvement_confirme *', 'booléen', "Vrai si note ≠ 2 — mouvement ≥ 3σ selon la classification de l'article (3 006 objets ; les 28 W2-only y figurent : 21 confirmées, 7 de faible significativité)"],
    ['note', '—', "Note de qualité : 1 = source du catalogue de rejets CatWISE2020 ; 2 = mouvement propre < 3σ"],
]
data_table(story, ['Colonne', 'Unité', 'Description'], dico,
           [0.30, 0.10, 0.60],
           caption="Dictionnaire des colonnes du fichier byw_candidates_LT_2026.csv "
                   "(colonnes dérivées marquées *).",
           aligns=['l', 'c', 'l'])
para(story,
     "Le fichier <b>byw_w2_only_candidates_Y_2026.csv</b> documente les 28 sources détectées "
     "seulement en W2 : limites W1, magnitudes W2 et erreurs, limites de couleur W1−W2, et "
     "indicateur de faible mouvement (les 7 sources à PM < 3σ — note 2 de la Table 1 ; "
     "les 21 autres ont un mouvement confirmé, cf. § 10.3).")
para(story,
     "Le fichier <b>byw_parallaxes_classement_spt.csv</b> (120 lignes) documente le "
     "croisement des parallaxes Gaia avec le classement spectroscopique : rang et score "
     "avant/après substitution de la distance, magnitude absolue G et son erreur, M_W2, "
     "vitesse tangentielle astrométrique, RUWE, et drapeaux « cinématique rapide » "
     "(v_tan > 100 km/s) et « discordante » (rapport de distances < 0,4 ou > 2,5). Le "
     "fichier <b>byw_y_jwst_cycle7_plan.csv</b> détaille, pour les 28 candidates Y, les "
     "fenêtres d'observabilité du temps discrétionnaire 2027 et de la période GO du "
     "cycle 7, les mouvements propres et significativités de la Table 1, la voie et le "
     "rang dans chaque voie (A : 21 confirmées, B : 7 faibles) — score corrigé défini "
     "séparément : voie A = 0,45 × couleur + 0,30 × brillance W2 + 0,25 × significativité "
     "PM ; voie B = 0,40 × couleur + 0,30 × brillance + 0,30 × amplitude PM (plus aucun "
     "crédit pour « mouvement non mesuré », tour 6) — et la stratégie recommandée par "
     "cible ; l'ébauche de proposition "
     "<b>proposition_jwst_cycle7_brouillon.pdf</b> la met en forme pour le dépôt.")
para(story,
     "Trois fichiers accompagnent la préparation JWST : <b>byw_y_jwst_etc_apt.csv</b> "
     "(estimations photoniques pré-ETC par cible, avec voie et mouvement propre), "
     "<b>cibles_apt_import.csv</b> (28 cibles au format d'import APT, mouvements propres "
     "renseignés à l'époque CatWISE2020 MJD 57170 = 2015,40) et "
     "<b>byw_metallicite_7_apt.csv</b> (file « métallicité » au sol, positions Gaia "
     "propagées). Enfin, <b>byw_vtan_montecarlo.csv</b> livre, pour les 3 006 candidates "
     "confirmées, la vitesse tangentielle nominale et ses percentiles p16/p50/p84 et la "
     "probabilité de dépasser 200 km/s issus de 10 000 tirages Monte-Carlo (§ 10.6), "
     "<b>byw_mast_ecran.csv</b> conserve la trace des 36 requêtes cône de l'écran de "
     "duplication (rayons élargis selon les mouvements propres), et "
     "<b>byw_y_rendement_modele.csv</b> (7ᵉ tour) chiffre par candidate la "
     "probabilité estimée d'être une naine Y au modèle du tour 9 — le rendement "
     "« 18 [12-23] » correspondant est retiré au 11ᵉ tour (miscalibration du "
     "sigmoïde ; recalibré : 2 [0-6] à la limite, 4-12 en censure réaliste, "
     "§ 10.3 et figure 15) ; le scénario de "
     "biais systématique des distances est conservé dans <b>mc_biais_2026.json</b> "
     "(§ 10.6). Deux livrables nouveaux du 11ᵉ tour : "
     "<b>byw_honaker_2026b_recoupement.csv</b> (recoupement positionnel des 200 "
     "spectroscopés de Honaker et al. 2026b contre le catalogue, le top 50, les 28 "
     "Y, le top 3 DDT et les 15 chaudes) et <b>byw_etc_jdox_saisie.csv</b> (feuille "
     "de saisie ETC officiel : 42 lignes, une par calcul JDox, S/N explicitement "
     "planchers).")

'''
REFS_MARK = "# ================================================================ References"
assert REFS_MARK in txt
assert '11. Conclusion et perspectives' not in txt, 'bloc déjà présent'
txt = txt.replace(REFS_MARK, BLOCK + REFS_MARK, 1)
open(SRC, 'w', encoding='utf-8').write(txt)
print('bloc Conclusion + Annexe A réinséré avant Références')
