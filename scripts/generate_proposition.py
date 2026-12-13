"""Ébauche de proposition JWST GO Cycle 7 — corps ReportLab + fusion couverture.

Dérivé du générateur du rapport principal (mêmes polices, palette Template 07,
aides de mise en page), sans sommaire : SimpleDocTemplate + build.
Sortie : download/proposition_jwst_cycle7_brouillon.pdf
"""
import os
import sys

import pandas as pd
from PIL import Image as PILImage

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, HRFlowable, Image, KeepTogether,
                                Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)
from pypdf import PdfReader, PdfWriter

# ---------------------------------------------------------------- chemins
SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

DATA = '/home/z/my-project/data'
OUT_BODY = os.path.join(DATA, 'proposition_body.pdf')
COVER = os.path.join(DATA, 'cover_proposition.pdf')
OUT = '/home/z/my-project/download/proposition_jwst_cycle7_brouillon.pdf'
CSV_JW = '/home/z/my-project/download/donnees/byw_y_jwst_cycle7_plan.csv'

# ---------------------------------------------------------------- polices
FONT_DIR = '/usr/share/fonts'
pdfmetrics.registerFont(TTFont('FreeSerif', f'{FONT_DIR}/truetype/freefont/FreeSerif.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Bold', f'{FONT_DIR}/truetype/freefont/FreeSerifBold.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Italic', f'{FONT_DIR}/truetype/freefont/FreeSerifItalic.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-BoldItalic', f'{FONT_DIR}/truetype/freefont/FreeSerifBoldItalic.ttf'))
registerFontFamily('FreeSerif', normal='FreeSerif', bold='FreeSerif-Bold',
                   italic='FreeSerif-Italic', boldItalic='FreeSerif-BoldItalic')
install_font_fallback()

# ---------------------------------------------------------------- palette Template 07
PAGE_BG = colors.HexColor('#f5f8fc')
CARD_BG = colors.HexColor('#e4ecf5')
TABLE_STRIPE = colors.HexColor('#eef3fa')
HEADER_FILL = colors.HexColor('#1a4a7a')
BORDER = colors.HexColor('#c0d0e2')
ACCENT = colors.HexColor('#2d7ab3')
TEXT_PRIMARY = colors.HexColor('#142840')
TEXT_MUTED = colors.HexColor('#5a7a96')

MARGIN = 2.1 * cm
PAGE_W, PAGE_H = A4
AVAIL_W = PAGE_W - 2 * MARGIN
H1_THRESHOLD = PAGE_H * 0.25

HEADER_TEXT = ("Proposition GO Cycle 7 · Astrométrie et spectroscopie des candidates "
               "naines Y de Backyard Worlds")
FOOTER_TEXT = "Z.ai — Ébauche de proposition (brouillon de travail)"

# ---------------------------------------------------------------- styles
S = {}
S['body'] = ParagraphStyle('Body', fontName='FreeSerif', fontSize=10.5,
                           leading=16.5, alignment=TA_JUSTIFY,
                           textColor=TEXT_PRIMARY, spaceBefore=0, spaceAfter=9)
S['h1'] = ParagraphStyle('H1x', fontName='FreeSerif', fontSize=17, leading=22,
                         textColor=HEADER_FILL, spaceBefore=16, spaceAfter=4)
S['caption'] = ParagraphStyle('Caption', fontName='FreeSerif', fontSize=8.5,
                              leading=11.5, alignment=TA_CENTER,
                              textColor=TEXT_MUTED, spaceBefore=0, spaceAfter=0)
S['bullet'] = ParagraphStyle('Bullet', parent=S['body'], leftIndent=14,
                             bulletIndent=3, spaceAfter=5)
S['th'] = ParagraphStyle('TH', fontName='FreeSerif', fontSize=9.5, leading=12.5,
                         alignment=TA_CENTER, textColor=colors.white)
S['td'] = ParagraphStyle('TD', fontName='FreeSerif', fontSize=9.5, leading=12.5,
                         alignment=TA_CENTER, textColor=TEXT_PRIMARY)
