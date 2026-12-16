"""Ébauche de proposition JWST GO Cycle 7 — corps ReportLab + fusion couverture.

Dérivé du générateur du rapport principal (mêmes polices, palette Template 07,
aides de mise en page), sans sommaire : SimpleDocTemplate + build.
Sortie : download/proposition_jwst_cycle7_brouillon.pdf
"""
import json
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
ROOT = '/home/z/my-project'
liste17 = pd.read_csv(f'{ROOT}/download/donnees/byw_cycle7_liste_tour17.csv',
                      encoding='utf-8-sig')
jours = jw['jours_go_cycle7']
tot_min, tot_med, tot_max = int(jours.min()), jours.median(), int(jours.max())
n_conf = int(jw['mouvement_confirme'].sum())
n_faible = len(jw) - n_conf
assert (n_conf, n_faible) == (21, 7), (n_conf, n_faible)
N_A17 = len(liste17)
assert N_A17 == 21, N_A17
H_SPEC, H_IMG, H_MIRI = 2.5, 0.6, 1.2
bA = N_A17 * H_SPEC + N_A17 * H_IMG
bB = n_faible * 4 * H_IMG
bC = 3 * H_SPEC
bCONT = H_SPEC
bD = 3 * H_MIRI
TOT17 = bA + bB + bC + bCONT
assert abs(TOT17 - 91.9) < 0.05, TOT17
assert 50.0 < TOT17 <= 130.0          # catégorie Medium, barème Cycle 6 (JDox 20/07/2026)
print(f"Cycle 7 (tour 17) : {len(jw)} candidates ; fenêtres {tot_min}-{tot_max} j "
      f"(médiane {tot_med:.0f}) ; voie A : {N_A17} de {n_conf} ; "
      f"budget A(snapshots)+B(4 époques)+C+contingence = {TOT17:.1f} h "
      f"(+MIRI {bD:.1f} h = {TOT17 + bD:.1f} h) — catégorie Medium > 50–≤ 130 h")

# ---------------------------------------------------------------- story
story = []

