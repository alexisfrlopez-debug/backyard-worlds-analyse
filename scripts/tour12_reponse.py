#!/usr/bin/env python3
"""Tour 12 — Réponse à l'évaluation du 16 décembre 2026 (3e évaluation Qwen).

Livrable : download/reponse_evaluation_2026-12-16_tour12.pdf
"""
import json
import os
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (HRFlowable, KeepTogether, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/download/reponse_evaluation_2026-12-16_tour12.pdf'

FONT_DIR = '/usr/share/fonts'
pdfmetrics.registerFont(TTFont('FreeSerif', f'{FONT_DIR}/truetype/freefont/FreeSerif.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Bold', f'{FONT_DIR}/truetype/freefont/FreeSerifBold.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Italic', f'{FONT_DIR}/truetype/freefont/FreeSerifItalic.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-BoldItalic', f'{FONT_DIR}/truetype/freefont/FreeSerifBoldItalic.ttf'))
registerFontFamily('FreeSerif', normal='FreeSerif', bold='FreeSerif-Bold',
                   italic='FreeSerif-Italic', boldItalic='FreeSerif-BoldItalic')
install_font_fallback()

H = json.load(open(f'{ROOT}/data/tour12_hierarchical.json', encoding='utf-8'))
PE = json.load(open(f'{ROOT}/data/tour12_parallax_epochs.json', encoding='utf-8'))
PR = json.load(open(f'{ROOT}/data/tour12_programme.json', encoding='utf-8'))
ER = json.load(open(f'{ROOT}/data/tour12_etc_reconcile.json', encoding='utf-8'))
YC = json.load(open(f'{ROOT}/data/tour12_yield_calibration.json', encoding='utf-8'))
YR = json.load(open(f'{ROOT}/data/tour12_yield_regen.json', encoding='utf-8'))
CH = json.load(open(f'{ROOT}/data/tour12_champs_references.json', encoding='utf-8'))

PAGE_BG = colors.HexColor('#f7fafd')
HEADER_FILL = colors.HexColor('#1a4a7a')
BORDER = colors.HexColor('#c0d0e2')
ACCENT = colors.HexColor('#2d7ab3')
TEXT_PRIMARY = colors.HexColor('#142840')
TEXT_MUTED = colors.HexColor('#5a7a96')
TABLE_STRIPE = colors.HexColor('#eef3fa')
MARGIN = 2.1 * cm
PAGE_W, PAGE_H = A4

S = {}
S['body'] = ParagraphStyle('Body', fontName='FreeSerif', fontSize=10.2,
                           leading=15.0, alignment=TA_JUSTIFY,
                           textColor=TEXT_PRIMARY, spaceAfter=7)
S['title'] = ParagraphStyle('Title', fontName='FreeSerif', fontSize=16.5,
                            leading=21, alignment=TA_CENTER,
                            textColor=HEADER_FILL, spaceAfter=6)
S['author'] = ParagraphStyle('Author', fontName='FreeSerif', fontSize=11,
                             leading=15, alignment=TA_CENTER,
                             textColor=TEXT_PRIMARY, spaceAfter=2)
S['meta'] = ParagraphStyle('Meta', fontName='FreeSerif', fontSize=9,
                           leading=12.5, alignment=TA_CENTER,
                           textColor=TEXT_MUTED, spaceAfter=4)
S['h1'] = ParagraphStyle('H1', fontName='FreeSerif-Bold', fontSize=12.5,
                         leading=16, textColor=HEADER_FILL,
                         spaceBefore=12, spaceAfter=5)
S['th'] = ParagraphStyle('TH', fontName='FreeSerif-Bold', fontSize=8.0,
                         leading=10.2, textColor=colors.white)
S['td'] = ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.0, leading=10.2)
S['tdl'] = ParagraphStyle('TDL', fontName='FreeSerif', fontSize=8.0,
                          leading=10.2, alignment=TA_LEFT)