S['tdl'] = ParagraphStyle('TDL', parent=S['td'], alignment=TA_LEFT)
S['stat'] = ParagraphStyle('Stat', fontName='FreeSerif', fontSize=20, leading=24,
                           alignment=TA_CENTER, textColor=ACCENT)
S['statlab'] = ParagraphStyle('StatLab', fontName='FreeSerif', fontSize=8.5,
                              leading=11, alignment=TA_CENTER, textColor=TEXT_MUTED)
S['ref'] = ParagraphStyle('Ref', fontName='FreeSerif', fontSize=9.5, leading=12,
                         firstLineIndent=-18, leftIndent=18,
                         textColor=TEXT_PRIMARY, spaceAfter=2, alignment=TA_LEFT)


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(PAGE_BG)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    canvas.setFont('FreeSerif', 7.5)
    canvas.setFillColor(TEXT_MUTED)
    canvas.drawString(MARGIN, PAGE_H - 1.15 * cm, HEADER_TEXT)
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(1.2)
    canvas.line(MARGIN, PAGE_H - 1.35 * cm, PAGE_W - MARGIN, PAGE_H - 1.35 * cm)
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN, 1.25 * cm, PAGE_W - MARGIN, 1.25 * cm)
    canvas.setFont('FreeSerif', 7.5)
    canvas.setFillColor(TEXT_MUTED)
    canvas.drawString(MARGIN, 0.9 * cm, FOOTER_TEXT)
    canvas.drawRightString(PAGE_W - MARGIN, 0.9 * cm, str(doc.page))
    canvas.restoreState()


# ---------------------------------------------------------------- aides
def chapter(story, text):
    story.append(CondPageBreak(H1_THRESHOLD))
    story.append(Paragraph(f'<b>{text}</b>', S['h1']))
    story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                            spaceBefore=0, spaceAfter=12))


def para(story, text, style='body'):
    text = text.replace(' — ', '\u00A0— ')
    story.append(Paragraph(text, S[style]))


def bullets(story, items):
    for it in items:
        story.append(Paragraph(it.replace(' — ', '\u00A0— '),
                               S['bullet'], bulletText='•'))
    story.append(Spacer(1, 4))


TAB_NO = {'count': 0}


def data_table(story, header, rows, ratios, caption=None, aligns=None):
    TAB_NO['count'] += 1
    n = len(header)
    aligns = aligns or (['l'] + ['c'] * (n - 1))
    col_w = [r * AVAIL_W for r in ratios]
    assert abs(sum(col_w) - AVAIL_W) < 1.0
    data = [[Paragraph(f'<b>{h}</b>', S['th']) for h in header]]
    for row in rows:
        cells = []
        for i, c in enumerate(row):
            c = '–' if str(c) == '—' else str(c)
            cells.append(Paragraph(c, S['tdl'] if aligns[i] == 'l' else S['td']))
        data.append(cells)
    t = Table(data, colWidths=col_w, hAlign='CENTER', repeatRows=1)
    style = [
        ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]
    for r in range(1, len(data)):
        style.append(('BACKGROUND', (0, r), (-1, r),
                      TABLE_STRIPE if r % 2 == 0 else colors.white))
    t.setStyle(TableStyle(style))
    story.append(Spacer(1, 12))
    if caption:
        cap = Paragraph(f'Tableau {TAB_NO["count"]} — {caption}', S['caption'])
        story.append(KeepTogether([t, Spacer(1, 6), cap]))
    else:
        story.append(t)
    story.append(Spacer(1, 14))


def kpi_row(story, items):
    n = len(items)
    box_w = (AVAIL_W - (n - 1) * 10) / n
    cells = []
    for value, label in items:
        inner = Table(
            [[Paragraph(f'<b>{value}</b>', S['stat'])],
             [Paragraph(label, S['statlab'])]],
            colWidths=[box_w - 2])
        inner.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
            ('BOX', (0, 0), (-1, -1), 1, ACCENT),
            ('TOPPADDING', (0, 0), (0, 0), 9),
            ('BOTTOMPADDING', (0, 0), (0, 0), 2),
            ('TOPPADDING', (0, 1), (0, 1), 0),
            ('BOTTOMPADDING', (0, 1), (0, 1), 9),
            ('LEFTPADDING', (0, 0), (-1, -1), 4),
            ('RIGHTPADDING', (0, 0), (-1, -1), 4),
        ]))
        cells.append(inner)
    row = Table([cells], colWidths=[box_w] * n, hAlign='CENTER')
    row.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(Spacer(1, 6))
    story.append(row)
    story.append(Spacer(1, 14))


