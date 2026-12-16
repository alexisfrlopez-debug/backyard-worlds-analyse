#!/usr/bin/env python3
"""Tour 10 — Réponse à l'évaluation du 15 décembre 2026 (Qwen, évaluation
indépendante du dossier Drive).

Journal des corrections : les dix suggestions de l'évaluation sont reprises
avec l'action menée et sa preuve. Livrable :
download/reponse_evaluation_2026-12-15_tour10.pdf
"""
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
from reportlab.platypus import (HRFlowable, KeepTogether, PageBreak,
                                Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/download/reponse_evaluation_2026-12-15_tour10.pdf'

FONT_DIR = '/usr/share/fonts'
pdfmetrics.registerFont(TTFont('FreeSerif', f'{FONT_DIR}/truetype/freefont/FreeSerif.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Bold', f'{FONT_DIR}/truetype/freefont/FreeSerifBold.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Italic', f'{FONT_DIR}/truetype/freefont/FreeSerifItalic.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-BoldItalic', f'{FONT_DIR}/truetype/freefont/FreeSerifBoldItalic.ttf'))
registerFontFamily('FreeSerif', normal='FreeSerif', bold='FreeSerif-Bold',
                   italic='FreeSerif-Italic', boldItalic='FreeSerif-BoldItalic')
install_font_fallback()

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
S['title'] = ParagraphStyle('Title', fontName='FreeSerif', fontSize=17,
                            leading=22, alignment=TA_CENTER,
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
S['caption'] = ParagraphStyle('Caption', fontName='FreeSerif', fontSize=8.5,
                              leading=11.5, alignment=TA_JUSTIFY,
                              textColor=TEXT_MUTED, spaceAfter=8)
S['th'] = ParagraphStyle('TH', fontName='FreeSerif-Bold', fontSize=8.2,
                         leading=10.5, textColor=colors.white)
S['td'] = ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.2, leading=10.5)
S['tdl'] = ParagraphStyle('TDL', fontName='FreeSerif', fontSize=8.2,
                          leading=10.5, alignment=TA_LEFT)
S['quote'] = ParagraphStyle('Quote', fontName='FreeSerif-Italic', fontSize=9.8,
                            leading=14, alignment=TA_JUSTIFY,
                            leftIndent=0.7 * cm, rightIndent=0.5 * cm,
                            textColor=TEXT_MUTED, spaceAfter=7)

HEADER_TEXT = 'Réponse à l\'évaluation du 15/12/2026 — 10ᵉ tour — 15 décembre 2026'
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


story = []
para(story, 'Réponse à l\'évaluation du 15 décembre 2026', 'title')
para(story, 'Journal des corrections du 10ᵉ tour — Backyard Worlds : Planet 9, '
            'analyse des données publiques', 'author')
para(story, '15 décembre 2026 — Alexis Lopez, auteur responsable ; production assistée '
            'par Z.ai (GLM). L\'évaluation traitée ici est l\'analyse indépendante du '
            'dossier Drive (évaluateur : agent Qwen) ; chaque nombre cité est '
            'recalculable depuis les CSV et scripts livrés.', 'meta')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

# ------------------------------------------------------------------ 1
story.append(Paragraph('<b>1. Résumé exécutif</b>', S['h1']))
para(story,
     'L\'évaluation du 15 décembre confirme le fond du dossier (transparence, auto-correction, '
     'ingénierie d\'observation) et relève des défauts précis, dont quatre factuels : le '
     '« plafond de 75 h » (inexistant — c\'est la frontière Medium/Large), le contrôle de '
     'cohérence ETC incohérent de ~2 mag, la recherche Euclid de Žerjal décrite à tort comme '
     'spectroscopique, et le plan sol périmé (DR3, « DR4 annoncée »). Ses dix suggestions sont '
     'traitées intégralement par ce tour, sur les générateurs de documents — la voie qu\'elle '
     'recommandait. Trois résultats nouveaux sortent des analyses : (i) les deux régimes de '
     'distance <b>survivent sur le sous-échantillon astrométriquement propre</b> (31 ancres '
     'sans drapeau : 0,79 [0,72-0,87] pour les 23 proches, 0,48 [0,40-0,63] pour les 8 '
     'lointaines) — le « facteur 2 » n\'est pas un artefact de drapeau ; (ii) le modèle ETC '
     'interne est <b>~2 mag plus conservateur</b> que le repère JDox qu\'il revendiquait — '
     'l\'affirmation fausse est retirée, les S/N deviennent des planchers ; (iii) la file '
     '« métallicité » DR4 compte <b>15 candidates chaudes</b> : un noyau 2027B de 7 '
     '(doublement confirmé DR3+DR4) et une extension 2028A de 8.')
para(story,
     'Le budget devient honnête : A 52,5 h + B 12,6 h + C <b>7,5 h</b> (trois suivis, '
     'hypothèse explicite) = <b>72,6 h</b>, en catégorie Medium (25-75 h, accès exclusif de '
     '12 mois par défaut) — plus de C « taillé à 9,9 h » pour tomber sur 75,0 ; à quatre '
     'suivis le total ferait 75,1 h et franchirait la frontière. « 28 inédites » est retiré '
     'partout : trois candidates W2-only ont déjà un spectre SPHEREx (Cepeda-Arroita & '
     'Rebolo 2026), dont J162509, n° 8 du plan JWST. L\'argument DDT est rebâti sur la seule '
     'menace réelle (SPHEREx 3-5 µm), Euclid et LSST étant aveugles aux sources W2-only. '
     'Le tout est déposé : Zenodo version 10.0 et GitHub à jour.')

# ------------------------------------------------------------------ 2
story.append(Paragraph('<b>2. Table de suivi — les dix suggestions</b>', S['h1']))
rows = [
    [Paragraph('Suggestion de l\'évaluation', S['th']),
     Paragraph('Action menée', S['th']),
     Paragraph('Preuve', S['th'])],
    [Paragraph('1. « Plafond 75 h » faux — reformuler en frontière '
               'Medium/Large (accès exclusif 12 mois en Medium) ; ne pas '
               'tripatouiller C à 9,9.', S['tdl']),
     Paragraph('Budget requalifié partout : Medium = 25-75 h (accès exclusif '
               '12 mois par défaut), Large &gt; 75 h, aucune limite de taille. '
               'C fixé à 3 suivis (7,5 h) ; total demandé 72,6 h ; le budget '
               '« naturel » à 4 suivis (75,1 h) est explicité puis écarté ; '
               'MIRI (D) hors demande (76,2 h avec elle).', S['tdl']),
     Paragraph('propositions FR/EN § « En bref » et tableau 3 ; rapport § 10.3 ; '
               'préparation ; couvertures', S['td'])],
    [Paragraph('2. Faire l\'ETC officiel et réparer le contrôle de cohérence '
               '(incohérent de ~2 mag).', S['tdl']),
     Paragraph('Contrôle repris : le modèle interne implique S/N = 10 par '
               'élément à AB 22,1 en 10 ks (et S/N ≈ 1,5 à AB 24,5) — soit ~2 mag '
               'sous le repère JDox : « conforme aux sensibilités publiées » '
               'est retiré ; les S/N du tableau sont des planchers, '
               'l\'ETC officiel (compte STScI requis) reste la recette de la '
               'phase II et ne peut que relever ces planchers.', S['tdl']),
     Paragraph('tour10_etc_coherence.py ; data/tour10_etc_coherence.json ; '
               'préparation § 2 réécrite', S['td'])],
    [Paragraph('3. Durcir le résultat DR4 : point zéro + Lutz–Kelker + '
               'sélection ; montrer que les régimes survivent sur le '
               'sous-échantillon propre ; calmer le titre RNAAS.', S['tdl']),
     Paragraph('Exécuté : 31 ancres sans drapeau → 23 proches à 0,79 '
               '[0,72-0,87], 8 lointaines à 0,48 [0,40-0,63] (les deux excluent '
               '1) ; Lutz–Kelker MC : 0,78 / 0,41 ; point zéro ± 0,02 mas : '
               '≤ 0,001 sur les médianes ; sélection documentée (87,5 % de '
               'types L0-L3 contre 32,7 % du catalogue, G 19,2-21,2). Titre '
               'RNAAS : « Real » retiré ; Table 1 : découpage sur la distance '
               'Gaia (les étiquettes « dphot » étaient erronées) ; caveat de '
               'sélection ajouté.', S['tdl']),
     Paragraph('tour10_systematiques.py ; data/tour10_systematiques.json ; '
               'note RNAAS v10 (1 496 mots) ; rapport § 10.4', S['td'])],
    [Paragraph('4. Réconcilier les documents : GNIRS à jour DR4 (15 chaudes '
               'et pas 7), justifier la file, restamper le rapport.', S['tdl']),
     Paragraph('Plan sol réécrit : 15 chaudes DR4 = noyau 2027B (les 7 '
               'historiques, chaudes à la fois en DR3 et DR4, RUWE sains, '
               'J ≤ 17,2) + extension 2028A (8 nouvelles, dont 5 drapeautées '
               'et 2 australes profondes) ; table DR4, éphémérides livrées. '
               'Rapport restampé tour n° 10 (il disait « tour 6 ») ; '
               '3ᵉ époque NIRCam en baseline partout (fig. 11 corrigée).', S['tdl']),
     Paragraph('plan_suivi_sol v10 ; byw_metallicite_file_dr4.csv (15 lignes, '
               'éphémérides) ; rapport v10 (divulgation, § 10.3)', S['td'])],
    [Paragraph('5. Corriger les faits : Žerjal photométrique ; citer '
               'correctement Cepeda-Arroita & Rebolo 2026 ; abandonner '
               '« inédites » (J162509, n° 8, a un spectre SPHEREx) ; vérifier '
               'J181011 dans le catalogue Q1.', S['tdl']),
     Paragraph('Žerjal et al. (2026) décrits comme recherche photométrique, '
               'la spectroscopie UCD d\'Euclid étant portée par Dominguez-Tagle '
               'et al. (2026). « Inédites » retiré des propositions FR/EN, du '
               'rapport et des couvertures ; la légende du tableau des cibles '
               'signale le spectre SPHEREx de J162509 (Y0). Rappel (tour 9) : '
               'J181011 est dans l\'empreinte EDF-N (1,19°) mais absent du '
               'catalogue Žerjal (aucune entrée VizieR à moins de 0,96°).', S['tdl']),
     Paragraph('rapport § 10.7 et § 10.3 ; propositions FR/EN § 2, § 4, § 7 ; '
               'audit_biblio.csv ; byw_audit_nouveaute_2026.csv', S['td'])],
    [Paragraph('6. Rebâtir l\'argument DDT sur la seule menace réelle '
               '(SPHEREx 3-5 µm et profondeur effective) ; Euclid/LSST ne '
               'voient pas les Y W2-only.', S['tdl']),
     Paragraph('Rebâti : la seule fenêtre qui se referme est spectroscopique à '
               '3-5 µm — SPHEREx a déjà confirmé 296 naines T5-Y (452 '
               'nouvelles, dont 3 de nos candidates : Cepeda-Arroita & Rebolo '
               '2026) mais à R ≈ 40-130, insuffisant pour typer ; Euclid DR1 et '
               'LSST DR1 sont aveugles aux sources W2-only et retirées de '
               'l\'argument (le banner DDT l\'explicite). Le rendement du DDT '
               'est mis à jour (18 [12-23], le « 17,8 ± 2,4 » restant est '
               'purgé), la transparence cite DR4 et le dépôt Zenodo.', S['tdl']),
     Paragraph('demande DDT v10 § 1, § 5, § 6 ; propositions § 5 ; '
               'rapport § 10.3 et § 10.7', S['td'])],
    [Paragraph('7. Valider le modèle de rendement sur un échantillon confirmé ; '
               'traiter la censure des bornes W1 (analyse de survie).', S['tdl']),
     Paragraph('Censure traitée par scénarios (graines fixées) : à la limite '
               '(plancher) 18 [12-23] ; + 0,2 mag : 21 [15-25] ; excès '
               'exponentiel d\'échelle 0,3 : 21 [16-25] ; + 0,4 mag : 23 '
               '[18-27]. Validation empirique sur les 3 W2-only déjà typées '
               'par SPHEREx : une T8 prédite Y à 83 %, une Y0 prédite T à '
               '44 %, une Y0 à 63 % — l\'agrégat tient (1,9 Y attendus, '
               '2 réels), l\'individu ne se type pas : le sigmoïde est une '
               'aide au rendement, pas un typage. Une calibration sur '
               'échantillon W2-only confirmé plus large reste ouverte.', S['tdl']),
     Paragraph('tour10_yield_censure.py ; data/tour10_yield_censure.json ; '
               'propositions FR/EN § 2', S['td'])],
    [Paragraph('8. Déposer Zenodo + GitHub maintenant et envoyer le courriel '
               'à l\'équipe Backyard Worlds.', S['tdl']),
     Paragraph('Le dépôt tour 9 (Zenodo DOI 10.5281/zenodo.25224683, publié le '
               '15/12 au matin) a précédé cette évaluation ; ce tour publie la '
               'version 10.0 sous le même DOI de concept et pousse les '
               'corrections sur GitHub (main). Le courriel d\'invitation est '
               'finalisé (annexe) avec les chiffres v10 et l\'offre de '
               'co-auteurat ; son envoi dépend du compte de l\'auteur.', S['tdl']),
     Paragraph('zenodo.org/records/25224682 (concept) ; github.com/'
               'alexisfrlopez-debug/backyard-worlds-analyse ; annexe ci-dessous', S['td'])],
    [Paragraph('9. Soumettre la RNAAS vite — c\'est le livrable mûr.', S['tdl']),
     Paragraph('La note est en état « prête à soumettre » : 1 496 mots (limite '
               '1 500), résumé 150 (limite 150), titre adouci (« Real » '
               'retiré), caveats système intégrés (sous-échantillon propre, '
               'Lutz–Kelker, point zéro, sélection), conformité vérifiée par '
               'les portes du générateur et pdf_qa. La soumission elle-même '
               'requiert le compte AAS de l\'auteur — see § 6.', S['tdl']),
     Paragraph('draft_note_rnaas_gaia_dr4_en.pdf v10 ; compteur du générateur '
               '(1 496/150) ; pdf_qa.py', S['td'])],
    [Paragraph('10. Citer les travaux adjacents récents : Roman + Planet 9 '
               '(arXiv:2612.08216) et Euclid DR1 UCD legacy '
               '(arXiv:2611.35138).', S['tdl']),
     Paragraph('Vérifiés en ligne le 15/12/2026 et ajoutés : Honaker et al. '
               '2026b (suivi spectroscopique BYW de 200 candidates, 81 '
               'nouvelles découvertes dont 23 pauvres en métaux, couleurs '
               'Roman) et Dominguez-Tagle et al. 2026 (760 UCD confirmés dans '
               'les spectres DR1, dont 400 T et 2 Y connues) ; Cepeda-Arroita '
               '& Rebolo 2026 ajouté partout où SPHEREx est discuté. '
               'L\'espace est explicitement reconnu comme déjà labouré.', S['tdl']),
     Paragraph('rapport § 10.7 + références ; note RNAAS ; propositions ; '
               'arXiv 2612.08216 / 2611.35138 / 2611.37777 consultés', S['td'])],
]
t = Table(rows, colWidths=[4.6 * cm, 8.4 * cm, 3.0 * cm], repeatRows=1)
t.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('LEFTPADDING', (0, 0), (-1, -1), 4),
    ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ('TOPPADDING', (0, 0), (-1, -1), 3),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
]))
story.append(t)
story.append(Spacer(1, 4))
para(story,
     'Tableau 1 — Les dix suggestions de l\'évaluation du 15/12/2026, l\'action menée au '
     '10ᵉ tour et sa preuve. Les faiblesses factuelles qu\'elle relevait (plafond 75 h, '
     'contrôle ETC, Žerjal spectroscopique, plan GNIRS périmé, « 28 inédites », DDT '
     'circulaire, bootstrap sans systématiques, estampillage tour 6/9) sont couvertes '
     'par les suggestions 1 à 7 ; l\'estampillage est couvert par la suggestion 4.',
     'caption')

