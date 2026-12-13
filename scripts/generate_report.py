"""Rapport PDF — Backyard Worlds: Planet 9, analyse des donnees publiques.

Corps ReportLab (Template 07 Crystal Blue) + couverture HTML fusionnee ensuite.
Sortie intermediaire : data/rapport_body.pdf
"""
import hashlib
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
from reportlab.pdfbase.pdfmetrics import registerFontFamily, stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, HRFlowable, Image, KeepTogether,
                                PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

# ---------------------------------------------------------------- chemins
SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

DATA = '/home/z/my-project/data'
FIG = '/home/z/my-project/download/graphiques'
OUT_BODY = os.path.join(DATA, 'rapport_body.pdf')
CSV_MAIN = '/home/z/my-project/download/donnees/byw_candidates_LT_2026.csv'

# ---------------------------------------------------------------- polices
FONT_DIR = '/usr/share/fonts'
pdfmetrics.registerFont(TTFont('FreeSerif', f'{FONT_DIR}/truetype/freefont/FreeSerif.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Bold', f'{FONT_DIR}/truetype/freefont/FreeSerifBold.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Italic', f'{FONT_DIR}/truetype/freefont/FreeSerifItalic.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-BoldItalic', f'{FONT_DIR}/truetype/freefont/FreeSerifBoldItalic.ttf'))
pdfmetrics.registerFont(TTFont('NotoSerifSC', f'{FONT_DIR}/truetype/noto-serif-sc/NotoSerifSC-Regular.ttf'))
pdfmetrics.registerFont(TTFont('NotoSerifSC-Bold', f'{FONT_DIR}/truetype/noto-serif-sc/NotoSerifSC-Bold.ttf'))
pdfmetrics.registerFont(TTFont('DejaVuSans', f'{FONT_DIR}/truetype/dejavu/DejaVuSans.ttf'))
registerFontFamily('FreeSerif', normal='FreeSerif', bold='FreeSerif-Bold',
                   italic='FreeSerif-Italic', boldItalic='FreeSerif-BoldItalic')
registerFontFamily('NotoSerifSC', normal='NotoSerifSC', bold='NotoSerifSC-Bold')
registerFontFamily('DejaVuSans', normal='DejaVuSans', bold='DejaVuSans')
install_font_fallback()

# ------------------------------------------------- palette Template 07 (fixe)
PAGE_BG = colors.HexColor('#f5f8fc')
SECTION_BG = colors.HexColor('#edf2f9')
CARD_BG = colors.HexColor('#e4ecf5')
TABLE_STRIPE = colors.HexColor('#eef3fa')
HEADER_FILL = colors.HexColor('#1a4a7a')
BORDER = colors.HexColor('#c0d0e2')
ACCENT = colors.HexColor('#2d7ab3')
TEXT_PRIMARY = colors.HexColor('#142840')
TEXT_MUTED = colors.HexColor('#5a7a96')

TABLE_HEADER_COLOR = HEADER_FILL
TABLE_HEADER_TEXT = colors.white
TABLE_ROW_EVEN = colors.white
TABLE_ROW_ODD = TABLE_STRIPE

# ---------------------------------------------------------------- pages
MARGIN = 2.1 * cm
PAGE_W, PAGE_H = A4
AVAIL_W = PAGE_W - 2 * MARGIN
AVAIL_H = PAGE_H - 2 * MARGIN
H1_THRESHOLD = AVAIL_H * 0.25

DOC_TITLE = "Backyard Worlds : Planet 9 — Analyse des données publiques"
HEADER_TEXT = "Backyard Worlds : Planet 9 · Analyse des données publiques"
FOOTER_AUTHOR = "Z.ai — Analyse de données"

# ---------------------------------------------------------------- styles
S = {}
S['body'] = ParagraphStyle('Body', fontName='FreeSerif', fontSize=10.5,
                           leading=16.5, alignment=TA_JUSTIFY,
                           textColor=TEXT_PRIMARY, spaceBefore=0, spaceAfter=9)
S['lead'] = ParagraphStyle('Lead', parent=S['body'], fontSize=11,
                           leading=17.5, textColor=TEXT_PRIMARY)
S['h1'] = ParagraphStyle('H1x', fontName='FreeSerif', fontSize=19, leading=24,
                         textColor=HEADER_FILL, spaceBefore=16, spaceAfter=4)
S['h2'] = ParagraphStyle('H2x', fontName='FreeSerif', fontSize=14, leading=18,
                         textColor=HEADER_FILL, spaceBefore=14, spaceAfter=7)
S['h3'] = ParagraphStyle('H3x', fontName='FreeSerif', fontSize=11.5, leading=15,
                         textColor=TEXT_PRIMARY, spaceBefore=10, spaceAfter=6)
S['caption'] = ParagraphStyle('Caption', fontName='FreeSerif', fontSize=8.5,
                              leading=11.5, alignment=TA_CENTER,
                              textColor=TEXT_MUTED, spaceBefore=0, spaceAfter=0)