def fr(x, dec=2):
    """Format numérique à la française (virgule décimale)."""
    s = f'{x:.{dec}f}'
    return s.replace('.', ',')


# ---------------------------------------------------------------- donnees
jw = pd.read_csv(CSV_JW, encoding='utf-8-sig')
jours = jw['jours_go_cycle7']
tot_min, tot_med, tot_max = int(jours.min()), jours.median(), int(jours.max())
n_mvt = int((jw['faible_mouvement'].astype(str).str.strip().str.lower()
             == 'oui').sum())
n_tot = len(jw)
print(f"Cycle 7 : {n_tot} candidates ; fenêtres {tot_min}-{tot_max} j "
      f"(médiane {tot_med:.0f}) ; mouvement mesuré : {n_mvt}")

# ---------------------------------------------------------------- story
story = []

story.append(Paragraph('<b>En bref</b>', S['h1']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=0, spaceAfter=12))
kpi_row(story, [
    ('28', 'candidates Y inédites (bande W2 seule)'),
    ('2', 'époques NIRCam F444W par cible'),
    ('≈ 70 h', 'temps demandé (estimation pré-ETC)'),
    (str(n_mvt) + '/28', 'candidates avec indice de mouvement'),
])
para(story,
     "Cette ébauche décline en proposition d'observation le plan des candidates Y du "
     "rapport d'analyse du catalogue Backyard Worlds : Planet 9 (décembre 2026), dont "
     "elle reprend les cibles, le calendrier et la stratégie. Le programme demande du "
     "temps General Observer au cycle 7 du JWST — la prochaine échéance ouverte — pour "
     "confirmer, mesurer et typer les 28 sources détectées uniquement en bande W2 que "
     "le catalogue présente comme de potentielles naines Y. Le document est un "
     "brouillon de travail anonyme : la version définitive, en anglais, sera à adapter "
     "aux règles précises de l'appel attendu à l'été 2027.")
data_table(story, ['Rubrique', 'Détail'], [
    ['Titre du programme',
     "Astrométrie et spectroscopie des candidates naines Y du catalogue "
     "Backyard Worlds 2026 (titre de travail, en français)"],
    ['Type', "Programme General Observer (GO) — cycle 7 du JWST"],
    ['Catégorie scientifique', "Naines brunes et étoiles froides"],
    ['Instruments',
     "NIRCam — imagerie F444W, deux époques · NIRSpec — G395H/F290LP, "
     "R ≈ 2 700, fente fixe S1600A1 (2,87–5,14 µm)"],
    ['Cibles', "28 candidates Y inédites, détectées seulement en bande W2 "
               "(CatWISE2020)"],
    ['Temps demandé',
     "≈ 70 h au total : ≈ 35 h d'imagerie (56 époques) + ≈ 35 h de spectroscopie "
     "(14 cibles confirmées) — estimations à confirmer par l'ETC et l'APT"],
    ['Fenêtre d\u2019exécution',
     "1<sup>er</sup> juillet 2028 – 30 juin 2029 (période GO du cycle 7)"],
    ['Dépôt', "attendu vers fin septembre – octobre 2027 (analogie cycle 6 : "
              "30/09/2026)"],
    ['Anonymat', "brouillon conforme au double anonymat — aucune équipe nommée"],
], [0.22, 0.78],
   caption="Fiche synthétique du programme (toutes les dates de cycle sont des "
           "projections par analogie avec le calendrier du cycle 6 publié par le "
           "STScI).",
   aligns=['l', 'l'])