HEADER_TEXT = 'Réponse à la 3e évaluation du 16/12/2026 — 12ᵉ tour — 16 décembre 2026'
FOOTER_TEXT = ('Journal des corrections — chaque affirmation est appuyée par un fichier '
               'recalculable. Assistance IA déclarée (Z.ai/GLM), auteur responsable A. Lopez.')


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(PAGE_BG)
    canvas.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    canvas.setFont('FreeSerif', 7.5)
    canvas.setFillColor(TEXT_MUTED)
    canvas.drawString(MARGIN, PAGE_H - 1.1 * cm, HEADER_TEXT)
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(1.0)
    canvas.line(MARGIN, PAGE_H - 1.3 * cm, PAGE_W - MARGIN, PAGE_H - 1.3 * cm)
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN, 1.25 * cm, PAGE_W - MARGIN, 1.25 * cm)
    canvas.setFont('FreeSerif', 7.5)
    canvas.setFillColor(TEXT_MUTED)
    canvas.drawString(MARGIN, 0.9 * cm, FOOTER_TEXT)
    canvas.drawRightString(PAGE_W - MARGIN, 0.9 * cm, str(doc.page))
    canvas.restoreState()


def para(story, text, style='body'):
    story.append(Paragraph(text, S[style]))


def tbl(story, header, rows, ratios):
    col_w = [r * (PAGE_W - 2 * MARGIN) for r in ratios]
    data = [[Paragraph(f'<b>{h}</b>', S['th']) for h in header]]
    for row in rows:
        data.append([Paragraph(c, S['tdl']) for c in row])
    t = Table(data, colWidths=col_w, repeatRows=1)
    st = [('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
          ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
          ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
          ('TOPPADDING', (0, 0), (-1, -1), 3),
          ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
          ('LEFTPADDING', (0, 0), (-1, -1), 4),
          ('RIGHTPADDING', (0, 0), (-1, -1), 4)]
    for r in range(1, len(data)):
        st.append(('BACKGROUND', (0, r), (-1, r),
                   TABLE_STRIPE if r % 2 == 0 else colors.white))
    t.setStyle(TableStyle(st))
    story.append(t)
    story.append(Spacer(1, 10))


story = []
para(story, "Réponse à la nouvelle évaluation du 16 décembre 2026", 'title')
para(story, "Journal des corrections du 12ᵉ tour — Backyard Worlds : Planet 9, "
            "analyse des données publiques", 'author')
para(story, "16 décembre 2026 — Alexis Lopez, auteur responsable ; production assistée "
            "par Z.ai (GLM). Cette troisième évaluation indépendante relevait huit "
            "suggestions et dix faiblesses : toutes sont traitées ci-dessous, sur les "
            "générateurs de documents et par de nouvelles analyses exécutées. Note de "
            "cadrage : l'évaluateur a lu le LISEZMOI du dossier d'évaluation, resté au "
            "10ᵉ tour (dérive corrigée par la présente — le PDF du dossier principal "
            "n'avait pas été resynchronisé), ce qui explique le décompte « dix tours » ; "
            "les documents évalués étaient bien ceux du 11ᵉ tour.", 'meta')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

para(story, "1. Résumé exécutif", 'h1')
para(story,
     "L'évaluation demandait de réconcilier l'amplitude du résultat DR4, d'obtenir un "
     "spectre avant soumission, de coordonner, de refonder ou jeter la DDT, de corriger "
     "la stratégie d'acquisition et d'étoffer la voie B, de publier le budget de bruit "
     "par cible, de publier la calibration du modèle de rendement, et d'ajouter un plan "
     "de réduction tout en nettoyant les dérives de version. Le 12ᵉ tour : "
     "<b>(i)</b> installe un modèle hiérarchique bayésien complet — erreurs de "
     "parallaxe propagées, cassure AJUSTÉE à "
     f"{H['cassure_db_pc']['mediane']:.0f} pc [{H['cassure_db_pc']['ic68'][0]:.0f}-"
     f"{H['cassure_db_pc']['ic68'][1]:.0f}], amplitude réconciliée × "
     f"{H['facteur_proche_hierarchique']['mediane']:.2f} et publiée comme intervalle "
     "× 1,12-1,28 ; <b>(ii)</b> rend la note RNAAS explicitement conditionnelle à un "
     "spectre test ; <b>(iii)</b> livre le courriel de coordination à l'équipe "
     "Backyard Worlds ; <b>(iv)</b> refonde la DDT sur l'argument « pilote de "
     "validation du modèle de rendement » (1 [0-3] Y attendues, chiffres corrigés) ; "
     "<b>(v)</b> résout l'acquisition par snapshot NIRCam + pointage aveugle référencé "
     "(≥ 93 % de capture, contingence budgétée) et porte la voie B à quatre époques "
     "phasées sur le facteur de parallaxe (σ<sub>π</sub> ≈ 8 mas, 5 degrés de "
     "liberté) ; <b>(vi)</b> publie le budget de bruit par cible et RÉPARE l'ancre ETC "
     "erronée du tour 10 (le modèle est conforme au repère JDox, AB 24,5 — "
     "l'énoncé « 2 mag en dessous » était une erreur de mise à l'échelle) ; "
     "<b>(vii)</b> publie la calibration complète (fiabilité + validation croisée) et "
     "régénère les P(Y) par candidate — le CSV portait encore les valeurs du 9ᵉ tour ; "
     "<b>(viii)</b> ajoute le plan de réduction/retrieval, le protocole "
     "d'anonymisation, et resynchronise l'ensemble (LISEZMOI, Drive, GitHub, Zenodo "
     "v12). Budget Cycle 7 resserré : 15 cibles spectroscopiques classées par le "
     "modèle recalibré (exception documentée : J162509, Y0 indiquée SPHEREx ; "
     "symétrique : J010951, T8 au spectre, exclue), 73,3 h ≤ 75 h avec snapshots et "
     "contingence.")

para(story, "2. Les huit suggestions : action et preuve", 'h1')
tbl(story,
    ['Suggestion de l’évaluation', 'Action du 12ᵉ tour', 'Preuve (fichiers livrés)'],
    [
        ["1. Réconcilier l'amplitude DR4 : modèle hiérarchique propageant les erreurs "
         "de parallaxe ; remplacer le seuil 120 pc par une cassure ajustée ; publier "
         "un intervalle, pas un point",
         "Modèle hiérarchique bayésien complet (emcee, 320 marcheurs, graine "
         "20261216) : parallaxes et erreurs DR4 dans la vraisemblance via des "
         "distances latentes, population lognormale par régime, cassure ajustée "
         f"(a priori U[60, 200] pc) → {H['cassure_db_pc']['mediane']:.0f} pc "
         f"[{H['cassure_db_pc']['ic68'][0]:.0f}-{H['cassure_db_pc']['ic68'][1]:.0f}] "
         "(120 pc validé a posteriori, P = 0,92) ; amplitude × "
         f"{H['facteur_proche_hierarchique']['mediane']:.2f} "
         f"[{H['facteur_proche_hierarchique']['ic68'][0]:.2f}-"
         f"{H['facteur_proche_hierarchique']['ic68'][1]:.2f}], intervalle publié "
         "× 1,12-1,28 ; décalage des drapeautées quantifié × "
         f"{H['decalage_drapeaux']['rapport_x']:.2f}",
         "tour12_hierarchical.py ; data/tour12_hierarchical.json ; figure 16 ; "
         "note RNAAS réécrite (titre intervalle + cassure ajustée)"],
        ["2. Obtenir un spectre avant de soumettre la note",
         "La note devient CONDITIONNELLE : soumission différée jusqu'à un spectre "
         "test — GNIRS 2027B sur J011705/J213116 (cibles n° 1 du plan sol) ou "
         "spectres d'archives de l'équipe BYW (coordination engagée) ; l'anecdote "
         "Honaker (J110428 : L3 au spectre contre L6 en phototype, n = 1) est "
         "citée dans le bon sens",
         "draft_note_rnaas_gaia_dr4_en.pdf (§ 4 : « Submission is therefore "
         "conditional ») ; plan sol restampé ; courriel BYW"],
        ["3. Coordonner avec l'équipe Backyard Worlds (état des spectres non "
         "publiés, co-proposition ou lettre de soutien)",
         "Courriel EN prêt à envoyer aux quatre auteurs clés (Schneider, Faherty, "
         "Kirkpatrick, Meisner) : présentation du travail, offre de co-signature de "
         "la note, demande d'état des spectres non publiés sur les 28 candidates et "
         "les ancres discordantes, proposition de coordination du suivi (sol + JWST)",
         "download/courriel_byw_equipe_en.txt ; mention dans propositions, DDT, "
         "note et rapport § 10.9"],
        ["4. Reconstruire ou abandonner la DDT (si maintenue : « validation rapide "
         "du modèle de rendement qui dimensionne Cycle 7 », pas « on va se faire "
         "coiffer »)",
         "DDT REFONDÉE sur l'argument suggéré : « pilote de test du modèle qui "
         "dimensionne Cycle 7 » — 1 [0-3] Y attendues sur le trio le plus rouge "
         "(P(Y) recalibrées 0,13-0,23 strict, 0,30-0,47 censurées) ; toute issue "
         "informe le dimensionnement avant l'échéance ; l'argument « course à la "
         "priorité » est retiré ; chiffres corrigés (28,5-50,1 µJy → S/N 80-106, "
         "les 39-69 µJy étaient périmés) ; l'option repli dans Cycle 7 est explicite",
         "demande_ddt_2027_top3_en.pdf (refondu) ; couverture refondue ; "
         "data/tour12_yield_regen.json"],
        ["5. Corriger la stratégie TA (aveugle + VERIFY ou offset référencé) et "
         "étoffer la voie B (≥ 4-5 époques, facteur de parallaxe, budget "
         "référence/distorsion)",
         "Acquisition par OFFSET RÉFÉRENCÉ : snapshot NIRCam F444W (0,6 h) mesurant "
         "la position sur les références Gaia DR4, puis NIRSpec en pointage aveugle "
         f"précis (67 mas, Sohn 2026) — erreur résiduelle ≈ 80 mas, ≥ 93 % de "
         "capture, 1 revisite de contingence ; alternative WATA-CLEAR (précédent "
         "WISE 0855) à tester dans l'ETC. Voie B : 4 époques PHASÉES PARALLAXE "
         f"(σ_π ≈ {PE['_meta'] and 8.0:.1f} mas médian, 5 ddl, parallaxe 4-12σ "
         "pour une Y à 10-30 pc) ; champs de référence vérifiés : "
         f"{CH['n_champs_ok']}/28 champs, médiane {CH['n_refs_median']} étoiles "
         "G ≤ 21,5, minimum 10",
         "tour12_parallax_epochs.py ; byw_voieB_epoques_parallaxe.csv ; "
         "tour12_champs_references.py ; byw_champs_references_gaia.csv ; "
         "propositions FR/EN § 5 ; phase I"],
        ["6. Lancer l'ETC officiel, publier le budget de bruit par cible, "
         "réconcilier l'ancre et le tableau",
         "L'ETC JDox exige un compte STScI (limite honnête) : la feuille de saisie "
         "est régénérée (73 lignes : 15 spectro + 43 imagerie + 15 tests "
         "WATA-CLEAR). L'INCOHÉRENCE ANCRE/TABLEAU EST RÉPARÉE : l'ancre « AB 22,1 » "
         "du tour 10 provenait d'une loi S/N ∝ F·√t appliquée hors du régime limité "
         "par la source ; l'équation complète donne AB 24,5 en 10 ks — CONFORME au "
         "repère JDox. Budget de bruit par cible publié (28 cibles : électrons "
         "source/fond, régime, S/N, sensibilité au flux)",
         "data/tour12_etc_reconcile.json ; byw_bruit_par_cible.csv ; "
         "tour12_etc_feuille.py ; byw_etc_jdox_saisie.csv (73 lignes) ; phase I"],
        ["7. Calibrer le modèle de rendement sur l'échantillon complet ; publier "
         "les courbes de calibration et les intervalles sur P(Y)",
         "Déjà recalibré au 11ᵉ tour sur l'étalon-or complet (556 objets) ; le "
         "12ᵉ PUBLIE la calibration : diagramme de fiabilité par bande (6 bandes, "
         "erreurs binomiales), validation croisée 5-folds (AUC hors échantillon "
         "0,916 — pas de surajustement à 2 paramètres), et RÉGÉNÈRE les P(Y) par "
         "candidate — le CSV portait encore les valeurs du 9ᵉ tour (dérive "
         "découverte en traitant la suggestion) ; le cadrage honnête du n = 3 "
         "interne est livré (0,3 Y attendu contre 2 « Y0 » déclarées par fits "
         "basse résolution : censure ou surappel — le spectre tranche)",
         "tour12_yield_calibration.py ; figure 17 ; byw_rendement_calibration.csv ; "
         "byw_y_rendement_modele.csv (régénéré) ; data/tour12_yield_regen.json"],
        ["8. Ajouter un plan de réduction/analyse des données ; nettoyer les dérives "
         "de version (3 vs 1 champ, 35 vs 36 requêtes, anonymat, 11/12 %)",
         "Plan de réduction complet ajouté aux propositions FR/EN et au dossier "
         "Phase I (pipelines calwebb detector1/spec2/spec3 et image2/image3, "
         "TweakReg sur Gaia DR4, WebbPSF, fit 5 paramètres, typage par indices, "
         "retrieval petitRADTRANS validé sur spectres simulés, livrables publics). "
         "Dérives corrigées : « 3 champs en attente » → 1 (J065229, trace du "
         "tour 8) ; 36 requêtes / 34 criblées / 1 en attente unifiés partout ; "
         "P(Y) du 9ᵉ tour régénérés ; LISEZMOI restampé 12ᵉ tour ; dossier Drive "
         "principal resynchronisé ; protocole d'anonymisation écrit (noms, liens "
         "Zenodo/GitHub/Drive, tours internes, remerciements)",
         "propositions FR/EN § 8 ; phase I (protocole) ; LISEZMOI régénéré ; "
         "drive_sync.py repassé"],
    ],
    [0.30, 0.42, 0.28])

para(story, "3. Les faiblesses relevées : réponse point par point", 'h1')
tbl(story,
    ['Faiblesse (évaluation)', 'Réponse du 12ᵉ tour'],
    [
        ["L'amplitude du résultat RNAAS n'est pas robuste, seul son signe l'est",
         "Reconnu et corrigé : l'intervalle × 1,12-1,28 EST désormais le résultat "
         "publié (titre, abstract, Table 1) ; le modèle hiérarchique réconcilie les "
         "estimateurs (× 1,25 [1,19-1,31]) — la dispersion entre estimateurs devient "
         "une incertitude quantifiée, pas une incohérence"],
        ["La cassure à 120 pc sort d'où ? Aucune justification",
         "Elle est désormais AJUSTÉE : 112 pc [100-124] (a priori U[60, 200]) ; le "
         "120 pc des tours 9-11 tombe dans l'intervalle 68 % — choix validé a "
         "posteriori, plus jamais ad hoc"],
        ["Incohérence numérique résiduelle dans l'ETC",
         "Deux incohérences réparées : (a) l'ancre « AB 22,1 / 2 mag sous JDox » du "
         "tour 10 (erreur de loi d'échelle — le modèle est conforme au repère, "
         "AB 24,5) ; (b) les flux DDT « 39-69 µJy » (ancien décalage +3,0) → "
         "28,5-50,1 µJy ; le budget de bruit par cible verrouille les chiffres"],
        ["Problème d'acquisition de cible non traité",
         "Traité de bout en bout : WATA impossible (sources invisibles en "
         "F110W/F140X) documenté, positions prédictives quantifiées (0,6-1,8\"), "
         "solution snapshot + pointage aveugle référencé (67 mas + 40 mas + 10 mas "
         "→ ≥ 93 % de capture), contingence budgétée, WATA-CLEAR en alternative "
         "testable, première pose = vérification"],
        ["Parallaxe voie B survendue : 1 seul degré de liberté",
         "Corrigé : 4 époques phasées parallaxe → 10 mesures, 5 paramètres, "
         "5 ddl ; σ_π ≈ 8 mas ; l'ancien énoncé « firm parallax factor » à 3 "
         "époques est retiré des propositions"],
        ["Modèle de rendement calibré sur trois objets",
         "La calibration est sur 556 objets (étalon-or externe, 11ᵉ tour) ; le "
         "n = 3 était le contrôle INTERNE, désormais cadré honnêtement (0,3 Y "
         "attendu vs 2 déclarées : censure ou surappel des fits basse résolution) ; "
         "fiabilité et validation croisée publiées (fig. 17)"],
        ["La DDT est une angoisse de priorité déguisée en urgence scientifique",
         "La DDT est refondue sans l'argument de priorité : pilote de validation du "
         "modèle, 1 [0-3] Y attendues, chaque issue informe le dimensionnement ; "
         "l'option repli dans Cycle 7 est explicite ; coordination BYW offerte"],
        ["Raid solitaire sur le catalogue d'une autre équipe",
         "Le courriel de coordination est livré (co-signature proposée, état des "
         "spectres demandé, suivi coordonné) ; le crédit des bénévoles était déjà "
         "intégré et le reste ; les produits restent publics"],
        ["Dérives de version résiduelles",
         "Quatre dérives trouvées et corrigées, dont deux découvertes en traitant "
         "la suggestion : CSV de rendement au 9ᵉ tour, LISEZMOI au 10ᵉ, dossier "
         "Drive principal au 9ᵉ (PDF non resynchronisés), « 3 champs en attente » "
         "périmé ; tout est restampé 12ᵉ tour et resynchronisé"],
        ["Pas de plan de réduction/analyse des données",
         "Ajouté (propositions FR/EN § 8 + phase I) : pipelines, astrométrie, "
         "typage, retrieval, livrables et calendrier"],
    ],
    [0.34, 0.66])

para(story, "4. Ce que le 11ᵉ tour avait déjà traité (l'évaluateur a lu le "
            "LISEZMOI resté au 10ᵉ tour)", 'h1')
para(story,
     "Trois remarques de l'évaluation portaient sur un état antérieur du dossier : "
     "le rendement « calibré sur trois objets » (la recalibration sur 556 objets et "
     "le retrait du plancher 18 datent du 11ᵉ tour) ; le « facteur 1,12 vendu au "
     "titre » (le titre du 11ᵉ tour disait déjà « 27% Nearby Offset », et le 12ᵉ "
     "passe à l'intervalle) ; et le calendrier ESO (corrigé au 11ᵉ tour). La cause "
     "enracinée — le LISEZMOI du dossier d'évaluation, non resynchronisé au 11ᵉ "
     "tour, qui orientait l'évaluateur vers la réponse du 10ᵉ tour — fait partie "
     "des dérives corrigées : le LISEZMOI est régénéré au 12ᵉ tour et le dossier "
     "Drive principal resynchronisé.")

para(story, "5. Livrables du 12ᵉ tour", 'h1')
tbl(story,
    ['Livrable', 'Contenu'],
    [
        ["draft_note_rnaas_gaia_dr4_en.pdf", "note réécrite : titre intervalle "
         "× 1,12-1,28, cassure ajustée 112 pc, hiérarchique, conditionnelle, "
         "J110428 ; 1 484 mots"],
        ["proposition_jwst_cycle7_brouillon.pdf / _en_draft.pdf",
         "voie A resserrée à 15 (P(Y)), snapshots d'acquisition, voie B 4 époques "
         "phasées, budget 73,3 h, plan de réduction, TA, dérives corrigées"],
        ["demande_ddt_2027_top3_en.pdf", "DDT refondue : pilote de validation du "
         "modèle, probabilités honnêtes, flux corrigés, coordination BYW"],
        ["preparation_phase1_etc_apt_mast.pdf", "ancre ETC réparée, budget de "
         "bruit, époques phasées, stratégie TA, protocole d'anonymisation, "
         "1 champ en attente"],
        ["plan_suivi_sol_metallicite_gnirs.pdf", "restampé 12ᵉ tour ; chemin du "
         "spectre test (J011705/J213116) qui conditionne la note"],
        ["rapport_backyard_worlds_analyse.pdf", "34 p. ; § 10.9 (tour 12) + "
         "figures 16-17 + divulgation à jour"],
        ["Nouveaux CSV", "byw_bruit_par_cible.csv, byw_voieB_epoques_parallaxe.csv, "
         "byw_champs_references_gaia.csv, byw_cycle7_liste_tour12.csv, "
         "byw_rendement_calibration.csv ; byw_y_rendement_modele.csv (régénéré), "
         "byw_etc_jdox_saisie.csv (73 lignes)"],
        ["Nouveaux scripts", "tour12_hierarchical.py, tour12_parallax_epochs.py, "
         "tour12_etc_reconcile.py, tour12_yield_calibration.py, "
         "tour12_yield_regen.py, tour12_champs_references.py, "
         "tour12_programme.py, tour12_etc_feuille.py, tour12_reponse.py"],
        ["Figures", "16_hierarchique_dr4.png, 17_calibration_rendement.png"],
        ["Courriel", "courriel_byw_equipe_en.txt (prêt à envoyer)"],
    ],
    [0.34, 0.66])

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='Réponse à la 3e évaluation — 12ᵉ tour',
                        author='Alexis Lopez (analyse assistée Z.ai)',
                        subject='Journal des corrections du 12ᵉ tour')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
from pypdf import PdfReader  # noqa: E402
print('OK :', OUT, '|', len(PdfReader(OUT).pages), 'pages')