S['bullet'] = ParagraphStyle('Bullet', parent=S['body'], leftIndent=14,
                             bulletIndent=3, spaceAfter=5)
S['quote'] = ParagraphStyle('Quote', parent=S['body'], fontName='FreeSerif-Italic',
                            leftIndent=24, textColor=TEXT_MUTED)
S['th'] = ParagraphStyle('TH', fontName='FreeSerif', fontSize=9.5, leading=12.5,
                         alignment=TA_CENTER, textColor=colors.white)
S['td'] = ParagraphStyle('TD', fontName='FreeSerif', fontSize=9.5, leading=12.5,
                         alignment=TA_CENTER, textColor=TEXT_PRIMARY)
S['tdl'] = ParagraphStyle('TDL', parent=S['td'], alignment=TA_LEFT)
S['stat'] = ParagraphStyle('Stat', fontName='FreeSerif', fontSize=20, leading=24,
                           alignment=TA_CENTER, textColor=ACCENT)
S['statlab'] = ParagraphStyle('StatLab', fontName='FreeSerif', fontSize=8.5,
                              leading=11, alignment=TA_CENTER, textColor=TEXT_MUTED)
S['toc0'] = ParagraphStyle('TOC0', fontName='FreeSerif', fontSize=11.5,
                           leading=20, textColor=TEXT_PRIMARY, leftIndent=4)
S['toctitle'] = ParagraphStyle('TOCTitle', fontName='FreeSerif', fontSize=19,
                               leading=24, textColor=HEADER_FILL, spaceAfter=14)
S['ref'] = ParagraphStyle('Ref', fontName='FreeSerif', fontSize=9.5, leading=14,
                         firstLineIndent=-18, leftIndent=18,
                         textColor=TEXT_PRIMARY, spaceAfter=5, alignment=TA_LEFT)


# ---------------------------------------------------------------- gabarit
class TocDocTemplate(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if hasattr(flowable, 'bookmark_name'):
            level = getattr(flowable, 'bookmark_level', 0)
            text = getattr(flowable, 'bookmark_text', '')
            key = getattr(flowable, 'bookmark_key', '')
            # numerotation affichee : la page 1 interne = sommaire (i)
            self.notify('TOCEntry', (level, text, max(self.page - 1, 1), key))


def on_page(canvas, doc):
    canvas.saveState()
    # fond de page (corps bleu tres clair)
    canvas.setFillColor(PAGE_BG)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    # en-tete
    canvas.setFont('FreeSerif', 7.5)
    canvas.setFillColor(TEXT_MUTED)
    canvas.drawString(MARGIN, PAGE_H - 1.15 * cm, HEADER_TEXT)
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(1.2)
    canvas.line(MARGIN, PAGE_H - 1.35 * cm, PAGE_W - MARGIN, PAGE_H - 1.35 * cm)
    # pied de page
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN, 1.25 * cm, PAGE_W - MARGIN, 1.25 * cm)
    canvas.setFont('FreeSerif', 7.5)
    canvas.setFillColor(TEXT_MUTED)
    canvas.drawString(MARGIN, 0.9 * cm, FOOTER_AUTHOR)
    if doc.page == 1:
        num = 'i'
    else:
        num = str(doc.page - 1)
    canvas.drawRightString(PAGE_W - MARGIN, 0.9 * cm, num)
    canvas.restoreState()


# ---------------------------------------------------------------- aides
def heading(text, level=0):
    """Titre avec signet TOC. level 0 = chapitre."""
    style = S['h1'] if level == 0 else (S['h2'] if level == 1 else S['h3'])
    key = 'h_' + hashlib.md5(text.encode()).hexdigest()[:8]
    p = Paragraph(f'<a name="{key}"/><b>{text}</b>', style)
    p.bookmark_name = key
    p.bookmark_level = level
    p.bookmark_text = text
    p.bookmark_key = key
    return p


def chapter(story, text):
    story.append(CondPageBreak(H1_THRESHOLD))
    story.append(heading(text, 0))
    story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                            spaceBefore=0, spaceAfter=12))


def para(story, text, style='body'):
    # espace insecable avant les tirets cadratins (pas de — en debut de ligne)
    text = text.replace(' — ', '\u00A0— ')
    story.append(Paragraph(text, S[style]))


def bullets(story, items):
    for it in items:
        story.append(Paragraph(it, S['bullet'], bulletText='•'))
    story.append(Spacer(1, 4))


def embed_image(path, max_w, max_h):
    im = PILImage.open(path)
    ow, oh = im.size
    ow_pt, oh_pt = ow * 72.0 / 200.0, oh * 72.0 / 200.0
    ratio = min(max_w / ow_pt if ow_pt > max_w else 1.0,
                max_h / oh_pt if oh_pt > max_h else 1.0)
    return Image(path, width=ow_pt * ratio, height=oh_pt * ratio)


FIG_NO = {'count': 0}