# ---------------------------------------------------------------- 1
chapter(story, '1. Résumé scientifique')
para(story,
     "Le catalogue de découvertes publié en 2026 par le projet de science citoyenne "
     "Backyard Worlds : Planet 9 contient 3 006 candidates naines L et T à mouvement "
     "propre confirmé, mais aussi 28 sources détectées uniquement dans la bande W2 de "
     "WISE/CatWISE2020 (4,6 µm), aux couleurs W1−W2 trop rouges pour des objets de "
     "champ — de potentielles naines Y, les corps les plus froids connus. Aucune de "
     "ces 28 sources n'est répertoriée : le recoupement avec l'UltraCoolSheet de "
     "référence et les cônes SIMBAD sur 48 cibles clés retourne zéro objet connu. "
     "Or seulement 7 d'entre elles montrent un faible indice de mouvement propre : "
     "les 21 autres pourraient aussi bien être des quasars ou des galaxies rouges. "
     "Nous demandons ≈ 70 heures au cycle 7 pour (i) acquérir deux époques d'imagerie "
     "NIRCam F444W sur chacune des 28 candidates — mesurant du même coup mouvement "
     "propre et parallaxe, et écartant les contaminants — puis (ii) spectroscopier "
     "avec NIRSpec G395H/F290LP les candidates confirmées, afin d'établir leur type "
     "spectral, leur température effective et leur place dans la séquence des naines "
     "Y. Si une fraction des candidates se confirme, l'échantillon de naines Y "
     "confirmées — quelques dizaines d'objets aujourd'hui — en serait "
     "significativement augmenté, avec des distances et des magnitudes absolues "
     "homogènes.")

# ---------------------------------------------------------------- 2
chapter(story, '2. Contexte et justification')
para(story,
     "Les naines Y marquent la frontière froide du diagramme de Hertzsprung-Russell : "
     "températures effectives de l'ordre de 250 à 600 K, atmosphères dominées par "
     "le méthane et la vapeur d'eau, elles sont à la fois les objets substellaires "
     "les plus froids et les plus proches analogues des exoplanètes géantes "
     "directement observables. Leur recensement reste clairsemé — quelques dizaines "
     "d'objets confirmés — car leur lumière émerge presque exclusivement au-delà de "
     "3 µm : c'est précisément là que WISE observe, et c'est pourquoi les naines Y "
     "détectables se signalent par des sources présentes en W2 mais absentes des "
     "bandes plus courtes. Le catalogue Backyard Worlds 2026 en livre 28 candidates, "
     "avec des limites de couleur W1−W2 toutes supérieures à 2,4 et jusqu'à plus de "
     "3,6 — la signature attendue de naines Y froides ou de naines T tardives "
     "obscures.")
para(story,
     "La démarche a fait ses preuves : les programmes du cycle 1 GO-2124 (spectroscopie "
     "NIRSpec G395H de 12 naines T tardives et Y) et 2302 (spectroscopie des naines Y "
     "les plus froides) ont démontré l'adéquation de ce réglage instrumental, et la "
     "photométrie HST uniforme de la population Y (Fontanive et al. 2026) a montré "
     "tout l'intérêt d'échantillons homogènes. Notre apport est double : un échantillon "
     "entièrement neuf — la science citoyenne a regardé là où les pipelines "
     "automatiques ne regardaient pas — et une stratégie astrométrie d'abord. Car "
     "l'expérience du croisement Gaia mené dans le rapport d'analyse est sans appel : "
     "pour les objets rouges et lointains, les distances photométriques dérivent "
     "systématiquement (rapport médian de 0,44 au-delà de 120 pc), et la solution "
     "robuste consiste à mesurer directement mouvement propre et parallaxe — ce que "
     "deux époques NIRCam espacées font en une seule composante de programme, avec "
     "une précision astrométrique hors de portée du sol pour des sources de W2 ≈ 16 "
     "à 17.")