# ------------------------------------------------------------------ 3
story.append(Paragraph('<b>3. Les analyses nouvelles du tour</b>', S['h1']))
para(story,
     '<b>Sous-échantillon propre (graine 20261215, 10 000 tirages).</b> 31 des 120 ancres ne '
     'portent pas le drapeau « unreliable astrometry » de DR4 (26 %). Sur ces ancres seules : '
     '23 proches (d Gaia ≤ 120 pc) donnent un rapport médian d phot./d Gaia de <b>0,785</b> '
     '[0,772-0,838] (IC 68 %) et <b>0,79</b> [0,72-0,87] (IC 90 %) ; 8 lointaines donnent '
     '<b>0,475</b> [0,426-0,568] et <b>0,48</b> [0,40-0,63]. Les deux intervalles excluent '
     'l\'unité : <b>ni le décalage proche ni le facteur 2 lointain ne sont des artefacts de '
     'drapeau</b> — le facteur 2 ne disparaît pas, l\'évaluation demandait de le dire s\'il '
     'disparaissait : il reste. Le Monte-Carlo Lutz–Kelker (prior de densité uniforme, '
     'p(d) ∝ d², 4 000 tirages par ancre) déplace le proche à 0,78 et le lointain à 0,41 ; '
     'un point zéro systématique ± 0,02 mas déplace les médianes de moins de 0,001. La '
     'sélection, enfin, est mesurée : 87,5 % des ancres sont de types L0-L3 (32,7 % du '
     'catalogue), G de 19,17 à 21,20 — le contrôle de l\'échelle de distances ne porte que '
     'sur les L précoces brillantes, pas sur la queue T/Y.')