def figure(story, png, caption, max_h=292):
    FIG_NO['count'] += 1
    img = embed_image(os.path.join(FIG, png), AVAIL_W, max_h)
    cap = Paragraph(f'Figure {FIG_NO["count"]} — {caption}', S['caption'])
    story.append(Spacer(1, 14))
    story.append(KeepTogether([img, Spacer(1, 7), cap]))
    story.append(Spacer(1, 16))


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
        for i, cell in enumerate(row):
            cell = '–' if str(cell) == '—' else str(cell)
            cells.append(Paragraph(cell, S['tdl'] if aligns[i] == 'l' else S['td']))
        data.append(cells)
    t = Table(data, colWidths=col_w, hAlign='CENTER', repeatRows=1)
    style = [
        ('BACKGROUND', (0, 0), (-1, 0), TABLE_HEADER_COLOR),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]
    for r in range(1, len(data)):
        style.append(('BACKGROUND', (0, r), (-1, r),
                      TABLE_ROW_ODD if r % 2 == 0 else TABLE_ROW_EVEN))
    t.setStyle(TableStyle(style))
    story.append(Spacer(1, 12))
    if caption:
        cap = Paragraph(f'Tableau {TAB_NO["count"]} — {caption}', S['caption'])
        if len(rows) <= 12:
            story.append(KeepTogether([t, Spacer(1, 6), cap]))
        else:
            story.append(t)
            story.append(Spacer(1, 6))
            story.append(cap)
    else:
        story.append(t)
    story.append(Spacer(1, 14))


def kpi_row(story, items):
    """Rangee d'encadres statistiques."""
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


def fmt_int(x):
    return f'{x:,.0f}'.replace(',', ' ')


# ---------------------------------------------------------------- donnees
df = pd.read_csv(CSV_MAIN)
conf = df[df['mouvement_confirme']]

fast5 = conf.nlargest(5, 'pm_total_mas_an')
near3 = df.nsmallest(3, 'dist_est_pc')

# ---------------------------------------------------------------- story
story = []

# ---- Sommaire (page i)
story.append(Paragraph('<b>Sommaire</b>', S['toctitle']))
toc = TableOfContents()
toc.levelStyles = [S['toc0']]
toc.dotsMinLevel = 0
story.append(toc)
story.append(PageBreak())

# ================================================================ 1. Resume
chapter(story, '1. Résumé exécutif')
para(story,
     "Le projet <b>Backyard Worlds : Planet 9</b> (NASA / Zooniverse) mobilise depuis "
     "février 2017 près de 200 000 bénévoles, qui inspectent les images infrarouges du "
     "satellite WISE pour repérer les sources en mouvement dans le voisinage solaire. "
     "En 2026, l'équipe publie dans l'<i>Astronomical Journal</i> le plus grand échantillon "
     "de découvertes de sa décennie : <b>3 006 candidates naines brunes de types L et T à "
     "mouvement propre confirmé</b>, complétées par 80 objets probables pour lesquels aucun "
     "mouvement significatif n'a pu être mesuré. Ce rapport récupère cette table "
     "machine-readable publique, la nettoie, la valide et en propose un panorama complet : "
     "types spectraux, distribution sur le ciel, mouvements propres, couleurs infrarouges, "
     "distances photométriques et cinématique.", 'lead')
para(story,
     "Tous les indicateurs recalculés depuis la table (effectifs L et T, médiane des "
     "mouvements propres, records individuels) concordent avec les chiffres publiés par "
     "l'article, ce qui valide l'ensemble de la chaîne de traitement présentée au "
     "chapitre 3. Les analyses conduites ensuite s'appuient exclusivement sur ces données "
     "publiques et sur des sources vérifiées (NASA, Zooniverse, blog du projet).")
para(story,
     "Si elles sont confirmées par spectroscopie, ces 3 006 découvertes <b>plus que "
     "doubleraient</b> le recensement mondial des naines L, T et Y, qui compte environ "
     "2 930 objets dans l'UltracoolSheet, la compilation de référence. L'échantillon se "
     "révèle dominé par les naines L précoces, avec une médiane de mouvement propre de "
     "141 mas/an, et contient 28 nouveaux systèmes comobiles, 9 candidates binaires larges "
     "« ultracool » et 28 sources détectées uniquement en bande W2 — de potentielles "
     "naines Y.")
kpi_row(story, [
    ('3 006', 'découvertes à mouvement confirmé'),
    ('2 357', 'naines L (78,4 %)'),
    ('649', 'naines T (21,6 %)'),
    ('141 mas/an', 'mouvement propre médian'),
])

# ================================================================ 2. Projet
chapter(story, '2. Le projet Backyard Worlds : Planet 9')
para(story,
     "Lancé le 15 février 2017 — 87<sup>e</sup> anniversaire de la découverte de Pluton — "
     "par une équipe menée par Marc Kuchner (NASA Goddard Space Flight Center) sur le "
     "portail de science citoyenne Zooniverse, le projet poursuit un double objectif : "
     "traquer l'hypothétique « Planète Neuf » aux confins du système solaire et compléter "
     "l'inventaire des naines brunes voisines du Soleil. L'argument infrarouge est décisif : "
     "un corps froid lointain, qu'il s'agisse d'une planète géante ou d'une naine brune, "
     "émet l'essentiel de sa lumière dans l'infrarouge moyen et se trahit par son déplacement "
     "d'une époque d'observation à l'autre.")