story.append(Paragraph('<b>En bref</b>', S['h1']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=0, spaceAfter=12))
kpi_row(story, [
    ('28', 'candidates Y W2-only (24 sans spectre public)'),
    ('21 / 7', 'spectroscopie directe (voie A) / imagerie d’abord (B)'),
    ('91,9 h', 'temps demandé (catégorie Medium, > 50–≤ 130 h)'),
    ('4 époques', 'phasées sur le facteur de parallaxe (voie B)'),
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
     "NIRSpec — G395H/F290LP, R ≈ 2 700, fente fixe S200A1 (2,87–5,14 µm — comme GO-2124) "
     "· NIRCam — imagerie F444W (snapshots d’acquisition + quatre époques "
     "phasées parallaxe) · option MIRI F770W "
     "hors demande"],
    ['Cibles', "28 candidates Y détectées uniquement en bande W2 "
               "(CatWISE2020) : 21 à mouvement confirmé (≥ 3σ) forment la "
               "voie A (spectroscopie NIRSpec directe), 7 à mouvement faible "
               "(< 3σ) la voie B (imagerie d'abord) ; 24 n'ont aucun spectre "
               "public, 3 portent déjà un spectre SPHEREx basse résolution "
               "(Cepeda-Arroita & Rebolo 2026)"],
    ['Temps demandé',
     "91,9 h : A ≈ 65,1 h (21 spectres NIRSpec + 21 snapshots d'acquisition "
     "NIRCam F444W) + B ≈ 16,8 h (7 × 4 époques NIRCam phasées sur le facteur "
     "de la parallaxe) + C ≈ 7,5 h (suivi NIRSpec de 3 cibles B confirmées, "
     "positions connues des époques B) + 2,5 h de contingence (une revisite) ; "
     "catégorie Medium du cycle 6 : > 50–≤ 130 h, accès exclusif de 12 mois "
     "par défaut, 5 pages (JDox « JWST General Observer (GO) Proposals », "
     "publié le 20/07/2026, consulté le 16/12/2026) ; "
     "l'option D ≈ 3,6 h (MIRI ; total 95,5 h) n'est pas chiffrée dans la "
     "demande — estimations à confirmer par l'ETC et l'APT"],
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
     "Croisées avec la Table 1 du catalogue, ces 28 sources s'avèrent toutes porteuses "
     "d'un mouvement propre mesuré (150 à 1 202 mas/an) : 21 atteignent la "
     "confirmation (≥ 3σ) — une significativité qui exclut quasars et galaxies rouges, "
     "extragalactiques et donc immobiles — tandis que 7 restent de faible "
     "significativité (< 3σ). Nous demandons 91,9 heures au cycle 7 pour (i) "
     "spectroscopier les 21 candidates confirmées — classement du modèle de "
     "couleur recalibré sur l'étalon-or externe, la seule exclusion "
     "documentée étant spectroscopique (J010951 : T8 au spectre SPHEREx, "
     "voie B) — chacune précédée "
     "d'un snapshot d'acquisition NIRCam F444W puis suivie d'un spectre NIRSpec "
     "G395H/F290LP — type spectral, température effective, place dans la séquence "
     "des naines Y —, (ii) acquérir quatre époques d'imagerie NIRCam F444W sur les 7 "
     "candidates à mouvement faible, mesurant le mouvement propre — la position "
     "CatWISE 2015,40 de la découverte servant d'époque d'ancre (base de 12,6 "
     "ans) — et écartant les résiduels de contamination, puis (iii) spectroscopier "
     "celles d'entre elles que l'imagerie confirmera. Si une fraction des "
     "candidates se confirme, l'échantillon de naines Y confirmées — quelques "
     "dizaines d'objets aujourd'hui — en serait significativement augmenté, avec "
     "des spectres homogènes directement comparables aux séquences JWST "
     "existantes.")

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
     "automatiques ne regardaient pas — et une stratégie différenciée fondée sur les "
     "mouvements propres déjà mesurés dans la Table 1 source : la significativité "
     "≥ 3σ de 21 candidates écarte d'emblée les contaminants extragalactiques et ouvre "
     "la spectroscopie directe, tandis que les 7 autres conservent le préalable "
     "astrométrique — quatre époques NIRCam phasées sur le facteur de parallaxe "
     "qui mesurent le mouvement propre en "
     "s’appuyant sur l’époque d’ancrage CatWISE (2015,40 ; base de 12,6 ans), "
     "une précision hors de portée du sol pour des sources de W2 ≈ 16 à 17. Le "
     "croisement Gaia DR4 du rapport d'analyse rappelle au passage que les "
     "distances photométriques dérivent au-delà de ~120 pc (rapport médian de "
     "0,50, cassure dominée par la sélection) : pour les candidates de la voie "
     "B, les quatre époques phasées donnent une incertitude de parallaxe de "
     "≈ 8 mas — 10 mesures pour 5 paramètres ajustés, 5 degrés de liberté — "
     "soit une parallaxe à 4-12σ pour toute naine Y à 10-30 pc, qui fixera "
     "magnitude absolue et température.")
para(story,
     "Un modèle de rendement transparent chiffre en outre l'attente — et ses "
     "limites. Sur les 28 candidates W2-only, le modèle du 7ᵉ tour (sigmoïde "
     "sur les limites de couleur W1−W2 ; fichier <i>byw_y_rendement_modele.csv</i>) "
     "comptait <b>13 naines Y probables</b> pour un rendement « plancher » de "
     "<b>18 [12-23]</b>. Le 11ᵉ tour recalibre ce sigmoïde par maximum de "
     "vraisemblance sur l'étalon-or externe de Cepeda-Arroita & Rebolo 2026 "
     "(22 naines Y confirmées en littérature contre 534 T5-T9.5 de la même "
     "sélection, couleurs CatWISE mesurées — données DOI "
     "10.5281/zenodo.24527431) : le centre passe de 2,9 à <b>4,07 "
     "[3,95-4,25]</b>, et le rendement honnête devient <b>2 [0-6] à la limite "
     "stricte, 6 [2-11] pour un excès W1 réaliste de +0,4 mag (jusqu'à 12 à "
     "+0,8), sans exclure 0</b> — l'ancien « plancher 18 » est retiré : ce "
     "n'était pas un plancher. Le 12ᵉ tour publie la calibration complète "
     "(diagramme de fiabilité et validation croisée 5-folds : AUC hors "
     "échantillon 0,916, pas de surajustement à 2 paramètres pour 556 objets) "
     "et régénère le fichier par candidate, qui portait encore les valeurs "
     "périmées du 9ᵉ tour (dérive de version corrigée). La demande n'en est "
     "pas affaiblie pour autant : ces sources "
     "sont les plus rouges et les plus rapides jamais criblées (W1 non "
     "détecté à ~19,8, mouvements jusqu'à 1 202 mas/an) ; P(Y) ne dépasse "
     "50 % qu'au-delà de W1−W2 ≈ 4,1, plus rouge que toutes les limites du "
     "fichier — d'où le cadrage en intervalle et une liste classée par le "
     "même modèle — dont la contamination estimée par les auteurs du spectre "
     "étalon (~6 vraies Y attendues sur 15 typées Y par leur fit basse "
     "résolution) est intégrée. Chaque spectre tranche ; aucun nombre n'est "
     "promis.")

