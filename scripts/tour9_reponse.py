#!/usr/bin/env python3
"""Tour 9 — Réponse à l'évaluation externe du 14 décembre 2026.

Journal des corrections : chaque point faible et chaque suggestion de
l'évaluation est repris avec l'action menée et sa preuve. Livrable :
download/reponse_evaluation_2026-12-14_tour9.pdf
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
from reportlab.platypus import (HRFlowable, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/download/reponse_evaluation_2026-12-14_tour9.pdf'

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
S['h2'] = ParagraphStyle('H2', fontName='FreeSerif-Bold', fontSize=10.8,
                         leading=14, textColor=ACCENT,
                         spaceBefore=8, spaceAfter=3)
S['caption'] = ParagraphStyle('Caption', fontName='FreeSerif', fontSize=8.5,
                              leading=11.5, alignment=TA_JUSTIFY,
                              textColor=TEXT_MUTED, spaceAfter=8)
S['th'] = ParagraphStyle('TH', fontName='FreeSerif-Bold', fontSize=8.2,
                         leading=10.5, textColor=colors.white)
S['td'] = ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.2, leading=10.5)
S['quote'] = ParagraphStyle('Quote', fontName='FreeSerif-Italic', fontSize=9.8,
                            leading=14, alignment=TA_JUSTIFY,
                            leftIndent=0.7 * cm, rightIndent=0.5 * cm,
                            textColor=TEXT_MUTED, spaceAfter=7)

HEADER_TEXT = 'Réponse à l\'évaluation externe du 14/12/2026 — 9ᵉ tour — 15 décembre 2026'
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
para(story, 'Réponse à l\'évaluation externe du 14 décembre 2026', 'title')
para(story, 'Journal des corrections du 9ᵉ tour — Backyard Worlds : Planet 9, analyse des données publiques',
     'author')
para(story, '15 décembre 2026 — Alexis Lopez, auteur responsable ; production assistée par '
            'Z.ai (GLM). Document de travail : chaque nombre cité est recalculable depuis les '
            'CSV et scripts livrés.', 'meta')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

story.append(Paragraph('<b>1. Résumé exécutif</b>', S['h1']))
para(story,
     'L\'évaluation du 14 décembre 2026 relevait huit erreurs factuelles et onze suggestions. '
     'Ce tour traite les huit erreurs et les suggestions à impact immédiat. Le résultat central '
     'est nouveau : le recoupement avec <b>Gaia DR4</b> (66 mois, publié le 2 décembre 2026) '
     'fournit <b>120 parallaxes significatives</b> — contre 22 avec DR3 — et confirme deux '
     'régimes : rapport d phot./d Gaia de <b>0,89</b> sous 120 pc et <b>0,50</b> au-delà, avec '
     'des intervalles qui excluent l\'unité. DR4 confirme aussi la cinématique chaude des '
     'candidates lointaines (11/18 au-dessus de 100 km/s) mais signale 74 % de son échantillon '
     'comme astrométriquement non fiable : il ne tranche donc pas entre sous-naines et '
     'artefacts — la spectroscopie reste l\'arbitre. En conséquence, la recalibration '
     '« × 2,25 globale » est abandonnée au profit d\'une prescription conditionnelle.')
para(story,
     'Les corrections factuelles sont faites et vérifiées : référence Burgasser corrigée partout '
     '(ApJ 982, 79 ; 31 sous-naines T ; classification de métallicité), audit bibliographique '
     'automatisé (12/13 références résolues, 0 échec), décalage AB−Vega W2 corrigé à +3,34 '
     '(Jarrett et al. 2011), notation Monte-Carlo levée, rendement Y doté d\'un intervalle '
     'crédible (18 [12-23] à 90 %), troisième époque NIRCam passée en baseline, note RNAAS '
     'réécrite sur DR4 (1 498 mots références comprises).')

story.append(Paragraph('<b>2. Table de suivi point par point</b>', S['h1']))
rows = [
    [Paragraph('Point de l\'évaluation', S['th']), Paragraph('Action menée', S['th']),
     Paragraph('Preuve', S['th'])],
    [Paragraph('1. Réf. Burgasser encore fausse (AJ, « 27 Late-M and L », ApJ)', S['td']),
     Paragraph('Corrigée dans les 6 générateurs et le rapport : ApJ 982, 79, '
               '« Metallicity Classification System for T Subdwarfs », 31 sources, '
               'DOI 10.3847/1538-4357/adb39f', S['td']),
     Paragraph('audit_biblio.csv ; § Références du rapport et du plan sol', S['td'])],
    [Paragraph('2. Gaia DR4 déjà sorti, non intégré', S['td']),
     Paragraph('Recoupement complet exécuté : 171/177 appariés, 120 parallaxes ≥ 3σ '
               '(102 ≥ 5σ), deux régimes 0,89 / 0,50', S['td']),
     Paragraph('byw_gaia_dr4_parallaxes.csv, gaia_dr4_2026.json, figure 12b ; § 10.4-10.5', S['td'])],
    [Paragraph('3. Décalage AB−Vega W2 faux (+3,07)', S['td']),
     Paragraph('Corrigé à +3,34 (Jarrett et al. 2011) ; flux médians 47,2 µJy, '
               'S/N spectro 103 (80-145), 7 min pour S/N 25', S['td']),
     Paragraph('byw_y_jwst_etc_apt.csv ; phase 1 § 2 ; propositions', S['td'])],
    [Paragraph('4. Recalibration × 2,25 sur-généralisée', S['td']),
     Paragraph('Abandonnée : × 2,0 appliqué aux seules 18 ancrages lointaines '
               '(11 chaudes) ; les 225 candidates à d phot. > 120 pc ne sont pas rescalées', S['td']),
     Paragraph('recalibration_2026.json ; note RNAAS Table 1', S['td'])],
    [Paragraph('5. Régime proche « dans la dispersion »', S['td']),
     Paragraph('Rectifié : 0,89 [0,88-0,94], intervalle excluant 1,0 → facteur 1,12', S['td']),
     Paragraph('gaia_dr4_2026.json ; § 10.4', S['td'])],
    [Paragraph('6. Notation Monte-Carlo ambiguë (σ_ln 1,30)', S['td']),
     Paragraph('Levé : facteur multiplicatif 1,30 à 1σ, σ_ln = 0,26', S['td']),
     Paragraph('rapport § 10.6 ; suivi11_montecarlo.py', S['td'])],
    [Paragraph('7. Rendement Y « marketing » (17,8 ± 2,4)', S['td']),
     Paragraph('Intervalle credible bayésien : 18 [12-23] à 90 %, 13 probables / '
               '8 à trancher / 7 T tardives', S['td']),
     Paragraph('yield_bayes_2026.json ; byw_y_rendement_modele.csv', S['td'])],
    [Paragraph('8. Parallaxe voie B sous-déterminée (2 époques)', S['td']),
     Paragraph('3ᵉ époque NIRCam en baseline pour les 7 cibles ; budget '
               'A 52,5 + B 12,6 + C 9,9 = 75,0 h', S['td']),
     Paragraph('propositions FR/EN, phase 1 ; suivi10_etc_apt.py', S['td'])],
    [Paragraph('9. Chevauchement top-3 / Euclid Q1 / SPHEREx', S['td']),
     Paragraph('J181011+654319 est à 1,2° du centre de l\'EDF-N (champ Q1) : '
               'nouveauté à vérifier dans Žerjal et al. 2026 ; J194046 et J195303 à 14-16°, hors champ', S['td']),
     Paragraph('calcul angulaire, § 5 ci-dessous', S['td'])],
    [Paragraph('10. Zenodo, environnement, collaborateur', S['td']),
     Paragraph('requirements.txt, CITATION.cff et métadonnées Zenodo préparés ; '
               'courriel d\'invitation rédigé', S['td']),
     Paragraph('download/requirements.txt, CITATION.cff, zenodo.json', S['td'])],
    [Paragraph('11. Comptage RNAAS avec références', S['td']),
     Paragraph('1 498 mots tous éléments compris, résumé 143 ; porte ≤ 1 500 dans pdf_qa.py', S['td']),
     Paragraph('draft_note_rnaas_gaia_dr4_en.pdf ; pdf_qa.py PASS', S['td'])],
]
t = Table(rows, colWidths=[4.9 * cm, 7.2 * cm, 4.2 * cm])
t.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('FONTNAME', (0, 0), (-1, -1), 'FreeSerif'),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
    ('TOPPADDING', (0, 0), (-1, -1), 3),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
]))
story.append(t)
story.append(Paragraph('Tableau 1 — Suivi des onze points de l\'évaluation. '
                        'Les colonnes « Preuve » renvoient aux fichiers livrés.',
                        S['caption']))

story.append(Paragraph('<b>3. Gaia DR4 : le résultat du tour</b>', S['h1']))
para(story,
     'Les 177 candidates dotées d\'une photométrie Gaia dans la table de Schneider et al. '
     'ont été requêtées à l\'archive ESA par cônes de 2", positions propagées à l\'epoch '
     '2016,0 avec les mouvements propres de la Table 1. 171 retrouvent leur source DR4 '
     '(|ΔG| ≤ 0,2 ; séparation médiane 0,29"), et les mouvements propres DR4 et CatWISE '
     'concordent (résidu médian 6 mas/an ; 118/120 à moins de 30 mas/an) : l\'association '
     'n\'est pas un alignement fortuit. DR4 améliore le signal sur bruit de 1,49 (erreurs '
     '1,08 → 0,73 mas) et livre 120 parallaxes ≥ 3σ (102 ≥ 5σ, 69 ≥ 8σ) — 5,5 fois le '
     'rendement de DR3.')
para(story,
     'Les deux régimes sont nets et robustes au seuil de signal : sous 120 pc (102 ancrages), '
     'rapport médian 0,89 [0,88-0,94] — un décalage réel de 11 %, l\'intervalle excluant 1,0 ; '
     'au-delà (18 ancrages), 0,50 [0,48-0,55], soit un facteur 2,0 [1,8-2,1]. Les résultats '
     'tiennent à 5σ (0,90 / 0,45) comme à 8σ (0,89 / 0,45). Les lointaines sont plus '
     'brillantes que leur type (M_G 14,9 contre 16,7) et cinétiquement chaudes : 11/18 '
     'au-dessus de 100 km/s, médiane 109 km/s — la signature attendue de sous-naines.')
para(story,
     'Deux garde-fous empêchent de surinterpréter. D\'une part, 74 % des 120 ancrages portent '
     'le drapeau « unreliable astrometry » de DR4 (presque tous à G > 20,5) ; d\'autre part, '
     'un ancre montre la fragilité de ces mesures : CWISE J192402.12+181726.0 passe de '
     '16,94 ± 3,36 mas (DR3) à 2,50 ± 2,72 mas (DR4), soit de 59 à 400 pc. DR4 confirme donc '
     'les deux régimes et la cinématique, mais ne tranche pas entre sous-naines et artefacts : '
     'seule la spectroscopie le fera.')
para(story,
     'Conséquence sur le classement : en substituant les distances Gaia aux distances '
     'photométriques pour les 120 ancrages, 94 progressent, 23 reculent, 3 restent stables '
     '(écart médian 28 places, maximum 1 355). Trois candidates du top 120 s\'effondrent de '
     'plus de 800 places (J164237.34-054008.4 : 117ᵉ → 1 472ᵉ ; J202447.91-513724.0 : '
     '105ᵉ → 1 433ᵉ ; J043926.10+133414.3 : 103ᵉ → 947ᵉ) parce que leur distance '
     'photométrique était sous-estimée de 20 à 25 %. Le classement doit donc utiliser les '
     'distances Gaia partout où elles existent ; la version corrigée est livrée dans '
     '<i>byw_parallaxes_classement_spt.csv</i>.')

story.append(Paragraph('<b>4. Recalibration conditionnelle, et non globale</b>', S['h1']))
para(story,
     'L\'ancienne prescription « × 2,25 au-delà de 120 pc » est retirée. Elle était dérivée de '
     '9 ancrages DR3 et appliquée à 225 candidates dont la majorité sont des naines L de disque '
     'normales, dont les distances sont correctes. La prescription devient conditionnelle : '
     '× 1,12 [1,06-1,14] pour le régime proche (décalage réel, mesuré sur 102 ancrages), et '
     '× 2,0 [1,8-2,1] uniquement pour les 18 ancrages lointaines — dont 11 cinétiquement '
     'chaudes. Les 225 candidates à distance photométrique > 120 pc (7,5 % des confirmées) '
     'ne sont pas rescalées : la métallicité, non la distance, est le critère physique. '
     'La note RNAAS (Table 1) porte cette prescription ; le modèle M_G(spt) ajusté sur 81 '
     'ancrages proches L0-L2.5 vaut 0,34 × spt + 12,8 (RMS 0,57 mag), et les lointaines '
     'résident 1,6 mag au-dessus de cette séquence.')

story.append(Paragraph('<b>5. Vérification de nouveauté du top-3 (Euclid Q1, SPHEREx)</b>', S['h1']))
para(story,
     'Les trois cibles DDT ont été confrontées aux champs profonds d\'Euclid Q1. EDF-N est '
     'centré sur 269,73° / +66,02° et couvre environ 20 deg² (rayon ≈ 2,5°) : '
     'J181011.19+654319.0 en est à 1,19° — donc <b>dans le champ Q1</b> — tandis que '
     'J194046.45+804155.2 (16,1°) et J195303.00+770413.4 (14,0°) en sont hors. La nouveauté '
     'de J181011 doit donc être vérifiée dans les catalogues Q1 de Žerjal et al. (2026) avant '
     'd\'être revendiquée ; les deux autres sont géométriquement hors champ. SPHEREx fournit '
     'un cube spectrophotométrique tout ciel, pas de spectres pointés : ces candidates '
     '(W2 ≈ 16-17) restent en dessous de sa profondeur au-delà de 3,8 µm et ne disposent pas '
     'de spectres publics exploitables. La vérification croisée avec le catalogue Q1 reste à '
     'exécuter lorsque celui-ci sera ingéré (VizieR non disponible).')

story.append(Paragraph('<b>6. Audit bibliographique</b>', S['h1']))
para(story,
     'Un script (<i>tour9_audit_biblio.py</i>) résout chaque référence citée par son DOI '
     '(Crossref) ou son identifiant arXiv, compare le titre et la revue à la citation, et '
     'exporte <i>audit_biblio.csv</i>. Résultat : 12 références résolues et conformes, '
     '1 citation conservée sans DOI (Kirkpatrick et al. 2021, ApJS 253, 7), 0 échec. '
     'L\'audit a détecté au passage un faux DOI dans la liste de travail : '
     '10.1086/592934 renvoie à <i>The Journal of British Studies</i> ; le bon DOI de '
     'Saumon & Marley 2008 (ApJ 689, 1327) est 10.1086/592734. La référence Burgasser est '
     'désormais correcte dans le rapport, le plan sol et la note.')

story.append(Paragraph('<b>7. Rendement Y : intervalle crédible</b>', S['h1']))
para(story,
     'Le modèle sigmoïde du tour 7 est conservé, mais l\'incertitude est maintenant propagée '
     'par 20 000 tirages : calibration du centre (2,9 ± 0,15) et de la largeur (0,4 ± 0,08), '
     'puis Bernoulli par candidate. Le rendement médian est 18 naines Y, avec un intervalle '
     'crédible de 90 % de [12 ; 23] (68 % : [15 ; 21]) — au lieu du « 17,8 ± 2,4 » décoratif. '
     'La répartition qualitative reste 13 probables / 8 à trancher / 7 T tardives. Comme la '
     'limite W1−W2 est une borne inférieure, ces valeurs restent prudentes.')

story.append(Paragraph('<b>8. Voie B et budget</b>', S['h1']))
para(story,
     'La troisième époque NIRCam est désormais en baseline pour les 7 candidates à faible '
     'significativité : la parallaxe devient un objectif ferme et non une option à +0,6 h. '
     'Le budget devient A 52,5 h + B 12,6 h (7 × 3 époques) + C 9,9 h = 75,0 h, soit le '
     'plafond du cycle ; l\'option MIRI (3,6 h) dépasserait le plafond et n\'est donc plus '
     'chiffrée dans la demande. Les propositions FR et EN, le dossier de préparation et le '
     'document DDT sont mis en cohérence.')

story.append(Paragraph('<b>9. Archives, environnement, collaboration</b>', S['h1']))
para(story,
     'Trois fichiers préparent le versement Zenodo : <i>requirements.txt</i> (versions '
     'épinglées), <i>CITATION.cff</i> et <i>zenodo.json</i> (métadonnées, licence CC-BY-4.0). '
     'Le dépôt lui-même reste à effectuer avec un compte Zenodo. Un courriel d\'invitation '
     'à un membre de l\'équipe Backyard Worlds / Schneider est rédigé dans le journal de '
     'bord, afin d\'obtenir l\'expertise manquante et de sécuriser la priorité.')

story.append(Paragraph('<b>10. Ce qui reste ouvert</b>', S['h1']))
para(story,
     'Trois points ne sont pas fermés par ce tour. (i) Les spectres : la spectroscopie au sol '
     'des 7 candidates « métallicité » (GNIRS, fenêtre 2027B) et le DDT restent la seule voie '
     'pour trancher entre sous-naines et artefacts. (ii) L\'ETC officiel du STScI, qui '
     'requiert un compte, doit confirmer les estimations photoniques. (iii) Le dépôt Zenodo et '
     'la réponse de l\'équipe Backyard Worlds dépendent d\'actions extérieures. Le projet est '
     'en état de préparation cohérent, pas de découverte : cette frontière est assumée.')

story.append(Paragraph('<b>Annexe — courriel d\'invitation (brouillon)</b>', S['h1']))
para(story,
     '« Objet : Backyard Worlds 2026 — recoupement Gaia DR4 et candidats Y. Bonjour, je suis '
     'l\'auteur d\'une analyse secondaire indépendante du catalogue Schneider et al. 2026 '
     '(3 006 candidates L/T). J\'ai recroisé le catalogue avec Gaia DR4 : 120 parallaxes '
     'significatives, deux régimes de distance (0,89 sous 120 pc, 0,50 au-delà) et une '
     'file de 18 candidates lointaines cinétiquement chaudes, candidates sous-naines. Je '
     'prépare une note RNAAS et un plan JWST/DDT. Seriez-vous disposé à relire le manuscrit '
     'ou à apparaître comme collaborateur ? Les données et scripts sont publics. Cordialement, '
     'A. Lopez. »', 'quote')

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='Réponse à l\'évaluation externe du 14/12/2026 — tour 9',
                        author='Alexis Lopez (analyse assistée Z.ai)',
                        subject='Journal des corrections')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK réponse :', OUT)