para(story,
     "Le satellite WISE a cartographié tout le ciel en 2010 dans les bandes W1 (3,4 µm) et "
     "W2 (4,6 µm) ; réactivé en 2013 sous le nom NEOWISE, il a continué d'observer jusqu'en "
     "2024, offrant une série temporelle de 16 ans et un flot de plus de 2 milliards de "
     "sources. Les images co-additionnées « unWISE » permettent d'aller plus profond que les "
     "produits initiaux de la mission. Les bénévoles y cherchent des points qui bougent entre "
     "les époques — le mouvement propre est la signature des objets proches du Soleil.")
para(story,
     "La méthode repose sur l'œil humain : les bénévoles inspectent des « flipbooks » "
     "d'images différenciées conçues pour effacer les sources fixes. Chaque signalement "
     "transite par le formulaire « Think-You've-Got-One », qui comptait plus de "
     "<b>102 000 soumissions</b> fin novembre 2025. Des bénévoles ont par ailleurs construit "
     "leurs propres outils, à l'image de WiseView, et le projet associé <i>Backyard Worlds : "
     "Cool Neighbors</i> pré-sélectionne des candidats par apprentissage automatique "
     "(XGBoost) avant inspection visuelle — une combinaison efficacement testée entre IA et "
     "science citoyenne.")
para(story,
     "L'ampleur de la contribution bénévole est sans équivalent dans le domaine : environ "
     "200 000 volontaires en dix ans, et 61 des 76 auteurs de la publication analysée ici "
     "sont des citoyens scientifiques. Au-delà des naines brunes, le projet a livré des "
     "naines Y, des sous-naines de faible métallicité, des compagnons comobiles — dont 89 "
     "systèmes publiés en 2024 —, des objets jeunes, et des naines blanches remarquables "
     "comme LSPM J0207+3331, la plus vieille naine blanche connue à héberger un disque de "
     "débris.")

# ================================================================ 3. Donnees
chapter(story, '3. Données et méthodologie')
para(story,
     "L'article de Schneider et al. (2026), accepté par l'<i>Astronomical Journal</i> "
     "(prépublication arXiv:2604.01323), diffuse son catalogue complet au format "
     "« machine-readable » de l'AAS — le même format que les tables VizieR du centre de "
     "données astronomiques de Strasbourg (CDS). Nous avons téléchargé l'archive source "
     "depuis arXiv et extrait <b>Table1.mrt</b> : 3 086 lignes de données, 38 colonnes "
     "décrites champ par champ dans un en-tête, soit 1,2 Mo de données primaires.")
para(story,
     "L'intérêt de cette table est qu'elle contient déjà le croisement multi-catalogues "
     "opéré par les auteurs : photométrie <b>Gaia DR3</b> (G, BP, RP), photométrie optique "
     "Pan-STARRS, DES et NSC DR2 (g, r, i, z, y), photométrie proche infrarouge 2MASS, "
     "UKIDSS, UHS, VHS, VVV et VIKING (Y, J, H, K), et photométrie infrarouge moyenne "
     "<b>CatWISE2020</b> (W1, W2) disponible pour la totalité de l'échantillon. Chaque ligne "
     "indique en outre le mouvement propre retenu et sa source, le type spectral photométrique, "
     "deux estimations de distance (bandes J et W2), les codes des bénévoles découvreurs et "
     "des notes de qualité.")
para(story,
     "Le parsing a été réalisé champ par champ (67 champs séparés par tabulations, "
     "correspondant aux 38 colonnes), puis validé métrique par métrique contre les chiffres "
     "de l'article. Nous avons en outre dérivé : coordonnées équatoriales et galactiques "
     "décodées depuis les désignations CatWISE, mouvement propre total, types spectraux "
     "numériques (L0 = 10, T0 = 20), couleurs (W1−W2, J−W2, J−K, z−J) et vitesses "
     "tangentielles estimées v<sub>tan</sub> = 4,74 × µ × d.")
data_table(
    story,
    ['Indicateur', 'Recalculé', 'Publié', 'Concordance'],
    [
        ['Lignes de données', '3 086', '3 086', 'oui'],
        ['Découvertes à mouvement confirmé', '3 006', '3 006', 'oui'],
        ['Naines L (confirmées)', '2 357', '2 357', 'oui'],
        ['Naines T (confirmées)', '649', '649', 'oui'],
        ['Objets sans mouvement significatif', '80', '80', 'oui'],
        ['Mouvement propre médian (confirmés)', '140,7 mas/an', '≈ 141 mas/an', 'oui'],
        ['Mouvement propre moyen', '160,3 mas/an', '≈ 161 mas/an', 'oui'],
        ['Objets à plus de 1 000 mas/an', '5', '5', 'oui'],
        ['Record de mouvement propre', '1 882,2 mas/an', '1 882 ± 174', 'oui'],
        ['Objets à distance estimée ≤ 25 pc', '27 (dont 24 confirmés)', '25', 'convention*'],
        ['Sources « W2-only » (candidates Y)', '28', '28', 'oui'],
    ],
    [0.38, 0.22, 0.22, 0.18],
    caption="Validation du parsing contre les chiffres publiés. * Le recompte dépend de la "
            "convention retenue (min/max des estimateurs J et W2, inclusion ou non des 80 "
            "objets sans mouvement) ; l'écart porte sur un à deux objets.",
    aligns=['l', 'c', 'c', 'c'])