# ---------------------------------------------------------------- 3
chapter(story, '3. Objectifs')
bullets(story, [
    "<b>O1 — Écarter les contaminants.</b> Distinguer naines Y et imitateurs : les "
    "21 candidates à mouvement confirmé (≥ 3σ) sont d'ores et déjà affranchies du "
    "risque extragalactique — notre recalcul avec la formule quadratique de "
    "l'article (3,0 à 12,6σ) confirme le drapeau du catalogue pour chacune ; pour "
    "les 7 à mouvement faible (< 3σ), quatre époques NIRCam F444W mesurent le "
    "mouvement propre avant toute spectroscopie.",
    "<b>O2 — Typer et caractériser.</b> Établir par NIRSpec G395H/F290LP (R ≈ 2 700 ; "
    "2,87–5,14 µm) le type spectral des candidates — bandes H<sub>2</sub>O, "
    "CH<sub>4</sub>, CO — et contraindre leur température effective, en visant un "
    "rapport signal-bruit d'environ 100 par élément de résolution.",
    "<b>O3 — Ancrer la séquence.</b> Placer chaque naine confirmée dans un diagramme "
    "magnitude absolue-couleur, avec les facteurs de parallaxe NIRCam (ancre "
    "CatWISE 2015,40 + quatre époques F444W phasées parallaxe, σ<sub>π</sub> ≈ "
    "8 mas) pour les "
    "candidates confirmées de la voie B, complétant les séquences HST et JWST "
    "existantes avec des objets sans spectre R ≈ 2 700 public.",
])

# ---------------------------------------------------------------- 4
chapter(story, '4. Cibles et sélection')
para(story,
     f"Les 28 candidates proviennent exclusivement du catalogue Backyard Worlds 2026 "
     f"(table W2-only) ; elles sont classées par le score composite corrigé du plan "
     f"d'observation — par voie : la rougeur W1−W2 et la brillance W2 pondèrent les "
     f"deux files, la significativité du mouvement propre départage la voie A "
     f"(0,45 / 0,30 / 0,25), l'amplitude du mouvement la voie B (0,40 / 0,30 / 0,30). "
     f"Toutes figurent dans la Table 1 avec un mouvement propre "
     f"mesuré (150 à 1 202 mas/an) : {n_conf} — dont la 2ᵉ source la plus rapide du "
     f"catalogue, CWISE J205435.40+582143.6 (1 202 mas/an, 12,6σ unifiés) — sont à mouvement "
     f"confirmé (sans la note « < 3σ » dans la Table 1 — voie A) et {n_faible} de "
     f"faible significativité (note 2, < 3σ — voie "
     f"B) : pour ces dernières seules, l'imagerie à quatre époques précède toute "
     f"spectroscopie. Aucune n'est connue de l'UltraCoolSheet ni de SIMBAD "
     f"(cônes de 8 secondes d'arc) : le risque de duplication avec des programmes "
     f"existants est minimal, et l'écran MAST — repassé en tenant compte des "
     f"mouvements propres, les positions CatWISE2020 datant de mai 2015 — ne trouve "
     f"aucune observation JWST pointée (les visées HST fortuites proches de cinq "
     f"candidates sont sans rapport avec nos sources). Le tableau 2 détaille les "
     f"huit premières, "
     f"toutes sur la voie A ; la liste complète des 28, avec mouvements propres, "
     f"significativités et fenêtres de visibilité, est livrée dans "
     f"<i>byw_y_jwst_cycle7_plan.csv</i>.")