# ---------------------------------------------------------------- 3
chapter(story, '3. Objectifs')
bullets(story, [
    "<b>O1 — Identifier sans ambiguïté.</b> Distinguer les naines Y candidates des "
    "contaminants (quasars, galaxies rouges) par mouvement propre significatif et "
    "parallaxe mesurable sur deux époques F444W.",
    "<b>O2 — Typer et caractériser.</b> Établir par NIRSpec G395H/F290LP (R ≈ 2 700 ; "
    "2,87–5,14 µm) le type spectral des candidates confirmées — bandes H<sub>2</sub>O, "
    "CH<sub>4</sub>, CO — et contraindre leur température effective.",
    "<b>O3 — Ancrer la séquence.</b> Combiner parallaxes et photométrie pour placer "
    "chaque naine confirmée dans un diagramme magnitude absolue-couleur, complétant "
    "les séquences HST et JWST existantes avec des objets inédits.",
])

# ---------------------------------------------------------------- 4
chapter(story, '4. Cibles et sélection')
para(story,
     f"Les 28 candidates proviennent exclusivement du catalogue Backyard Worlds 2026 "
     f"(table W2-only) ; elles sont classées par le score composite du plan "
     f"d'observation (brillance W2, couleur limite, indice de mouvement, accessibilité "
     f"du télescope). {n_mvt} candidates portent un indice de mouvement propre — toutes "
     f"de faible significativité, qui demandent confirmation — et {n_tot - n_mvt} n'en "
     f"ont aucune mesure : l'imagerie à deux époques est donc le préalable obligatoire "
     f"à toute spectroscopie. Aucune n'est connue de l'UltraCoolSheet ni de SIMBAD "
     f"(cônes de 8 secondes d'arc) : le risque de duplication avec des programmes "
     f"existants est minimal, sous réserve de l'écran officiel MAST à exécuter lors de "
     f"la préparation. Le tableau 2 détaille les huit premières ; la liste complète des "
     f"28, avec fenêtres de visibilité, est livrée dans "
     f"<i>byw_y_jwst_cycle7_plan.csv</i>.")
c_rows = []
for _, r in jw.head(8).iterrows():
    prem = str(r['fenetres_go_cycle7']).split(' ; ')[0]
    prem = prem.split(' (')[0]
    col = str(r['couleur_W1_W2_limite_mag']).replace('.', ',')
    c_rows.append([
        str(int(r['rang'])),
        str(r['nom_catwise']),
        fr(r['W2_mag']),
        col,
        'oui' if str(r['faible_mouvement']).strip().lower() == 'oui' else 'non',
        f"{int(r['jours_go_cycle7'])} j",
        prem,
    ])
data_table(story,
           ['N°', 'Désignation CatWISE', 'W2', 'W1−W2', 'Mvt mesuré',
            'Jours C7', 'Première fenêtre GO'],
           c_rows, [0.05, 0.235, 0.085, 0.115, 0.095, 0.085, 0.335],
           caption="Huit premières candidates du classement et leur première fenêtre "
                   "de visibilité dans la période GO du cycle 7 (élongation solaire "
                   "85°–135°).",
           aligns=['c', 'l', 'c', 'c', 'c', 'c', 'c'])

# ---------------------------------------------------------------- 5
chapter(story, '5. Plan d\u2019observation et budget de temps')
para(story,
     "Le programme se déroule en deux composantes séquentielles. La composante "
     "d'imagerie couvre les 28 candidates : chaque cible reçoit deux époques NIRCam "
     "en bande F444W, espacées d'au moins 90 jours — idéalement de 6 à 12 mois — de "
     "sorte que mouvement propre et parallaxe se séparent proprement le long de "
     "l'écliptique ; la pose est courte (les sources à W2 ≈ 16–17 donnent un rapport "
     "signal-bruit très élevé en quelques minutes à 4,4 µm), l'essentiel du coût "
     "d'une visite étant l'acquisition de guide et le pointage. La composante "
     "spectroscopique suit les résultats : chaque candidate confirmée par son "
     "mouvement reçoit un spectre NIRSpec G395H/F290LP en fente fixe S1600A1, le "
     "réglage déjà éprouvé sur les naines Y les plus froides. Tous les chiffrages "
     "ci-dessous sont des estimations de travail, à consolider avec l'Exposure Time "
     "Calculator et l'APT lors de la préparation.")