para(story,
     "Les données nettoyées sont livrées en deux fichiers CSV : "
     "<b>byw_candidates_LT_2026.csv</b> (3 086 lignes, 59 colonnes, dictionnaire complet en "
     "annexe A) et <b>byw_w2_only_candidates_Y_2026.csv</b> (28 candidates naines Y "
     "potentielles). Huit figures accompagnent le rapport dans le dossier "
     "<i>graphiques</i>.")

# ================================================================ 4. Panorama
chapter(story, '4. Panorama de l\u2019échantillon')
para(story,
     "La distribution des types spectraux photométriques (figure 1) culmine très tôt, vers "
     "L0–L2 : à distance égale, les naines L précoces sont les plus brillantes en bande W2 "
     "et le relevé, limité en magnitude, les détecte en plus grand nombre. Les 80 objets "
     "sans mouvement significatif (en orange) se concentrent logiquement aux types tardifs, "
     "les plus faibles et les plus difficiles à mesurer. Trois creux structurent la "
     "distribution : autour de L3, à la jonction des limites de sensibilité de Gaia et de "
     "WISE ; entre T0 et T3, conséquence de l'évolution rapide des atmosphères à travers la "
     "transition L/T ; et au-delà de T8, car les naines T très froides sont intrinsèquement "
     "faibles — et que les meilleurs candidats voisins avaient déjà été publiés dans les "
     "compilations à 20 parsecs de Kirkpatrick et al. (2021, 2024).")
figure(story, '01_types_spectraux.png',
       "Distribution des types spectraux photométriques : 3 006 candidats à mouvement "
       "confirmé (bleu) et 80 sans mouvement significatif (orange). Données : Schneider "
       "et al. 2026.")
para(story,
     "La carte du ciel (figure 2) illustre la couverture du relevé WISE : quasi totale, à "
     "toutes les latitudes. On note toutefois une sous-représentation du plan galactique : "
     "seuls 8,3 % des objets se trouvent à moins de 10° de celui-ci, alors que cette bande "
     "couvre environ un quart du ciel — un effet de la confusion des sources et de la "
     "nébulosité infrarouge près du plan, qui pénalisent à la fois la détection et la mesure "
     "du mouvement. La médiane de latitude galactique absolue s'établit à 34,5°.")
figure(story, '02_carte_ciel.png',
       "Position des 3 086 candidats sur le ciel équatorial (projection Aitoff). Le trait "
       "pointillé marque le plan galactique.")
para(story,
     "Le croisement des neuf familles de catalogues (figure 3) quantifie la richesse "
     "photométrique de la table : W2 et W1 couvrent la quasi-totalité de l'échantillon, "
     "les bandes proche infrarouge J et K en couvrent plus de 85 %, mais Gaia ne détecte que "
     "5,7 % des objets — les naines L et T sont trop rouges et trop faibles pour l'optique "
     "de Gaia. C'est la complémentarité WISE + relevés infrarouges au sol qui rend possible "
     "l'estimation des types et des distances pour presque tous les candidats.")
figure(story, '08_couverture_catalogues.png',
       "Nombre d'objets disposant d'une mesure dans chaque bande, sur 3 086 : la sélection "
       "repose sur CatWISE2020 ; Gaia DR3 ne couvre que 177 objets.")

# ================================================================ 5. Cine
chapter(story, '5. Cinématique et populations galactiques')
para(story,
     "Le mouvement propre total médian des 3 006 découvertes confirmées est de 141 mas/an "
     "(moyenne 161 mas/an) : ce sont majoritairement des objets de disque, à des distances "
     "photométriques typiques de quelques dizaines de parsecs. 90 % d'entre eux se situent "
     "entre 60 et 325 mas/an. Cinq candidats dépassent 1 000 mas/an — un régime réservé aux "
     "objets les plus proches ou les plus rapides — et le record revient à "
     "CWISE J133928.30−513546.8, signalé par Dan Caselden, avec 1 882 ± 174 mas/an (figure 4).")
figure(story, '03_mouvements_propres.png',
       "Composantes du mouvement propre et distribution de son amplitude totale. Les cinq "
       "objets les plus rapides sont cerclés.")