c_rows = []
jw_sel = jw.merge(liste17[['nom_catwise', 'rang_PY']],
                        on='nom_catwise', how='inner')
jw_sel = jw_sel.sort_values('rang_PY')
for _, r in jw_sel.head(8).iterrows():
    prem = str(r['fenetres_go_cycle7']).split(' ; ')[0]
    prem = prem.split(' (')[0]
    col = str(r['couleur_W1_W2_limite_mag']).replace('.', ',')
    c_rows.append([
        str(int(r['rang_PY'])),
        str(r['nom_catwise']),
        fr(r['W2_mag']),
        col,
        f"{r['pm_total_mas_an']:.0f}",
        f"{r['pm_signif_sigma']:.1f}",
        'A' if bool(r['mouvement_confirme']) else 'B',
        f"{int(r['jours_go_cycle7'])} j",
        prem,
    ])
data_table(story,
           ['N°', 'Désignation CatWISE', 'W2', 'W1−W2', 'µ (mas/an)', 'σ',
            'Voie', 'Jours C7', 'Première fenêtre GO'],
           c_rows, [0.05, 0.225, 0.085, 0.10, 0.10, 0.06, 0.06, 0.08, 0.24],
           caption="Huit premières candidates du classement (toutes à mouvement "
                   "confirmé — voie A) et leur première fenêtre de visibilité dans "
                   "la période GO du cycle 7 (élongation solaire 85°–135°). "
                   "Mouvements propres et significativités : Table 1 de Schneider "
                   "et al. 2026. La n° 19 (J162509) porte déjà un spectre SPHEREx "
                   "basse résolution (Y0 ; Cepeda-Arroita & Rebolo 2026) — conservée "
                   "au plan pour la résolution R ≈ 2 700 nécessaire au typage.",
           aligns=['c', 'l', 'c', 'c', 'c', 'c', 'c', 'c', 'c'])

# ---------------------------------------------------------------- 5
chapter(story, '5. Plan d\u2019observation et budget de temps')
para(story,
     "Le programme suit deux voies parallèles, ordonnées par la significativité des "
     "mouvements propres déjà mesurés et classées par le modèle de couleur "
     "recalibré. <b>Voie A — spectroscopie référencée par snapshot</b> : les 21 "
     "candidates confirmées (224 à 1 202 mas/an) "
     "reçoivent chacune un snapshot d'acquisition NIRCam F444W puis, à quelques "
     "semaines, un spectre NIRSpec G395H/F290LP en fente fixe S200A1 — la fente "
     "du précédent GO-2124, la fente large S1600A1 étant réservée aux sources "
     "brillantes et aux séries temporelles — le réglage éprouvé sur "
     "les naines Y les plus froides ; deux heures sur source (visite de ≈ 2,5 h) "
     "délivrent un rapport signal-bruit d'environ 100 par élément de "
     "résolution sur le continuum à 4,0 µm d'après le modèle photonique du "
     "dossier de préparation, cohérent avec le repère de sensibilité JDox "
     "publié (budget de bruit par cible livré) ; dans la bande CH₄ à "
     "3,3 µm — celle qui type —, les 123 spectres SPHEREx recoupés mesurent "
     "un flux de 7 à 11 % du continuum : le S/N par élément y tombe à "
     "≈ 7-11, soit une détection de profondeur combinée ≈ 10-30σ par visite "
     "de 2 h — le chiffre qu'un referee demandera (17ᵉ tour, "
     "<i>byw_spherex_couleur_type.csv</i>). "
     "<b>Voie B — astrométrie d'abord</b> : les 7 candidates à mouvement faible "
     "(< 3σ, 150 à 382 mas/an) reçoivent quatre époques NIRCam en bande F444W, "
     "<i>phasées sur le facteur de parallaxe</i> — les dates sont optimisées par "
     "cible (recherche exhaustive sur la grille de visibilité, "
     "tour12_parallax_epochs.py) et donnent σ<sub>π</sub> ≈ 8 mas (10 mesures, "
     "5 paramètres, 5 degrés de liberté), une parallaxe ferme pour toute naine "
     "Y à ~30 pc ; la position CatWISE 2015,40 servant "
     "d'ancre ; la pose "
     "est courte (les sources à W2 ≈ 16–17 donnent un S/N très élevé en quelques "
     "minutes à 4,4 µm), l'essentiel du coût d'une visite étant l'acquisition de "
     "guide et le pointage. <b>Voie C — suivi</b> : trois des candidates de la voie B que "
     "l'imagerie confirmera rejoignent la file NIRSpec (leurs positions sont "
     "alors connues des époques d'imagerie — pas de snapshot nécessaire). Tous les chiffrages sont des "
     "estimations de travail, à consolider avec l'Exposure Time Calculator et l'APT "
     "lors de la préparation.")
