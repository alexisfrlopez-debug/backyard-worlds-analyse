#!/usr/bin/env python3
"""Tour 11 — Réponse à l'évaluation du 15 décembre 2026 (2e évaluation Qwen)
et journal de la correction du doublon Zenodo.

Livrable : download/reponse_evaluation_2026-12-15_tour11.pdf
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
from reportlab.platypus import (HRFlowable, KeepTogether, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/download/reponse_evaluation_2026-12-15_tour11.pdf'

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
S['caption'] = ParagraphStyle('Caption', fontName='FreeSerif', fontSize=8.5,
                              leading=11.5, alignment=TA_JUSTIFY,
                              textColor=TEXT_MUTED, spaceAfter=8)
S['th'] = ParagraphStyle('TH', fontName='FreeSerif-Bold', fontSize=8.2,
                         leading=10.5, textColor=colors.white)
S['td'] = ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.2, leading=10.5)
S['tdl'] = ParagraphStyle('TDL', fontName='FreeSerif', fontSize=8.2,
                          leading=10.5, alignment=TA_LEFT)

HEADER_TEXT = 'Réponse à la 2e évaluation du 15/12/2026 — 11ᵉ tour — 15 décembre 2026'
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
para(story, "Réponse à la nouvelle évaluation du 15 décembre 2026", 'title')
para(story, "Journal des corrections du 11ᵉ tour — Backyard Worlds : Planet 9, "
            "analyse des données publiques", 'author')
para(story, "15 décembre 2026 — Alexis Lopez, auteur responsable ; production assistée "
            "par Z.ai (GLM). Cette seconde évaluation indépendante (dossier Zenodo v10 "
            "vérifié) relevait huit suggestions : toutes sont traitées ci-dessous, sur "
            "les générateurs de documents. Le doublon Zenodo v9/v10 signalé par l'auteur "
            "est diagnostiqué et corrigé en section 5.", 'meta')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

# ------------------------------------------------------------------ 1
story.append(Paragraph('<b>1. Résumé exécutif</b>', S['h1']))
para(story,
     "La nouvelle évaluation confirme la solidité du dossier (références vérifiées, "
     "transparence, stratégie JWST, honnêteté SPHEREx) et cible cette fois trois "
     "faiblesses de fond : un « 12 % en proche » non robuste, un rendement Y validé "
     "sur 3 objets seulement, et un calendrier ESO périmé. Le 11ᵉ tour agit sur les "
     "trois, avec des résultats qui dépassent la simple correction : (i) le headline "
     "proche passe de × 1,12 à <b>× 1,27 [1,19-1,30]</b>, restreint aux types calibrés "
     "L0-L3, le gap 0,89/0,79 étant expliqué par le drapeau DR4 (79 ancrages drapeautés "
     "à 0,95 contre 23 propres à 0,786) ; (ii) le « facteur 2 » lointain est <b>retiré "
     "des prescriptions</b> : une simulation de sélection Gaia G ≤ 21 sans aucun "
     "décalage intrinsèque le reproduit (0,44-0,60 selon la dispersion de luminosité, "
     "contre 0,50 observé) ; (iii) le rendement Y des 28 candidates W2-only est "
     "<b>recalibré sur l'étalon-or externe</b> de Cepeda-Arroita & Rebolo 2026 "
     "(22 naines Y littérature + 534 T5-T9.5) : le sigmoïde migre du centre 2,9 au "
     "centre 4,07, l'ancien « plancher 18 [12-23] » est retiré — il reposait sur une "
     "miscalibration — et le rendement honnête devient <b>2 [0-6] à la limite stricte, "
     "4-12 en censure W1 réaliste</b>. Le calendrier ESO est corrigé (cycles annuels "
     "P118 clôturé le 22/09/2026 ; FTC 117B demain 16/12 ; première échéance réaliste "
     "FTC 118A, appel annoncé février 2027), les recoupements externes demandés sont "
     "exécutés (Honaker 2026b : 1/200 ; UltraCoolSheet In Progress : 0 nouvelle "
     "coïncidence), et la feuille de saisie ETC officiel complète est livrée.")

# ------------------------------------------------------------------ 2
story.append(Paragraph('<b>2. Les huit suggestions : action et preuve</b>', S['h1']))
rows = [
    ['1. Corrige le headline proche (0,89 tiré vers 1 ; utiliser le sous-échantillon '
     'propre / Lutz-Kelker, × 1,25-1,28)',
     'Headline changé partout : facteur de tête × 1,27 [1,19-1,30] = médiane de '
     '1/propre (1,27), 1/LK (1,28), 1/postérieur (1,27). Le gap est expliqué, pas '
     'esquivé : 79 ancrages drapeautés DR4 à 0,95, 23 propres à 0,786 [0,77-0,84].',
     'data/tour11_selection.json ; recalibration_2026.json ; rapport § 10.4 ; '
     'note RNAAS (titre, abstract, Table 1)'],
    ['2. Modélise la fonction de sélection (prior galactique + G ≤ 21, dépendance des '
     'types)',
     'Posterior bayésien par ancre (prior exponentiel 150-600 pc testé ; fenêtre G '
     '≤ 21 douce) + simulation Malmquist d\'une population de champ sans décalage '
     'intrinsèque : le régime lointain observé (0,50) est reproduit (0,60 à σ_M = '
     '0,8 ; 0,44 à 1,2 ; surbrillance simulée -1,1 à -1,8 mag contre -1,6 mesuré). '
     'Le posterior remonte le rapport lointain à 0,59.',
     'tour11_selection.py ; figure 12c ; rapport § 10.4'],
    ['3. Restreins le facteur proche aux types calibrés (L0-L3)',
     'Prescription restreinte aux L0-L3 à d phot. < 120 pc ; les candidates T/Y '
     'proches sont marquées, pas corrigées (aucun ancre parallaxique T/Y dans '
     'l\'échantillon). La recalibration × 2 des 18 ancrages lointains est retirée '
     '(sélection dominante).',
     'recalibration_2026.json (restriction, statut lointain) ; note RNAAS Table 1'],
    ['4. Valide le rendement Y sur l\'échantillon SPHEREx complet (T5-Y, couleurs '
     'WISE), pas sur 3 objets',
     'Recalibration MLE sur l\'étalon-or (22 Y littérature + 534 T5-T9.5, couleurs '
     'CatWISE mesurées ; DOI 10.5281/zenodo.24527431) : centre 4,07 [3,95-4,25]. '
     'L\'ancien modèle surtestimait P(Y) d\'un facteur 3-6 dans la plage 2,5-3,7. '
     'Rendement recalculé : 2 [0-6] à la limite ; 4/6/9/12/15 pour +0,2/+0,4/+0,6/'
     '+0,8/+1,0 mag d\'excès. Le « plancher 18 » est retiré ; l\'argument du '
     'programme devient l\'extrême rougeur, pas un nombre promis. La validation '
     'n=3 est relativisée (les auteurs attendent ~6 vraies Y sur 15 typées).',
     'tour11_spherex_yield.py ; tour11_yield_spherex.json ; figure 15 ; '
     'rapport § 10.3 ; propositions FR/EN ; DDT'],
    ['5. Corrige le calendrier ESO (P112 n\'existe plus ; P118 clôturé 22/09/2026 ; '
     'FTC 117B au 16/12/2026)',
     'Vérifié aux sources ESO : cycles annuels ; P118 (1er mai 2027-30 avril 2028) '
     'clôturé le 22/09/2026 ; FTC 117B (échéance 16/12/2026 12h00 CET, mars-avril '
     '2027, plafond 30 h) trop imminent pour un premier dépôt indépendant ; la '
     'première échéance réaliste est FTC 118A (appel annoncé février 2027, mai-'
     'août 2027), puis 118B, 118C et l\'appel P119 (~septembre 2027). Le plan sol '
     'est corrigé en conséquence (noyau Gemini 2027B ; X-shooter via FTC 118A).',
     'plan_suivi_sol_metallicite_gnirs.pdf (§ 4) ; couverture ; '
     'eso.org/sci/observing/phase1/fast-track-channel.html'],
    ['6. Cross-matche Honaker 2026b (81 spectres) et mets à jour l\'UltraCoolSheet '
     'contre les 28 Y + 15 métallicité + top-50',
     'Recoupement positionnel (5 arcsec) des 200 spectroscopés Honaker contre le '
     'catalogue : 1 seule coïncidence (J110428.22+651320.0 — L3 au spectre contre '
     'L6 en phototype), aucune dans le top 50, les 28 Y, le top 3 DDT ni les 15 '
     'chaudes. UCS v2.0 Main (3 890) + feuille In Progress (3 957) re-contrôlées : '
     'une seule ligne du catalogue sur 3 086 tombe d\'un objet connu (J141329.72-'
     '270845.6 = PSO J213.3-027.3, 0,93 arcsec) — « 99,97 % neuf » remplace '
     '« 100 % neuf ».',
     'tour11_honaker.py ; byw_honaker_2026b_recoupement.csv ; rapport § 10.1'],
    ['7. L\'avancée réelle, c\'est un spectre : GNIRS/FIRE/X-shooter de J213116 '
     '(L6 à 224 pc) ou J011705 (187 km/s)',
     'Les deux anomalies sont élevées cibles n° 1 du plan sol : J011705.60-482856.9 '
     '(parallaxe 9,2σ, v_tan 187 km/s) et J213116.50-125010.1 (L6 que Gaia place à '
     '224 pc, RUWE 1,03) ouvrent chaque passe du noyau ; un seul spectre tranche '
     'sous-naine pauvre en métaux contre artefact. Elles sont déjà dans le noyau '
     '2027B — leur priorité est maintenant explicite dans le plan, le rapport '
     '§ 10.5 et la note RNAAS.',
     'plan_suivi_sol_metallicite_gnirs.pdf (§ 1, « Cibles n° 1 ») ; rapport § 10.5'],
    ['8. ETC officiel + squelette APT dès l\'ouverture de l\'appel ; S/N officiels, '
     'pas des placeholders',
     'Feuille de saisie machine-actionnable livrée : byw_etc_jdox_saisie.csv — 42 '
     'lignes, une par calcul JDox (21 NIRSpec Fixed Slit G395H/F290LP S200A1 + 21 '
     'époques NIRCam F444W), avec par cible la densité de flux, le fond (1,2 × '
     'zodiacal minimal), la trame (NRSIRS2) et le S/N PLANCHER attendu. Le dossier '
     'de préparation pointe dessus ; les S/N restent étiquetés planchers (~2 mag '
     'conservateurs) en attendant l\'exécution officielle à l\'ouverture de '
     'l\'appel.',
     'byw_etc_jdox_saisie.csv ; preparation_phase1_etc_apt_mast.pdf (§ 2)'],
]
tab_rows = [[Paragraph('Suggestion de l\'évaluation', S['th']),
             Paragraph('Action du 11ᵉ tour', S['th']),
             Paragraph('Preuve (fichiers livrés)', S['th'])]]
for a, b, c in rows:
    tab_rows.append([Paragraph(a, S['tdl']), Paragraph(b, S['tdl']),
                     Paragraph(c, S['tdl'])])
t = Table(tab_rows, colWidths=[5.2 * cm, 7.4 * cm, 4.3 * cm], repeatRows=1)
t.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('TOPPADDING', (0, 0), (-1, -1), 4),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ('LEFTPADDING', (0, 0), (-1, -1), 5),
    ('RIGHTPADDING', (0, 0), (-1, -1), 5),
]))
story.append(t)
story.append(Spacer(1, 6))
para(story, "Les deux « emballements de framing » relevés sont également traités : le "
            "« facteur 2 au-delà de 120 pc » devient « une description empirique sous "
            "sélection » (rapport § 10.4, note RNAAS), et le DDT n\'annonce plus « the "
            "three highest-priority Y-dwarf spectra still unobserved by JWST » mais "
            "« three compelling, still-unobserved spectra at the cold edge of the "
            "census », appuyés sur l\'extrême rougeur et le mouvement plutôt que sur "
            "un rendement chiffré retiré.", 'caption')

# ------------------------------------------------------------------ 3
story.append(Paragraph('<b>3. Les trois analyses nouvelles, en bref</b>', S['h1']))
para(story,
     "<b>3.1 Sélection et deux régimes.</b> Le posterior bayésien (prior galactique + "
     "fenêtre Gaia G ≤ 21) et la simulation Malmquist convergent : le régime proche "
     "des ancrages propres (0,79) n\'est pas expliquable par la sélection (elle ne "
     "produit que 0,91-0,96 en proche) — il est réel et justifie × 1,27 sur les L0-L3 ; "
     "le régime lointain (0,50) est expliqué par la seule fenêtre G ≤ 21 (0,44-0,60 "
     "simulés), et la recalibration × 2 est retirée. Sensibilité : l\'échelle du prior "
     "(150-600 pc) déplace les médianes de moins de 0,02 ; les conclusions tiennent.")
para(story,
     "<b>3.2 Rendement Y.</b> L\'étalon-or externe est sans appel : à W1−W2 = 2,5-3,7, "
     "la fraction observée de Y est de 0-13 %, pas 37-79 % comme le prêdisait le modèle "
     "du 7ᵉ tour. Le rendement des 28 candidates W2-only dépend donc de la censure W1 : "
     "2 [0-6] à la limite stricte, 4-12 pour des excès réalistes (+0,2 à +0,8 mag), "
     "15-23 en censure extrême. La demande JWST n\'est pas retirée — elle est repositionnée : "
     "ces sources restent les plus rouges et les plus rapides jamais criblées, la "
     "calibration externe donne P(Y) > 50 % dès W1−W2 ≥ 3,7, et chaque spectre tranche.")
para(story,
     "<b>3.3 Recoupements externes.</b> Honaker et al. 2026b (200 spectroscopés, 81 "
     "nouvelles découvertes, 23 indicateurs de faible métallicité) recoupe le catalogue "
     "sur une seule ligne — AUCUNE cible clé n\'est touchée : nos priorités restent "
     "inédites. L\'UltraCoolSheet (Main + In Progress) n\'ajoute qu\'une coïncidence "
     "positionnelle unique (PSO J213.3-027.3). L\'esdL5 extrême de Honaker (CWISE "
     "J225146.07−460704.9, [M/H] = −1,63, v_tan = 503 km/s) est hors catalogue — mais "
     "il valide la stratégie « file métallicité » de bout en bout.")

# ------------------------------------------------------------------ 4
story.append(Paragraph('<b>4. Cohérence des documents régénérés</b>', S['h1']))
para(story,
     "Tous les générateurs sont patchés, pas les PDF : les corrections sont durables. "
     "Le rapport (tour n° 11, sections 10.1, 10.3, 10.4, 10.5, 10.8, annexe A, figures "
     "12c et 15), la note RNAAS (1 495 mots, abstract 150, titre et Table 1 réécrits, "
     "11th revision), les propositions FR/EN (rendement et argumentaire), le DDT 2027, "
     "le plan sol (calendrier ESO, cibles n° 1) et le dossier de préparation (feuille "
     "ETC) sont restampés. Les QA automatiques (pdf_qa, verify_stats, audit des "
     "placeholders) sont passés sur les nouveaux fichiers ; verify_stats gagne une "
     "section « tour 11 » (facteur × 1,27, rendement recalibré, recoupements).")

# ------------------------------------------------------------------ 5
story.append(Paragraph('<b>5. Doublon Zenodo v9/v10 : diagnostic et correction</b>', S['h1']))
para(story,
     "<b>Le constat de l\'auteur est exact.</b> Le dépôt du 10ᵉ tour (10.5281/zenodo."
     "25227977) n\'est pas attaché au concept du 9ᵉ (10.5281/zenodo.25224682) : Zenodo "
     "le montre comme une famille indépendante, d\'où le doublon. <b>La cause est "
     "double.</b> D\'abord, le DOI de concept du tour 9 (25224682) est côté instance "
     "dans un état supprimé (HTTP 410 « The record has been deleted ») alors que le "
     "record concret 25224683 vit toujours : l\'action « nouvelle version » sur ce "
     "record est inutilisable, et le tour 10 s\'est rabattu sur un dépôt neuf en "
     "déclarant le lien par les métadonnées (relation isNewVersionOf) — une déclaration "
     "DataCite, pas un attachement interne. Ensuite, la création des dépôts passe par "
     "la nouvelle API Zenodo (l\'ancienne /api/deposits est retirée : 404), dont le "
     "transcodage a de surcroît perdu au tour 9 la version, la licence, les mots-clés "
     "et les identifiants liés (constaté et corrigé ce tour).")
para(story,
     "<b>Corrections exécutées le 15/12 (tour 11).</b> (1) Le record du tour 9 est "
     "complété et republié proprement par son canal d\'édition : version 9.0, licence "
     "CC-BY-4.0 et identifiants liés posés (isSupplementTo arXiv:2604.01323, cites "
     "Burgasser 2025, et surtout <b>isPreviousVersionOf → 10.5281/zenodo.25227977</b> : "
     "la chaîne est maintenant explicite dans les deux sens) ; l\'archive et le DOI "
     "sont inchangés (md5 vérifié). (2) <b>Le tour 11 est déposé comme une VRAIE "
     "nouvelle version du concept 10.5281/zenodo.25227975</b> — la première vraie "
     "version de la famille : à partir d\'ici, chaque tour versionne ce concept et le "
     "DOI à citer est le DOI de concept 10.5281/zenodo.25227975 (il pointe toujours "
     "sur la dernière version). (3) Un <b>courriel d\'assistance est préparé</b> "
     "(message_zenodo_assistance_v9_v10.txt) demandant à Zenodo de restaurer le "
     "concept 25224682 et d\'y rattacher le record 25227977 — seule opération que "
     "l\'API n\'offre pas ; la licence et les mots-clés du v9, que l\'API d\'édition "
     "ignore, y sont mentionnés pour correction via l\'interface.")

# ------------------------------------------------------------------ 6
story.append(Paragraph('<b>6. Ce que l\'évaluation a noté de fort, et qui est conservé</b>', S['h1']))
para(story,
     "Fondations vérifiées, transparence (assistance IA déclarée, double-aveugle des "
     "brouillons, scripts + données + historique tour à tour), stratégie JWST "
     "économique en temps télescope, honnêteté SPHEREx (3/28 déjà typées à basse "
     "résolution, 24 sans spectre), durcissement DR4 (sous-échantillon propre, "
     "Lutz-Kelker, point zéro, coupures 5σ/8σ) et arithmétique vérifiée : ces acquis "
     "sont conservés et cités dans le rapport restampé. La voie suivie reste celle que "
     "l\'évaluation trace : des corrections dures sur les générateurs, pas des "
     "rustines sur les PDF, et la spectroscopie comme seul juge — « l\'avancée réelle, "
     "c\'est un spectre ».")

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.7 * cm, bottomMargin=1.6 * cm,
                        title='Réponse à l\'évaluation du 15/12/2026 — 11ᵉ tour',
                        author='Alexis Lopez')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK réponse tour 11 :', OUT)