para(story,
     "En combinant mouvement propre et distance photométrique, on dérive une vitesse "
     "tangentielle v<sub>tan</sub> = 4,74 × µ × d pour chaque objet (figure 5). La médiane, "
     "44 km/s, correspond à la population du disque fin ; 235 candidats dépassent 100 km/s "
     "et 18 dépassent 200 km/s, une queue cinématique typique des objets de halo — ou "
     "d'estimations de distance trop courtes.")
para(story,
     "Le cas le plus extrême est précisément le détenteur du record de mouvement : sa "
     "vitesse tangentielle dérivée atteint ≈ 910 km/s, et sa couleur W1−W2 (1,30) est "
     "bleutée pour un type estimé T3,5 — deux indices convergents de sous-naine T de faible "
     "métallicité, une catégorie dont le projet est devenu le spécialiste. Cette valeur "
     "dépend toutefois entièrement de la distance photométrique, elle-même biaisée pour les "
     "objets bleus ; seule la spectroscopie tranchera. L'objet figure en bonne place dans la "
     "liste des cibles de suivi.")
figure(story, '07_cinematique.png',
       "Vitesse tangentielle estimée en fonction de la distance et du mouvement propre "
       "(gauche) et sa distribution (droite, échelle logarithmique). Les lignes grises "
       "matérialisent v<sub>tan</sub> = 20, 50, 100 et 200 km/s.")

# ================================================================ 6. Couleurs
chapter(story, '6. Couleurs infrarouges et distances')
para(story,
     "Les diagrammes couleur-type (figure 6) confirment que l'échantillon suit les séquences "
     "standard : J−K passe d'environ 1,5 mag pour les naines L à 0,2 mag pour les naines T "
     "(le méthane efface le flux au-delà de 2 µm), tandis que W1−W2 croît de 0,3 à "
     "1,5 mag — la signature du méthane en bande W2 qui fonde la sélection des naines T "
     "froides. Les points qui s'écartent des séquences méritent l'attention : fusions "
     "photométriques de sources proches, objets jeunes aux couleurs excessivement rouges, ou "
     "au contraire sous-naines bleues pauvres en métaux.")
figure(story, '04_couleur_type.png',
       "Couleurs J−K, J−W2, W1−W2 et z−J en fonction du type spectral estimé. La ligne "
       "noire trace la médiane par type entier.")
para(story,
     "Les distances photométriques (figure 7), estimées dans les bandes J et W2 d'après les "
     "relations de Kirkpatrick et al. (2021), se distribuent autour d'une médiane de 67 pc "
     "(J) et 62 pc (W2) : 1 178 objets sont à moins de 50 pc, mais 27 seulement à moins de "
     "25 pc — les naines brunes voisines du Soleil étaient pour l'essentiel déjà connues et "
     "publiées dans les compilations dédiées. Les trois nouveaux candidats les plus proches "
     "sont CWISE J170226.68−224844.2 (T8,5, distance W2 estimée à 13 pc, détectée "
     "uniquement en W2), CWISE J053238.12−013604.5 (L7, 18 pc) et CWISE J011019.03+713348.5 "
     "(T1, 19 pc).")
figure(story, '05_distances.png',
       "Distribution des distances photométriques estimées en bandes J et W2, tronquée à "
       "250 pc.")

# ================================================================ 7. Benevoles
chapter(story, '7. Les bénévoles découvreurs')
para(story,
     "Chaque objet de la table crédite les bénévoles qui l'ont signalé, par codes allant "
     "de A à NNN. La figure 8 classe les quinze plus prolifiques : Dan Caselden — "
     "l'auteur de l'outil WiseView — mène avec 1 305 objets, devant Martin Kabatnik "
     "(718), Sam Goodman (524), Tom Bickle (469) et Arttu Sainio (422). Les découvreurs ne "
     "s'inscrivent pas tous à la même échelle, mais la longueur cumulée des contributions "
     "est impressionnante.")
para(story,
     "La redondance est une richesse : 1 322 objets, soit 43 % de l'échantillon, ont été "
     "signalés par au moins deux bénévoles — jusqu'à neuf pour deux objets — ce qui "
     "confirme visuellement la réalité des mouvements. Seuls 19 objets ne portent aucun "
     "code, trouvés par l'équipe scientifique ou par d'autres canaux. Cette dimension "
     "humaine n'est pas décorative : 61 des 76 auteurs de l'article sont des bénévoles, et "
     "l'article prend le soin de remercier nommément chaque découvreur.")
figure(story, '06_benevoles.png',
       "Classement des quinze bénévoles les plus prolifiques (gauche) et nombre d'objets "
       "par nombre de découvreurs simultanés (droite).")

# ================================================================ 8. Objets
chapter(story, '8. Objets remarquables et systèmes multiples')
para(story,
     "Le tableau 2 liste les cinq objets les plus rapides de l'échantillon — des cibles "
     "de choix pour la spectroscopie, puisque mouvement élevé rime avec proximité ou avec "
     "orbite cinématique inhabituelle.")