para(story,
     "<b>Acquisition des cibles — le problème W2-only et sa solution.</b> Les 28 "
     "sources n'ont aucune contrepartie optique ou proche infrarouge : "
     "l'acquisition WATA standard de NIRSpec, menée dans les filtres F110W/F140X, "
     "ne les voit pas, et les positions prédites depuis CatWISE 2015,40 et les "
     "mouvements propres portent une incertitude de 0,6 à 1,8 pouce aux époques "
     "2028-2029 (erreur de PM × 13 ans + centroïde) — face à une fente de 0,2 "
     "pouce. Le programme acquiert donc chaque cible spectroscopique par "
     "<b>pointage aveugle référencé</b> : (i) un snapshot NIRCam F444W de 0,6 h "
     "mesure la position réelle de la cible à l'époque d'observation (S/N ≈ 300 "
     "en ~76 s) sur les étoiles de référence Gaia DR4 — la requête d'archive "
     "confirme ≥ 10 références plus brillantes que G = 21,5 dans chaque champ "
     "(médiane 32 ; distorsion résolue par TweakReg) ; (ii) la visite NIRSpec "
     "pointe la position mesurée, propagée sur les quelques semaines jusqu'à la "
     "spectroscopie. Le budget d'erreur résiduel — 67 mas de pointage aveugle "
     "téléscope (Sohn 2026, JWST-STScI-009458) en quadrature avec ~40 mas de "
     "rappel de champ et ~10 mas de propagation de PM — donne ≈ 80 mas "
     "radiaux, soit ≥ 93 % de probabilité de placer la cible dans la fente par "
     "visite ; une revisite de contingence (2,5 h) est budgétée. La première "
     "pose scientifique sert de vérification (flux au niveau attendu). En "
     "alternative à tester dans l'ETC officiel, le WATA avec filtre CLEAR a "
     "réussi sur WISE 0855, la naine la plus rouge connue (Luhman et al. 2024) : "
     "nos cibles sont 2 à 3 magnitudes plus faibles, la base snapshot est "
     "conservée.")
data_table(story,
           ['Composante', 'Configuration', 'Cibles', 'Temps unitaire', 'Total'],
           [
               ['A — Spectroscopie',
                'NIRSpec G395H/F290LP, fente S200A1', '21 (PM ≥ 3σ)',
                '≈ 2,5 h (2 h sur source)', '≈ 52,5 h'],
               ['A’ — Snapshots d’acquisition',
                'NIRCam F444W, position référencée', '21 (mêmes cibles)',
                '≈ 0,6 h', '≈ 12,6 h'],
               ['B — Imagerie astrométrique',
                'NIRCam F444W, 4 époques phasées parallaxe', '7 (PM < 3σ)',
                '≈ 0,6 h par époque', '≈ 16,8 h'],
               ['C — Suivi spectroscopique',
                'NIRSpec G395H/F290LP des cibles B confirmées', '3 (positions connues)',
                '≈ 2,5 h', '≈ 7,5 h'],
               ['Contingence',
                'une revisite (échec de placement de fente)', '1', '≈ 2,5 h', '≈ 2,5 h'],
               ['D — Option MIRI (les plus rouges)',
                'MIRI F770W, W1−W2 > 3,5', '3 (option, non chiffrée)',
                '≈ 1,2 h', '≈ 3,6 h'],
               ['<b>Total A+A’+B+C+cont.</b>', '—', '21 + 7 + 3 + 1', '—', '<b>≈ 91,9 h</b>'],
           ],
           [0.20, 0.30, 0.13, 0.20, 0.17],
           caption="Budget de temps indicatif (pré-ETC), 17ᵉ tour : voie A rétablie "
                   "à 21 cibles confirmées — le resserrement à 15 du 12ᵉ tour "
                   "reposait sur la limite Medium de 75 h, périmée ; le barème "
                   "du cycle 6 (JDox, publié par le STScI le 20/07/2026, "
                   "consulté le 16/12/2026) place la catégorie Medium à "
                   "> 50–≤ 130 h, accès exclusif de 12 mois, 5 pages —, "
                   "snapshot d'acquisition par cible spectroscopique, quatre "
                   "époques phasées parallaxe pour la voie B, une revisite de "
                   "contingence budgétée. Le temps non consommé est rendu à "
                   "l'observatoire, et l'option MIRI (D) n'est pas chiffrée "
                   "dans la demande.",
           aligns=['l', 'l', 'c', 'c', 'c'])