data_table(story,
           ['Composante', 'Configuration', 'Cibles', 'Temps unitaire', 'Total'],
           [
               ['A — Imagerie astrométrique',
                'NIRCam F444W, 2 époques espacées ≥ 90 j', '28',
                '≈ 0,6 h par époque', '≈ 34 h'],
               ['B — Spectroscopie',
                'NIRSpec G395H/F290LP, fente S1600A1', '≤ 14 confirmées',
                '≈ 2,5 h (2 h sur source)', '≈ 35 h'],
               ['<b>Total</b>', '—', '28 + confirmées', '—', '<b>≈ 70 h</b>'],
           ],
           [0.20, 0.30, 0.13, 0.20, 0.17],
           caption="Budget de temps indicatif (pré-ETC). L'hypothèse de travail — une "
                   "confirmation pour deux candidates — sera ajustée après la "
                   "composante A ; le temps non consommé est rendu à l'observatoire.",
           aligns=['l', 'l', 'c', 'c', 'c'])
para(story,
     "Deux garde-fous structurants. D'abord, l'ordre astrométrie-spectroscopie "
     "protège le temps télescope : aucune heure de NIRSpec n'est engagée avant que "
     "le mouvement propre n'ait écarté les contaminants — l'échec d'une cible ne "
     "coûte que deux visites d'imagerie. Ensuite, la composante A est échelonnable : "
     "les fenêtres de visibilité s'étalent sur toute l'année GO, ce qui lisse la "
     "charge et laisse une marge de replanification si une époque est manquée. Pour "
     "les trois premières candidates du classement, porteuses d'un indice de "
     "mouvement, une demande de temps discrétionnaire du directeur (DDT, une "
     "quinzaine d'heures au plus) sur les fenêtres 2027 pourrait devancer le cycle 7 "
     "— le plan correspondant figure dans la même feuille de calcul.")

# ---------------------------------------------------------------- 6
chapter(story, '6. Calendrier et contraintes de cycle')
para(story,
     "Le JWST observe entre 85° et 135° d'élongation solaire : chaque cible dispose "
     "de deux fenêtres annuelles, d'environ 100 jours cumulés près du plan "
     "écliptique jusqu'à une visibilité quasi continue aux pôles écliptiques. Le "
     "calcul des fenêtres sur la période GO du cycle 7 (1<sup>er</sup> juillet 2028 – "
     "30 juin 2029) confirme que les 28 candidates sont toutes observables : elles "
     f"cumulent de {tot_min} à {tot_max} jours ouverts dans l'année (médiane "
     f"{tot_med:.0f}), dont 239 jours pour CWISE J165935.77+753821.4 à 80° de "
     "latitude écliptique et une visibilité continue pour CWISE "
     "J181011.19+654319.0, à 88,7°. Les époques d'imagerie seront posées dans deux "
     "fenêtres successives quand la cible en a deux (espacement naturel d'au moins "
     "trois mois), ou espacées de 6 à 12 mois au sein de la grande fenêtre des cibles "
     "polaires.")
data_table(story, ['Étape', 'Date attendue (analogie cycle 6)'], [
    ['Publication de l\u2019appel Cycle 7', 'vers juillet 2027 (cycle 6 : 20/07/2026)'],
    ['Clôture des dépôts', 'vers fin septembre / début octobre 2027 (cycle 6 : 30/09/2026)'],
    ['Comité d\u2019allocation (TAR)', 'début février 2028 (cycle 6 : 01–11/02/2027)'],
    ['Annonce des programmes retenus', 'fin mars 2028 (cycle 6 : mi-fin mars 2027)'],
    ['Période d\u2019observations GO', '1<sup>er</sup> juillet 2028 – 30 juin 2029'],
    ['Voie rapide alternative', 'DDT 2027 (≤ ~15 h, à tout moment) pour les 3 premières cibles'],
], [0.34, 0.66],
   caption="Calendrier projeté du cycle 7 par transposition du calendrier du cycle 6 "
           "publié par le STScI ; les dates officielles seront fixées par l'appel.",
   aligns=['l', 'l'])