fast_rows = []
for _, r in fast5.iterrows():
    fast_rows.append([
        'CWISE ' + r['nom'],
        f"{r['pm_total_mas_an']:.0f} ± {max(r['e_pm_ra'], r['e_pm_dec']):.0f}",
        r['type_spectral'],
        f"{r['dist_J_pc']:.0f} / {r['dist_W2_pc']:.0f}",
        r['decouvreurs_noms'].replace(' ; ', ', '),
    ])
data_table(story,
           ['Désignation CatWISE', 'µ (mas/an)', 'Type', 'd J / d W2 (pc)', 'Découvreurs'],
           fast_rows, [0.26, 0.12, 0.08, 0.14, 0.40],
           caption="Les cinq candidats au mouvement propre le plus rapide.",
           aligns=['l', 'c', 'c', 'c', 'l'])
para(story,
     "Au-delà des records individuels, l'échantillon recèle une dimension de systèmes "
     "multiples. Les auteurs identifient <b>28 nouveaux systèmes comobiles</b> avec une "
     "étoile primaire plus massive, évalués avec l'outil bayésien CoMover ; plusieurs "
     "primaires sont remarquables, comme LP 704−77, pauvre en métaux ([Fe/H] = −0,715), "
     "l'étoile 12 Sex (641 millions d'années), un candidat du groupe mobile AB Doradus "
     "(probabilité de membership portée à 88,4 %) ou un membre du jeune groupe Crius 222. "
     "S'y ajoutent <b>9 candidates binaires larges composées de deux ultracools</b> (types "
     "L et T), de séparations projetées 80 à 510 unités astronomiques — dont la paire "
     "T5,5 + T8 CWISE J052901.09−832749.1 / J052907.78−832740.9, à ≈ 510 ua, "
     "exceptionnellement étendue pour un couple de naines T.")
para(story,
     "Enfin, 28 sources ne sont détectées que dans la bande W2, avec des limites de couleur "
     "W1−W2 comprises entre > 2,47 et > 3,63 : leur couleur est compatible avec des "
     "naines Y — les objets les plus froids connus, dont l'atmosphère est dominée par le "
     "méthane et la vapeur d'eau. Sept d'entre elles manquent de mouvement significatif. "
     "L'une d'elles, CWISE J205435.40+582143.6, cumule les deux profils : elle figure aussi "
     "parmi les cinq objets les plus rapides. Le blog du projet recensait par ailleurs de "
     "l'ordre d'une centaine de candidates Y et trois confirmations spectroscopiques avant "
     "cette publication ; la plupart des meilleures candidates Y de Backyard Worlds ont été "
     "publiées séparément.")

# ================================================================ 9. Limites
chapter(story, '9. Limites systématiques')
para(story,
     "Trois familles de limites doivent garder le lecteur prudent. D'abord, les types "
     "spectraux de cette table sont <b>photométriques</b> : dérivés de couleurs par une "
     "méthode de k plus proches voisins, précise à ± 1 sous-type en moyenne pour les objets "
     "de champ, mais sans confirmation spectroscopique — qui est précisément l'objectif du "
     "suivi proposé par les auteurs.")
para(story,
     "Ensuite, les distances sont photométriques : elles héritent des incertitudes des "
     "relations magnitude absolue-type (typiquement 20 à 30 %), et de biais systématiques "
     "pour les objets anormaux — distances surestimées pour les jeunes trop rouges, "
     "sous-estimées pour les sous-naines bleues. Les vitesses tangentielles dérivées au "
     "chapitre 5, notamment la valeur extrême de ≈ 910 km/s, dépendent linéairement de ces "
     "distances et doivent être lues comme des estimations, pas des mesures.")
para(story,
     "Enfin, l'échantillon est <b>sélectionné de façon hétérogène</b> : flipbooks inspectés "
     "à la main, requêtes indépendantes de certains bénévoles, pré-sélection par "
     "apprentissage automatique — une diversité de méthodes qui maximise les découvertes "
     "mais interdit tout calcul de complétude. La sous-représentation du plan galactique, "
     "les 13 objets issus du catalogue de rejets de CatWISE2020 (note 1) et les 80 objets "
     "sans mouvement significatif (note 2) complètent le tableau des réserves.")

# ================================================================ 10. Conclusion
chapter(story, '10. Conclusion et perspectives')
para(story,
     "Avec 3 006 candidates naines L et T à mouvement confirmé sur une seule publication, "
     "le projet Backyard Worlds : Planet 9 signe le plus grand échantillon de découvertes "
     "de naines brunes jamais rassemblé — plus que le double des 2 930 naines L, T et Y "
     "recensées jusqu'ici dans l'UltracoolSheet, si l'ensemble se confirme par spectroscopie. "
     "Le communiqué de la NASA parle d'une décennie d'efforts d'environ 200 000 volontaires, "
     "ayant pour effet de doubler la population connue de naines brunes.")