para(story,
     "Trois garde-fous structurants. D'abord, la séparation des voies protège le "
     "temps télescope : les 21 cibles à mouvement confirmé ne risquent pas "
     "l'échec astrométrique — leur mouvement est déjà mesuré — et aucune heure de "
     "NIRSpec n'est engagée sur la voie B avant que l'imagerie n'ait écarté les "
     "contaminants ; l'échec d'une cible de la voie B ne coûte que des visites "
     "d'imagerie (≈ 2,4 h), et la revisite de contingence budgétée absorbe "
     "les échecs résiduels de placement. Ensuite, les composantes sont échelonnables : les "
     "fenêtres de visibilité s'étalent sur toute l'année GO, ce qui lisse la charge "
     "et laisse une marge de replanification si une époque est manquée. Enfin, une "
     "demande de temps discrétionnaire du directeur (DDT, une quinzaine d'heures "
     "refondée (~12 h, demande séparée) sur le trio le plus rouge — "
     "J194046.45+804155.2, "
     "J181011.19+654319.0 et J195303.00+770413.4 (toutes trois à "
     "mouvement confirmé, fenêtres 2027 de 217 à 365 jours) — testerait le "
     "modèle de rendement qui dimensionne cette demande : 1 [0-3] Y attendues "
     "sous le modèle recalibré ; une Y0 confirmée soutient le scénario censuré "
     "et la voie A à 21 cibles, un trio tout-T plaide pour un déscope vers les "
     "plus rouges — dans les deux cas, les spectres convertissent une "
     "statistique de couleur en types avant l'échéance du cycle 7 (≈ fin "
     "septembre 2027). Contexte factuel : SPHEREx livre des naines "
     "froides (Rustamkulov et al. 2026 ; Cepeda-Arroita & Rebolo 2026 : 452 "
     "nouvelles T/Y dont 3 de nos candidates, à R ≈ 40-130), sans atteindre la "
     "résolution R ≈ 2 700 du typage ; Euclid DR1 et LSST DR1, elles, ne voient "
     "pas les sources W2-only ; le plan correspondant figure dans la même feuille de calcul.")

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
    ['Voie rapide alternative', 'DDT 2027 (≤ ~15 h, à tout moment) pour les 3 premières cibles (voie A)'],
], [0.34, 0.66],
   caption="Calendrier projeté du cycle 7 par transposition du calendrier du cycle 6 "
           "publié par le STScI ; les dates officielles seront fixées par l'appel.",
   aligns=['l', 'l'])