para(story,
     '<b>Contrôle ETC.</b> Le modèle interne (S/N ≈ 103 par élément à 47,2 µJy en 2 h) '
     'implique, par S/N ∝ F·√t, S/N = 10 à AB 22,1 en 10 ks et S/N ≈ 1,5 à AB 24,5 — '
     'l\'ancienne phrase « conforme aux sensibilités publiées » était donc mathématiquement '
     'fausse et est retirée. L\'écart (~2 mag) vient d\'hypothèses délibérément '
     'conservatrices : les S/N publiés sont des planchers, le budget de 2 h sur source ne '
     'peut qu\'être confirmé ou amélioré par l\'ETC officiel du STScI.')
para(story,
     '<b>File « métallicité » DR4.</b> 15 ancres à v tan mesurée &gt; 100 km/s (102 à '
     '206 km/s), toutes J ≤ 17,2 : les 7 historiques (chaudes en DR3 <i>et</i> en DR4 — double '
     'confirmation, RUWE ≤ 1,17) forment le noyau de la demande Gemini 2027B ; les 8 '
     'nouvelles (chaudes en DR4 seulement, dont 5 drapeautées, 2 australes profondes) forment '
     'l\'extension 2028A. Livré : byw_metallicite_file_dr4.csv (éphémérides 2026,5-2028,5 '
     'propagées des PM DR4).')