para(story,
     "Le catalogue ouvre un programme de suivi considérable : confirmation spectroscopique "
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
    ['pm_ra_mas_an, e_pm_ra', 'mas/an', 'Mouvement propre en ascension droite et son erreur'],
    ['pm_dec_mas_an, e_pm_dec', 'mas/an', 'Mouvement propre en déclinaison et son erreur'],
    ['pm_total_mas_an *', 'mas/an', 'Norme du mouvement propre'],
    ['pm_signif_sigma *', 'σ', 'Signification du mouvement (norme / erreur combinée)'],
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
    ['dist_est_pc *', 'pc', 'Meilleure estimation disponible (J, sinon W2)'],
    ['v_tan_km_s *', 'km/s', 'Vitesse tangentielle estimée v = 4,74 × µ × d'],
    ['decouvreurs / decouvreurs_noms', 'codes', 'Codes des bénévoles découvreurs et leurs noms'],
    ['n_decouvreurs *', '—', "Nombre de bénévoles crédités (0 à 9)"],
    ['mouvement_confirme *', 'booléen', 'Vrai si le mouvement propre dépasse 3σ (3 006 objets)'],
    ['note', '—', 'Note de qualité : 1 = source du catalogue de rejets CatWISE2020 ; 2 = mouvement propre < 3σ'],
]
data_table(story, ['Colonne', 'Unité', 'Description'], dico,
           [0.30, 0.10, 0.60],
           caption="Dictionnaire des colonnes du fichier byw_candidates_LT_2026.csv "
                   "(colonnes dérivées marquées *).",
           aligns=['l', 'c', 'l'])
para(story,
     "Le fichier <b>byw_w2_only_candidates_Y_2026.csv</b> documente les 28 sources détectées "
     "seulement en W2 : limites W1, magnitudes W2 et erreurs, limites de couleur W1−W2, et "
     "indicateur de faible mouvement.")

# ================================================================ References
chapter(story, 'Références')
refs = [
    "Schneider, A. C., Kuchner, M. J., Faherty, J. K., Meisner, A. M., Kirkpatrick, J. D., "
    "et al. (dont The Backyard Worlds : Planet 9 Collaboration), 2026, « Three Thousand "
    "Motion-Confirmed L and T Dwarf Candidates from the Backyard Worlds : Planet 9 Citizen "
    "Science Project », <i>Astronomical Journal</i> (accepté), arXiv:2604.01323 — source "
    "principale des données analysées (table machine-readable Table1.mrt).",
    "NASA, 2026, « NASA Volunteers Double Known Population of Brown Dwarfs », communiqué "
    "de la NASA, science.nasa.gov/get-involved/citizen-science/nasa-volunteers-double-known-"
    "population-of-brown-dwarfs (chiffres : 200 000 volontaires, 16 ans de données, "
    "61 auteurs bénévoles sur 76).",
    "Projet Zooniverse : zooniverse.org/projects/marckuchner/backyard-worlds-planet-9 — "
    "interface de classification et description du projet.",
    "Blog du projet : blog.backyardworlds.org — billets « Results and Discoveries » "
    "(131 naines confirmées : 70 T + 61 L ; de l'ordre de 100 candidates Y dont 3 "
    "confirmées, chiffres antérieurs à 2026).",
    "Meisner, A. M., et al., 2024, « Cool Neighbors : Combining Artificial Intelligence and "
    "Citizen Science to Find Brown Dwarfs », <i>Citizen Science : Theory and Practice</i>, "
    "DOI 10.5334/cstp.737.",
    "Marocco, F., et al., 2021, « The CatWISE2020 Catalog », <i>Astrophysical Journal "
    "Supplement Series</i> — catalogue source des désignations et de la photométrie W1/W2.",
    "Kirkpatrick, J. D., et al., 2021 et 2024, compilations des naines brunes à 20 parsecs "
    "citée par Schneider et al. 2026 pour les relations magnitude-type et les voisins déjà "
    "publiés.",
    "Gaia Collaboration, 2023, Gaia DR3 ; 2MASS (Skrutskie et al. 2006) ; Pan-STARRS "
    "(Chambers et al. 2016) ; UKIDSS/UHS ; DES ; NSC DR2 — catalogues croisés dans la table "
    "de Schneider et al. 2026.",
    "The UltracoolSheet, bit.ly/UltraCoolSheet — compilation de référence des naines "
    "ultrafroides spectroscopiquement confirmées (2 930 objets de type L0 et plus tardifs, "
    "version citée par Schneider et al. 2026).",
    "Wikipedia, « Backyard Worlds » — éléments de contexte historique (lancement en "
    "février 2017, Marc Kuchner, portail Zooniverse).",
]
for r in refs:
    story.append(Paragraph(r.replace(' — ', '\u00A0— '), S['ref']))

# ---------------------------------------------------------------- build
doc = TocDocTemplate(
    OUT_BODY, pagesize=A4,
    leftMargin=MARGIN, rightMargin=MARGIN,
    topMargin=MARGIN + 0.35 * cm, bottomMargin=MARGIN,
    title=DOC_TITLE, author='Z.ai', creator='Z.ai',
    subject='Analyse des données publiques du projet Backyard Worlds: Planet 9')
doc.multiBuild(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK corps :', OUT_BODY)