# ---------------------------------------------------------------- 7
chapter(story, '7. Risques, duplication et exigences')
bullets(story, [
    "<b>Contamination (voie B seulement).</b> 7 candidates sur 28 ont un mouvement "
    "propre de faible significativité (< 3σ) : des quasars ou des galaxies rouges "
    "peuvent encore imiter une source W2-only. Atténuation : l'imagerie à quatre "
    "époques précède toute spectroscopie pour elles ; une candidate non confirmée "
    "n'aura consommé que ≈ 2,4 h. Les 21 candidates à mouvement confirmé (≥ 3σ) "
    "sont, elles, affranchies de ce risque — une source extragalactique est "
    "immobile.",
    "<b>Acquisition des cibles.</b> Les sources W2-only sont invisibles dans les "
    "filtres d'acquisition F110W/F140X et leurs positions prédites portent 0,6 à "
    "1,8 pouce d'incertitude — la stratégie d'acquisition (section 5) le résout "
    "par snapshots NIRCam et pointages aveugles référencés (≥ 93 % de capture "
    "par visite, une revisite de contingence budgétée) ; l'option WATA-CLEAR "
    "(précédent WISE 0855) sera testée par cible dans l'ETC officiel.",
    "<b>Duplication.</b> Aucune des 28 candidates n'est répertoriée dans "
    "l'UltraCoolSheet (0/28) ni dans les cônes SIMBAD sondés (0/48), et les "
    "programmes GO-2124 et 2302 ciblaient d'autres objets : « zéro doublon JWST » "
    "ne vaut cependant pas « jamais observées » — trois candidates portent déjà "
    "un spectre SPHEREx basse résolution (Cepeda-Arroita & Rebolo 2026 : J010951 "
    "T8, J162509 Y0 — n° 19 du plan —, J194325 Y0) : l'échantillon n'est pas "
    "« inédit » au sens strict, mais aucune n'a de spectre R ≈ 2 700 public, et "
    "24 des 28 n'ont aucun spectre du tout. L'écran de duplication MAST a été repassé en décembre 2026 en tenant "
    "compte des mouvements propres réels — cônes élargis de 20 à 35 secondes d'arc "
    "pour couvrir la trace 2015-2029 des cibles — sans observation JWST ni HST "
    "pointée ; les programmes retenus du cycle 6 (annoncés fin mars 2027) seront "
    "passés en revue avant dépôt.",
    "<b>Astrométrie et éphémérides.</b> Les positions CatWISE2020 datent de l'époque "
    "MJD 57170 (mai 2015) ; les mouvements propres de 150 à 1 202 mas/an déplacent "
    "les cibles de 2 à 17 secondes d'arc d'ici 2029 — un enjeu pour une fente de "
    "0,2 pouce. Les fichiers d'import APT du dossier de préparation portent les "
    "mouvements propres à l'époque du catalogue, et APT propagera les positions ; "
    "les centroïdes F444W (résolution ≈ 0,14 pouce), rappelés à Gaia DR4 par la "
    "solution de distorsion TweakReg, serviront de "
    "référence absolue pour la voie B et les snapshots d'acquisition.",
    "<b>Planification.</b> La voie B exige quatre époques par cible dans des fenêtres "
    "compatibles ; l'optimisation du facteur de parallaxe (section 5) a vérifié "
    "qu'une combinaison valide de 4 dates existe pour chaque cible sur la grille "
    "de visibilité. Une époque manquée bascule sur la fenêtre suivante au prix "
    "d'une perte modérée de précision de parallaxe (une cinquième époque, en "
    "option, rachète ~10 %).",
])

# ---------------------------------------------------------------- 8
chapter(story, '8. Plan de réduction et d’analyse des données')
para(story,
     "<b>Spectroscopie NIRSpec.</b> Les données sont traitées avec le pipeline "
     "STScI (jwst, version figée en phase II) : detector1 (darks, linéarité, "
     "détection de sauts), spec2 (flat-field, corrections de path-loss et "
     "bar-shadow pour source ponctuelle, calibration photométrique, extraction "
     "1-D optimale), spec3 (rejet des valeurs aberrantes, rééchantillonnage, "
     "combinaison des poses nodded). Observant depuis l'espace, le programme "
     "n'a aucune correction tellurique à appliquer ; le bruit 1/f noté dans "
     "les premières réductions à fente fixe est pris en charge par le pipeline "
     "et vérifié sur les trames 2-D. Produits : un spectre calibré en flux par "
     "cible (2,9–5,1 µm, R ≈ 2 700), calibration systématique ~5 %. Le typage "
     "utilise les indices de bandes H<sub>2</sub>O/CH<sub>4</sub>/CO de la "
     "séquence de référence, recoupés sur les grilles Sonora (Marley et al. "
     "2021) ; la caractérisation atmosphérique (température effective, "
     "gravité, métallicité, chimie hors équilibre) procède par retrieval "
     "spectral avec un cadre standard (modèles directs de classe "
     "petitRADTRANS), validé sur des spectres simulés au S/N atteint avant "
     "application — la même chaîne récemment appliquée aux naines Y les plus "
     "froides.")