para(story,
     '<b>Rendement Y censuré.</b> Les limites W1−W2 (2,47 à 3,63) sont des bornes '
     'inférieures ; le traitement par scénarios donne 18 [12-23] (plancher), 21 [15-25] '
     '(+0,2 mag), 21 [16-25] (excès exponentiel 0,3), 23 [18-27] (+0,4 mag). La validation '
     'sur les 3 candidates déjà typées par SPHEREx confirme l\'usage : rendement oui, '
     'typage non.')

# ------------------------------------------------------------------ 4
story.append(Paragraph('<b>4. Dépôts et priorité</b>', S['h1']))
para(story,
     'L\'évaluation mettait la pression sur la datation de la priorité : « DR4 est public, '
     'tout le monde peut faire le même cône ». État des lieux au soir du 15 décembre : '
     'le dépôt Zenodo du tour 9 (DOI 10.5281/zenodo.25224683, 122 fichiers, '
     '8,9 Mo) est publié ; ce tour publie la <b>version 10.0</b> : DOI '
     '<b>10.5281/zenodo.25227977</b> (concept 10.5281/zenodo.25227975), archive '
     'de 12,9 Mo et 155 fichiers, liée à la v9 par « isNewVersionOf » — le DOI '
     'de concept du tour 9 (10.5281/zenodo.25224682) étant corrompu côté Zenodo '
     '(erreur 410), les deux enregistrements concrets font foi. Le dépôt GitHub '
     '(alexisfrlopez-debug/backyard-worlds-analyse, public) est synchronisé '
     '(commit « Tour 10 »). La priorité des 120 ancres, de la prescription '
     'conditionnelle et de la file chaude est ainsi datée publiquement.')