# ---------------------------------------------------------------- 7
chapter(story, '7. Risques, duplication et exigences')
bullets(story, [
    "<b>Contamination (risque principal).</b> 21 candidates sur 28 n'ont aucune "
    "mesure de mouvement propre : des quasars ou des galaxies rouges peuvent imiter "
    "une source W2-only. Atténuation : l'imagerie à deux époques précède toute "
    "spectroscopie ; une candidate non confirmée n'aura consommé que ≈ 1,2 h.",
    "<b>Duplication.</b> Les 28 candidates sont inédites (0/28 dans l'UltraCoolSheet ; "
    "0/48 dans les cônes SIMBAD) et les programmes GO-2124 et 2302 ciblaient d'autres "
    "objets. L'écran de duplication officiel MAST sera exécuté lors de la préparation, "
    "et les programmes retenus du cycle 6 (annoncés fin mars 2027) seront passés en "
    "revue pour écarter tout chevauchement avec des naines Y déjà observées.",
    "<b>Astrométrie fine.</b> Les sources W2-only n'ont pas de contrepartie optique : "
    "les centroïdes F444W (résolution ≈ 0,14 seconde d'arc) serviront de référence "
    "absolue ; les visées exigent un horodatage précis mais aucune exigence "
    "instrumentale exotique.",
    "<b>Planification.</b> Deux époques par cible contraignent l'ordonnancement : "
    "chaque cible a besoin de deux fenêtres (ou d'une fenêtre longue) ; toutes les "
    "configurations ouvertes de l'année GO le permettent. Une époque manquée bascule "
    "sur la fenêtre suivante sans perte scientifique majeure.",
])

# ---------------------------------------------------------------- 8
chapter(story, '8. Données, anonymat et communauté')
para(story,
     "Les données brutes et réduites rejoindront l'archive MAST selon la règle "
     "usuelle de douze mois de droits exclusifs ; les produits finaux — table "
     "astrométrique (positions, mouvements propres, parallaxes), spectres réduits et "
     "types spectraux — seront publiés avec le dépôt. Le brouillon est d'ores et déjà "
     "conforme au double anonymat : aucune équipe, institution ou personne n'y est "
     "nommée, et l'argumentaire ne repose que sur des données publiques et "
     "reproductibles. Le cas échéant, la version soumise devra simplement conserver "
     "cette neutralité. Enfin, l'origine citoyenne des cibles mérite un traitement "
     "explicite : comme le catalogue source crédite 61 bénévoles parmi ses 76 "
     "co-auteurs, la reconnaissance des découvreurs volontaires de Backyard Worlds "
     "sera intégrée au produit final — une dimension qui distingue ce programme et "
     "en fait un exemple direct de la valeur scientifique des relevés participatifs.")

# ---------------------------------------------------------------- 9
chapter(story, '9. Prochaines étapes')
bullets(story, [
    "Traduire l'argumentaire en anglais — langue de dépôt — et l'ajuster aux règles "
    "financières et de catégorie de l'appel Cycle 7 dès sa publication (attendu vers "
    "juillet 2027).",
    "Exécuter l'Exposure Time Calculator pour chaque cible : rapport signal-bruit "
    "astrométrique F444W et spectres G395H par élément de résolution, afin "
    "d'consolider les ≈ 70 h demandées.",
    "Passer l'écran de duplication MAST et passer en revue les programmes du cycle 6 "
    "retenus (annoncés fin mars 2027).",
    "Construire le squelette APT : liste de cibles, modes, motifs de dither, "
    "contraintes à deux époques par cible et groupes de visites alignés sur les "
    "fenêtres calculées.",
    "Consolider d'ici 2027 les mouvements propres au sol à partir des empilements "
    "multi-époques UNWISE/NEOWISE, pour affiner la liste avant dépôt.",
    "Décider, pour les trois premières cibles, d'une éventuelle demande DDT 2027 — "
    "fenêtres 2027 déjà calculées dans la feuille du plan.",
])