para(story,
     "<b>Astrométrie et photométrie NIRCam.</b> calwebb_image2/image3 avec la "
     "solution astrométrique TweakReg rappelée à Gaia DR4 (chaque champ compte "
     "≥ 10 étoiles de référence, médiane 32 — vérifié par requête d'archive) ; "
     "photométrie PSF avec les modèles WebbPSF, photométrie d'ouverture en "
     "contrôle. L'ajustement à cinq paramètres (position, mouvement propre, "
     "parallaxe) sur les quatre époques et l'ancre CatWISE 2015,40 (σ<sub>π</sub> "
     "≈ 8 mas) est mené avec les scripts livrés ; les magnitudes absolues "
     "combinent parallaxes et types spectraux. <b>Livrables et calendrier.</b> Les "
     "spectres réduits et la table astrométrique rejoignent MAST sous la règle "
     "des douze mois de droits exclusifs puis deviennent publics ; les scripts "
     "d'analyse, les produits intermédiaires et le catalogue final (types, "
     "distances, cinématique) sont publiés avec les données sur le dépôt du "
     "projet, comme tous ses produits depuis la première livraison. Les "
     "premiers spectres sont attendus dans les semaines qui suivent les "
     "premières fenêtres 2028B ; le programme complet tient dans l'année du "
     "cycle 7.")

# ---------------------------------------------------------------- 9
chapter(story, '9. Données, anonymat et communauté')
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
para(story,
     "<i>Note de transparence.</i> Ce brouillon a été préparé avec l'assistance "
     "d'outils d'intelligence artificielle (rédaction assistée ; calculs "
     "reproductibles par les scripts fournis avec le rapport d'analyse source). Le "
     "contenu scientifique, les choix d'observation et la stratégie relèvent de "
     "l'équipe soumissionnaire, qui en assume la responsabilité ; la note est "
     "formulée de manière compatible avec le double anonymat de l'appel. Mise à "
     "jour du 12ᵉ tour (16/12/2026) : stratégie d'acquisition (snapshots NIRCam + "
     "pointages aveugles référencés), quatre époques phasées parallaxe pour la "
     "voie B, ancre ETC réconciliée avec le repère publié, plan de réduction "
     "ajouté ; le protocole d'anonymisation (retirer noms d'auteurs et liens de "
     "dépôt de la version soumise) est détaillé dans le dossier de préparation. "
     "Mise à jour du 17ᵉ tour (16/12/2026) : voie A rétablie à 21 cibles "
     "confirmées après re-sourçage du barème des catégories GO du cycle 6 "
     "(JDox, publié le 20/07/2026 : Medium > 50–≤ 130 h) — l'ancienne limite "
     "de 75 h datait des cycles 1-3.")

# ---------------------------------------------------------------- 10
chapter(story, '10. Prochaines étapes')
bullets(story, [
    "Exécuter l'Exposure Time Calculator pour chaque cible : rapport signal-bruit "
    "astrométrique F444W (voie B) et spectres G395H par élément de résolution "
    "(voies A et C), afin de consolider les 91,9 h demandées (catégorie Medium "
    "> 50–≤ 130 h) ; les tests WATA-CLEAR s'ajoutent à la feuille de saisie JDox.",
    "Construire le squelette APT : liste de cibles (mouvements propres et époque "
    "renseignés dans les fichiers d'import livrés), modes, motifs de dither, "
    "contraintes à quatre époques phasées parallaxe, snapshots d'acquisition et "
    "groupes de visites alignés sur "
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
    "Cepeda-Arroita, R. C., & Rebolo, R., 2026, « New cold brown dwarfs with "
    "SPHEREx » (452 nouvelles naines T/Y, 296 confirmations spectroscopiques, "
    "dont 3 candidates W2-only du catalogue), arXiv:2611.37777 — profondité "
    "SPHEREx effective et fenêtre 3–5 µm déjà ouverte à basse résolution.",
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
    '/Author': 'Alexis Lopez (analyse assistée Z.ai)',
    '/Creator': 'Z.ai',
    '/Subject': "Astrométrie et spectroscopie NIRCam/NIRSpec des 28 candidates Y "
                "du catalogue Backyard Worlds 2026",
})
with open(OUT, 'wb') as f:
    writer.write(f)
r = PdfReader(OUT)
print('OK :', OUT, '|', len(r.pages), 'pages')