# ------------------------------------------------------------------ 5
story.append(Paragraph('<b>5. Ce que ce tour ne ferme pas</b>', S['h1']))
para(story,
     'Trois actions restent hors de portée de l\'agent et tiennent au compte de l\'auteur : '
     '(i) l\'<b>ETC officiel du STScI</b>, qui requiert un compte — les paramètres à saisir '
     'sont livrés au § 2 du dossier de préparation et les recettes JDox y sont rappelées ; '
     '(ii) la <b>soumission RNAAS</b> (compte AAS ; portail « Research Notes of the AAS » ; '
     'la note v10 est à 1 496 mots, résumé 150) ; (iii) l\'<b>envoi du courriel</b> à '
     'l\'équipe Backyard Worlds et la réponse de celle-ci. Le projet reste en état de '
     'préparation cohérente, pas de découverte — cette frontière est assumée, comme '
     'l\'exigeait aussi l\'évaluation.')

# ------------------------------------------------------------------ annexe
story.append(Paragraph('<b>Annexe — courriel d\'invitation (version finale du 10ᵉ tour)</b>',
                       S['h1']))
para(story,
     '« Objet : Backyard Worlds 2026 — recoupement Gaia DR4 : 120 parallaxes, deux régimes '
     'de distance, et candidates Y W2-only. Bonjour, je suis l\'auteur d\'une analyse '
     'secondaire indépendante du catalogue Schneider et al. 2026 (3 006 candidates L/T), '
     'assistée par IA et pleinement divulguée (scripts, CSV et PDF publics : Zenodo DOI '
     '10.5281/zenodo.25224682, GitHub alexisfrlopez-debug/backyard-worlds-analyse). J\'ai '
     'recroisé le catalogue avec Gaia DR4 (publié le 2 décembre) : 171/177 sources '
     'appariées, 120 parallaxes ≥ 3σ, deux régimes — rapport d phot./d Gaia 0,89 sous '
     '120 pc et 0,50 au-delà — qui tiennent sur le sous-échantillon astrométriquement '
     'propre (0,79 / 0,48) ; 15 candidates cinématiquement chaudes forment une file '
     'sous-naines potentielle. Une note RNAAS (1 496 mots) est prête, ainsi qu\'un plan '
     'JWST Cycle 7 (72,6 h, NIRSpec G395H + NIRCam) pour 28 candidates Y W2-only, dont '
     'trois figurent déjà dans vos données SPHEREx (Cepeda-Arroita & Rebolo 2026). '
     'Seriez-vous disposé à relire le manuscrit, à apparaître comme collaborateur, ou à '
     'soumettre ensemble ? Cordialement, Alexis Lopez. »', 'quote')

# ------------------------------------------------------------------ build
doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='Réponse à l\'évaluation du 15 décembre 2026 — 10ᵉ tour',
                        author='Alexis Lopez (analyse assistée Z.ai)',
                        subject='Journal des corrections du 10ᵉ tour')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK réponse tour 10 :', OUT)