# ---------------------------------------------------------------- Références
chapter(story, 'Références')
refs = [
    "Schneider, A. C., et al. (dont The Backyard Worlds : Planet 9 Collaboration), "
    "2026, « Three Thousand Motion-Confirmed L and T Dwarf Candidates from the "
    "Backyard Worlds : Planet 9 Citizen Science Project », <i>Astronomical Journal</i> "
    "(accepté), arXiv:2604.01323 — catalogue source et table W2-only des 28 "
    "candidates Y.",
    "Faherty, J. K., et al., 2024, « Methane emission from a cool brown dwarf », "
    "<i>Nature</i> — programme JWST GO-2124 (cycle 1) : spectroscopie NIRSpec G395H "
    "de 12 naines T tardives et Y, précédent direct de la composante B.",
    "Luhman, K. L., 2024, <i>Astronomical Journal</i>, 167 — programme JWST 2302 "
    "(PI M. Cushing), spectroscopie des naines Y les plus froides.",
    "Fontanive, C., et al., 2026, « The Y Dwarf Population with HST — III. "
    "Near-Infrared Photometry », arXiv:2602.09160 — photométrie HST uniforme de 21 "
    "naines Y, référence pour l'objectif O3.",
    "Marocco, F., et al., 2021, « The CatWISE2020 Catalog », <i>Astrophysical Journal "
    "Supplement Series</i> — photométrie W1/W2 et désignations des cibles.",
    "STScI, 2026, « STScI Announces the Timeline for the JWST Cycle 6 Call for "
    "Proposals » et « Calls for Proposals and Policy » (stsci.edu) ; JDox « JWST "
    "Cycle 5 Director's Discretionary (DD) Time Proposals » — calendrier transposé au "
    "cycle 7, règles DDT (≤ ~15 h), élongation solaire observable 85°–135°.",
    "NASA, 2026, « NASA Volunteers Double Known Population of Brown Dwarfs », "
    "communiqué — 200 000 volontaires, 16 ans de données WISE/NEOWISE.",
    "Meisner, A. M., et al., 2024, « Cool Neighbors : Combining Artificial "
    "Intelligence and Citizen Science to Find Brown Dwarfs », <i>Citizen Science : "
    "Theory and Practice</i>, DOI 10.5334/cstp.737.",
]
for r in refs:
    story.append(Paragraph(r.replace(' — ', '\u00A0— '), S['ref']))

# ---------------------------------------------------------------- build corps
doc = SimpleDocTemplate(
    OUT_BODY, pagesize=A4,
    leftMargin=MARGIN, rightMargin=MARGIN,
    topMargin=MARGIN + 0.35 * cm, bottomMargin=MARGIN,
    title="Ébauche de proposition JWST GO Cycle 7 — candidates naines Y de "
          "Backyard Worlds",
    author='Z.ai', creator='Z.ai',
    subject="Astrométrie et spectroscopie des 28 candidates naines Y (catalogue "
            "Schneider et al. 2026)")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK corps :', OUT_BODY)

# ---------------------------------------------------------------- fusion
A4_W, A4_H = 595.28, 841.89


def normalize(page):
    box = page.mediabox
    w, h = float(box.width), float(box.height)
    if abs(w - A4_W) > 0.1 or abs(h - A4_H) > 0.1:
        page.scale_to(A4_W, A4_H)
    return page


writer = PdfWriter()
writer.add_page(normalize(PdfReader(COVER).pages[0]))
for p in PdfReader(OUT_BODY).pages:
    writer.add_page(normalize(p))
writer.add_metadata({
    '/Title': "Ébauche de proposition JWST GO Cycle 7 — candidates naines Y de "
              "Backyard Worlds",
    '/Author': 'Z.ai',
    '/Creator': 'Z.ai',
    '/Subject': "Astrométrie et spectroscopie NIRCam/NIRSpec des 28 candidates Y "
                "du catalogue Backyard Worlds 2026",
})
with open(OUT, 'wb') as f:
    writer.write(f)
r = PdfReader(OUT)
print('OK :', OUT, '|', len(r.pages), 'pages')
