"""Rapport PDF — Backyard Worlds: Planet 9, analyse des donnees publiques.

Corps ReportLab (Template 07 Crystal Blue) + couverture HTML fusionnee ensuite.
Sortie intermediaire : data/rapport_body.pdf
"""
import hashlib
import json
import os
import re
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
FOOTER_AUTHOR = "Alexis Lopez — analyse de données, assistance Z.ai (GLM)"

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
S['toc1'] = ParagraphStyle('TOC1', fontName='FreeSerif', fontSize=10,
                           leading=15.5, textColor=TEXT_PRIMARY, leftIndent=22)
S['toctitle'] = ParagraphStyle('TOCTitle', fontName='FreeSerif', fontSize=19,
                               leading=24, textColor=HEADER_FILL, spaceAfter=14)
S['ref'] = ParagraphStyle('Ref', fontName='FreeSerif', fontSize=9.2, leading=11,
                         firstLineIndent=-18, leftIndent=18,
                         textColor=TEXT_PRIMARY, spaceAfter=1, alignment=TA_LEFT)
S['disc'] = ParagraphStyle('Disc', fontName='FreeSerif', fontSize=9,
                           leading=13.5, alignment=TA_JUSTIFY,
                           textColor=TEXT_PRIMARY, spaceAfter=0)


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


def sous_titre(story, text):
    story.append(CondPageBreak(5.0 * cm))
    story.append(heading(text, 1))
    story.append(Spacer(1, 2))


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
    """Le numéro affiché est celui du préfixe du fichier PNG (01_.., 12b_..) —
    le même que toutes les références croisées du projet (journaux, figures,
    préambule). Réparation du 15ᵉ tour : les trois dernières figures des tours
    précédents affichaient un double numérotage (« Figure 17 — Figure 16 — … »)
    parce que leurs légendes portaient un préfixe manuel en plus du compteur."""
    m = re.match(r"^(\d+[bc]?)_", png)
    num = m.group(1) if m else str(FIG_NO['count'] + 1)
    if num.isdigit():
        num = num.lstrip('0') or '0'
    FIG_NO['count'] += 1
    img = embed_image(os.path.join(FIG, png), AVAIL_W, max_h)
    cap = Paragraph(f'Figure {num} — {caption}', S['caption'])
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
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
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

# produits de la 2e/3e session (chapitre 10)
jw = pd.read_csv('/home/z/my-project/download/donnees/byw_y_jwst_cycle7_plan.csv',
                 encoding='utf-8-sig')

# ---------------------------------------------------------------- story
story = []

# ---- Sommaire (page i)
story.append(Paragraph('<b>Sommaire</b>', S['toctitle']))
toc = TableOfContents()
toc.levelStyles = [S['toc0'], S['toc1']]
toc.dotsMinLevel = 0
story.append(toc)
story.append(Spacer(1, 22))

# ---- Encadré de divulgation (tournée 6)
DISC_LINES = [
    "<b>Divulgation — production et origine de ce rapport.</b> Ce rapport et ses "
    "livrables (scripts Python, tables CSV, figures, documents PDF) ont été "
    "produits le 16 décembre 2026 avec l'assistance d'un agent d'intelligence "
    "artificielle (Z.ai, modèle GLM), à la demande et sous la direction du "
    "responsable du projet, à partir des données publiques de Schneider et al. "
    "2026 et des sources en ligne citées en références. L'intégralité de la "
    "chaîne de traitement est reproductible (scripts et données diffusés avec "
    "le rapport, dépôt Zenodo et GitHub publics). Le présent tour de révision "
    "(n° 15) intègre le recoupement Gaia DR4 (§ 10.4-10.5), les évaluations "
    "externes des 14 et 15 décembre et leurs corrections : qualification "
    "Medium/Large du budget JWST (75 h n'est pas un plafond mais une frontière "
    "de catégorie), contrôle de cohérence ETC reprisé (§ préparation), nature "
    "photométrique de la recherche Euclid de Žerjal et al. (§ 10.7), plan sol "
    "réconcilié avec DR4 (§ 10.5), « inédites » requalifié au vu des spectres "
    "SPHEREx existants (§ 10.3), et durcissement systématique du résultat DR4 "
    "(sous-échantillon propre, Lutz–Kelker, point zéro, sélection), et, propres "
     "au 11ᵉ tour : modélisation de la fonction de sélection Gaia (fig. 12c), "
     "prescription proche × 1,27 restreinte aux L0-L3 et recalibration lointaine "
     "retirée, rendement Y recalibré sur l'étalon-or SPHEREx (fig. 15), "
     "recoupements Honaker 2026b et UltraCoolSheet (§ 10.1), calendrier ESO "
     "corrigé (plan sol) et feuille de saisie ETC officiel (annexe A) — et, "
     "propres au 12ᵉ tour : modèle hiérarchique bayésien du rapport "
     "d<sub>phot</sub>/d<sub>Gaia</sub> avec erreurs de parallaxe propagées et "
     "cassure ajustée à 112 pc (fig. 16, § 10.9), amplitude publiée en "
     "intervalle × 1,12-1,28, note RNAAS conditionnelle à un spectre test, "
     "stratégie d'acquisition par snapshot NIRCam + pointage aveugle référencé, "
     "voie B portée à quatre époques phasées parallaxe (σ<sub>π</sub> ≈ 8 mas), "
     "liste spectroscopique resserrée à 15 cibles (budget 73,3 h), ancre ETC "
     "réparée (AB 24,5, conforme au repère JDox) avec budget de bruit par "
     "cible, calibration du rendement publiée (fiabilité + validation croisée, "
     "fig. 17), P(Y) par candidate régénérés (dérive du 9ᵉ tour corrigée), "
     "courriel de coordination à l'équipe Backyard Worlds, protocole "
     "d'anonymisation et plan de réduction/retrieval (§ 10.9) — et, propres au "
     "15ᵉ tour : re-sondage des portes des empilements (les catalogues Euclid "
     "DR1 MER Wide/Deep, les spectres SPHEREx DR1+QR3 au niveau des trames et "
     "le catalogue unTimely sont désormais publics sur IRSA avec DOI), veille "
     "interceptant le dépôt indépendant Essai (2026) — six UCD Euclid DR1 × "
     "CatWISE2020 recoupées 0/6 contre nos 3 086 et 0/6 contre tous les "
     "catalogues publics — et traque toujours vaine du catalogue "
     "Dominguez-Tagle+ 2026 (§ 10.12). "
    "<b>Auteur responsable : Alexis Lopez.</b>",
]
disc_inner = Table(
    [[Paragraph(l, S['disc'])] for l in DISC_LINES],
    colWidths=[AVAIL_W - 26])
disc_inner.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, -1), CARD_BG),
    ('BOX', (0, 0), (-1, -1), 1, ACCENT),
    ('LEFTPADDING', (0, 0), (-1, -1), 10),
    ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ('TOPPADDING', (0, 0), (-1, -1), 8),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
]))
story.append(disc_inner)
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
     "naines Y. Une session d'approfondissement prolonge ce panorama : les cibles y sont "
     "hiérarchisées, les candidates Y dotées d'un plan JWST aligné sur les cycles "
     "d'observation, les distances photométriques testées contre les parallaxes Gaia et "
     "les 120 ancrages parallactiques DR4 croisés avec le classement — qui se réorganise "
     "là où la distance photométrique dérape, et laisse paraître des candidates "
     "sous-naines (chapitre 10).")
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
     "potentielles). Les produits de la session d'approfondissement (chapitre 10) les "
     "complètent : classement des priorités spectroscopiques, compagnons et sous-naines "
     "candidates, plan JWST des candidates Y, recoupement Gaia DR4 et Monte-Carlo. "
     "Quatorze figures accompagnent le rapport dans le dossier <i>graphiques</i>.")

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
     "objets bleus ; l'arbitrage du 18ᵉ tour (§ 10.14) montre que le couple (µ, d_J = "
     "102 pc) est physiquement exclu — v_tan dépasserait la vitesse de libération locale "
     "(≈ 550 km/s) avec P = 0,97 : la distance réelle est plus petite, la lecture "
     "« sous-naine du halo » en sort renforcée, la « vitesse » disparaît. "
     "L'objet figure en bonne place dans la "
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
    # d J indisponible pour certaines rapides (J non mesuré) -> « n.d. »
    dJ = 'n.d.' if pd.isna(r['dist_J_pc']) else f"{r['dist_J_pc']:.0f}"
    fast_rows.append([
        'CWISE ' + r['nom'],
        f"{r['pm_total_mas_an']:.0f} ± "
        f"{((r['pm_ra_mas_an']*r['e_pm_ra'])**2 + (r['pm_dec_mas_an']*r['e_pm_dec'])**2)**0.5 / r['pm_total_mas_an']:.0f}",
        r['type_spectral'],
        f"{dJ} / {r['dist_W2_pc']:.0f}",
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
     "méthane et la vapeur d'eau. Toutes figurent dans la Table 1 avec un mouvement propre "
     "mesuré, de 150 à 1 202 mas/an : 21 comptent parmi les sources à mouvement "
     "confirmé du catalogue (celles que la Table 1 liste sans la note « significativité "
     "inférieure à 3σ ») et sept restent de faible significativité. L'une d'elles, "
     "CWISE J205435.40+582143.6, cumule les "
     "deux profils : deuxième objet le plus rapide du catalogue (1 202 mas/an), elle "
     "porte le mouvement confirmé le plus solide de la file — 12,6σ d'après le recalcul "
     "quadratique sur les valeurs publiées (unifié au 7ᵉ tour ; l'ancienne formule "
     "« norme / σ combiné » donnait 9,0σ). Le blog du projet recensait par ailleurs de "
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
     "distances et doivent être lues comme des estimations, pas des mesures — leur "
     "propagation explicite par Monte-Carlo fait l'objet du § 10.6, et le record "
     "de 910 km/s est arbitré au § 10.14 comme incompatibilité physique "
     "distance-photométrie.")
para(story,
     "Enfin, l'échantillon est <b>sélectionné de façon hétérogène</b> : flipbooks inspectés "
     "à la main, requêtes indépendantes de certains bénévoles, pré-sélection par "
     "apprentissage automatique — une diversité de méthodes qui maximise les découvertes "
     "mais interdit tout calcul de complétude. La sous-représentation du plan galactique, "
     "les 13 objets issus du catalogue de rejets de CatWISE2020 (note 1) et les 80 objets "
     "sans mouvement significatif (note 2) complètent le tableau des réserves.")

# ================================================================ 10. Pistes
chapter(story, '10. Pistes de suivi : priorités, sous-naines et candidats Y')
para(story,
     "Une session d'approfondissement prolonge l'analyse en produits concrets, tous "
     "recalculables depuis les données du catalogue : un classement des 3 006 "
     "candidates pour la spectroscopie, l'extraction des sous-échantillons remarquables "
     "(compagnons co-mobiles, binaires candidates, sous-naines), un plan d'observation "
     "des 28 candidates Y aligné sur le calendrier réel des cycles du JWST, un "
     "recoupement astrométrique inédit avec l'archive Gaia qui met les distances "
     "photométriques du catalogue à l'épreuve de parallaxes mesurées, et un dernier "
     "croisement : les parallaxes Gaia injectées dans le classement spectroscopique "
     "(22 en DR3 au 4ᵉ tour, 120 en DR4 au 9ᵉ), "
     "qui en éprouve la hiérarchie et exhume une population de candidates "
     "sous-naines cinématiquement chaudes. Deux ajouts ferment la session : une "
     "propagation Monte-Carlo des incertitudes de distance et de mouvement propre — "
     "vitesses tangentielles, file des sous-naines et stabilité du classement (§ 10.6) — "
     "et un point vérifié en ligne sur les grands relevés qui prendront le relais du "
     "suivi (Rubin/LSST, Euclid, SPHEREx — § 10.7).")

sous_titre(story, '10.1 Priorisation spectroscopique')
para(story,
     "Les 3 006 candidates à mouvement confirmé ont d'abord été confrontées à "
     "l'UltraCoolSheet v2.0 (juillet 2025), la compilation de référence d'environ "
     "4 000 naines ultra-froides spectroscopiquement confirmées, distribuée sur Zenodo. "
     "Le recoupement par désignation normalisée aboutit à <b>zéro objet connu</b> — ni "
     "parmi les 3 006 candidates L/T, ni parmi les 28 sources W2-only : le catalogue de "
     "Schneider et al. est entièrement nouveau en désignation, ce qui rejoint la "
     "revendication des auteurs d'avoir plus que doublé le recensement mondial des "
     "naines L, T et Y (2 930 objets avant publication). Une contre-vérification "
     "positionnelle dans SIMBAD (cônes de 8 secondes d'arc autour de 48 cibles clés : "
     "les 28 candidates Y, le top 10 du classement ci-dessous et les candidates Gaia "
     "à cinématique rapide) ne retourne elle aussi <b>aucun objet connu</b> (0 sur "
     "48) : le catalogue est neuf en position sur chacune des cibles sondées — un "
     "sondage ciblé, non exhaustif, qui complète sans la remplacer la preuve par "
     "désignation, laquelle porte sur l'intégralité des 3 086 lignes — détails dans "
     "<i>byw_simbad_verifications.csv</i>. Le recoupement positionnel du 11ᵉ tour "
     "(rayon 5″, UCS Main 3 890 objets et feuille « In Progress » 3 957, plus les "
     "200 spectroscopés de Honaker et al. 2026b) nuance à peine ce zéro : une "
     "seule ligne du catalogue tombe à 0,93″ d'un objet connu (J141329.72-270845.6 "
     "= PSO J213.3-027.3, naine L3 PS1) — <b>99,97 % du catalogue reste neuf</b>, "
     "et aucune cible clé (top 50, 28 Y, top 3 DDT, 15 chaudes) n'est touchée ; le "
     "seul recoupement Honaker (J110428.22+651320.0, L3 au spectre contre L6 en "
     "phototype) illustre au passage l'incertitude des phototypes. Détail : "
     "<i>byw_honaker_2026b_recoupement.csv</i>.")
para(story,
     "Chaque candidate reçoit ensuite un score composite — la moyenne de trois rangs "
     "centiles (proximité, mouvement propre, brillance W2) — qui favorise les objets "
     "à la fois proches, rapides et lumineux, c'est-à-dire ceux que les spectrographes "
     "au sol atteignent en un temps raisonnable. La cible n° 1 est <b>CWISE "
     "J073543.22−523512.6</b> (L8 estimé, 29 pc, 580 mas/an, W2 = 13,86) ; le top 50 "
     "compte 4 sources détectées par Gaia, 5 objets à moins de 25 pc et 40 à moins de "
     "40 pc. Le classement complet des 3 006 candidates — avec drapeaux Gaia et "
     "UltraCoolSheet — est livré dans <i>byw_priorites_spectroscopiques.csv</i>.")
figure(story, '09_priorites_spectroscopiques.png',
       "Priorisation spectroscopique : à gauche, l'espace distance × vitesse des "
       "candidates ; à droite, les quinze premières cibles du score composite (en bleu, "
       "celles dotées d'une parallaxe Gaia).")

sous_titre(story, '10.2 Sous-naines candidates et systèmes co-mobiles')
para(story,
     "L'extraction des tables LaTeX du papier (environnements « comovers ») livre deux "
     "sous-échantillons précieux, appariés au catalogue sans une seule perte. D'une "
     "part, 28 compagnons co-mobiles d'étoiles primaires plus massives (28/28) et les "
     "18 composantes de 9 candidates binaires larges de naines ultra-froides (18/18) : "
     "des systèmes où la parallaxe de la primaire suffit à contraindre l'âge et la "
     "masse du compagnon. D'autre part, 18 candidates sous-naines de faible "
     "métallicité, repérées par une vitesse tangentielle estimée supérieure à "
     "200 km/s — dont 3 au-delà de 300 km/s, jusqu'à ≈ 910 km/s pour le record de "
     "mouvement propre CWISE J133928.30−513546.8, dont la couleur bleutée (W1−W2 = "
     "1,30 pour un type T3,5) accrédite l'origine halo — le 18ᵉ tour (§ 10.14) "
     "arbitre cette valeur comme une incompatibilité distance-photométrie "
     "plutôt qu'une vitesse réelle, sans infirmer la candidature sous-naine.")
para(story,
     "Cette file prolonge une veine déjà occupée : Burgasser et al. (2025) ont "
     "confirmé par spectroscopie des sous-naines froides découvertes via Backyard "
     "Worlds et en ont déduit des métallicités pauvres — nos 18 candidates "
     "cinématiques s'ajoutent à ce même espace de découverte et s'en distinguent "
     "en restant des candidates non encore spectroscopées (sans recoupement avec "
     "leurs listes, conformément au § 10.1) : la spectroscopie au sol du § 10.5 et "
     "le plan de suivi associé en constituent l'arbitre naturel.")
para(story,
     "La figure 10 croise ces diagnostics : la queue cinématique de l'échantillon, les "
     "couleurs atypiques des sous-naines candidates — plus bleues que la séquence des "
     "naines de champ, un indice classique de métallicité faible — et la géométrie des "
     "systèmes co-mobiles primaires-compagnons. Les listes correspondantes sont livrées "
     "dans <i>byw_compagnons_binaires.csv</i> et <i>byw_sous_naines_candidates.csv</i>.")
figure(story, '10_sous_naines_et_binaires.png',
       "Sous-échantillons remarquables : cinématique du catalogue (gauche), couleurs "
       "atypiques des candidates sous-naines (centre, record de mouvement cerclé) et "
       "systèmes co-mobiles (droite).")

sous_titre(story, '10.3 Candidats Y : un plan JWST aligné sur les cycles')
para(story,
     "Un plan d'observation ne vaut que s'il respecte le calendrier du télescope. Au "
     "14 décembre 2026, le cycle 5 du JWST court jusqu'au 30 juin 2027 ; le cycle 6, "
     "dont l'appel a été publié le 20 juillet 2026, a clôturé ses dépôts le 30 "
     "septembre 2026 — échéance déjà passée —, ses programmes retenus seront annoncés "
     "mi-fin mars 2027 et ses observations se dérouleront du 1<sup>er</sup> juillet 2027 "
     "au 30 juin 2028. La prochaine échéance ouverte aux nouvelles propositions est "
     "donc le <b>cycle 7</b> : appel attendu vers juillet 2027, dépôt vers fin "
     "septembre-octobre 2027, observations du 1<sup>er</sup> juillet 2028 au 30 juin "
     "2029. En parallèle, le temps discrétionnaire du directeur (DDT) se demande à tout "
     "moment pour des programmes courts et urgents — typiquement une quinzaine "
     "d'heures au plus : c'est la seule voie d'accès aux fenêtres de 2027.")
para(story,
     "Le champ de regard du télescope impose une élongation solaire comprise entre "
     "85° et 135°, ce qui donne à chaque cible deux fenêtres annuelles — environ "
     "100 jours cumulés près du plan écliptique, une visibilité quasi continue près des "
     "pôles écliptiques. Le calcul des fenêtres pour la période GO du cycle 7 "
     "(1<sup>er</sup> juillet 2028 – 30 juin 2029, éphéméride solaire analytique précise "
     "à 0,01°) confirme que les 28 candidates possèdent toutes au moins une fenêtre "
     "d'au moins 7 jours : de ≈ 100 jours pour les plus proches du plan écliptique à "
     "239 jours pour CWISE J165935.77+753821.4, à 80° de latitude écliptique. Le "
     "tableau 3 détaille les six premières cibles dans les deux voies d'accès ; le plan "
     "complet des 28 candidates est livré dans <i>byw_y_jwst_cycle7_plan.csv</i>.")
y_rows = []
for _, r in jw.head(6).iterrows():
    premiere = str(r['fenetres_go_cycle7']).split(' ; ')[0]
    premiere = premiere.split(' (')[0]
    y_rows.append([
        str(int(r['rang'])),
        'CWISE ' + str(r['nom_catwise']),
        f"{r['W2_mag']:.2f}",
        f"{r['pm_total_mas_an']:.0f}",
        f"{r['pm_signif_sigma']:.1f}",
        'oui' if bool(r['mouvement_confirme']) else 'non',
        f"{int(r['jours_ddt_2027'])} j",
        premiere,
        f"{int(r['jours_go_cycle7'])} j",
    ])
data_table(story,
           ['N°', 'Désignation CatWISE', 'W2', 'µ (mas/an)', 'σ PM', 'Mvt conf.',
            'DDT 2027', 'Première fenêtre GO Cycle 7', 'Total C7'],
           y_rows, [0.05, 0.24, 0.07, 0.09, 0.06, 0.08, 0.09, 0.25, 0.07],
           caption="Six premières candidates Y du classement et leurs fenêtres "
                   "d'observabilité dans les deux voies d'accès (élongation solaire "
                   "85°–135°, fenêtres d'au moins 7 jours). Mouvements propres tirés de "
                   "la Table 1 de Schneider et al. 2026, significativités recalculées "
                   "(formule quadratique par composante) à partir des valeurs publiées ; "
                   "« Mvt conf. » suit la note de la Table 1 (sans note « < 3σ ») ; les "
                   "six premières sont toutes sur la voie A.",
           aligns=['c', 'l', 'c', 'c', 'c', 'c', 'c', 'c', 'c'])
para(story,
     "La lecture de la Table 1 corrige une interprétation erronée des versions "
     "précédentes de ce rapport — l'erreur repérée par l'évaluation externe qui a "
     "motivé ce tour de révision. Les 28 candidates W2-only ne sont pas dépourvues de "
     "mouvement propre : toutes 28 en ont une mesure dans la Table 1, entre 150 et "
     "1 202 mas/an, et 21 d'entre elles — celles que la Table 1 liste sans la note "
     "« significativité inférieure à 3σ » — comptent parmi les 3 006 candidates à "
     "mouvement confirmé (CWISE J205435.40+582143.6 : 1 202 mas/an, significativité "
     "unifiée 12,6σ — formule quadratique de l'article —, deuxième objet le plus "
     "rapide du catalogue). Précision d'honnêteté : la significativité recalculée à "
     "partir des valeurs arrondies publiées, avec la formule quadratique par "
     "composante de l'article, confirme le drapeau de la Table 1 pour les 21 "
     "candidates de la voie A (toutes ≥ 3σ, de 3,0 à 12,6σ ; un état antérieur de "
     "ce rapport citait « 12/21 » — chiffre obtenu avec l'ancienne formule « norme / "
     "σ combiné », qui sous-estime la significativité ; l'écart, repéré par "
     "l'évaluation externe, est corrigé ici et documenté). Sept seulement restent de "
     "faible significativité (1,4-3,0σ recalculés ; note 2 de la Table 1, colonne "
     "« faible_mouvement » du fichier W2-only). Cette inversion "
     "renverse la stratégie : un mouvement propre significatif exclut de fait les "
     "quasars et les galaxies rouges — une source extragalactique est immobile — donc "
     "le préalable d'imagerie ne s'impose pas pour elles. D'où un plan à deux voies. "
     "<b>Voie A</b> — les 21 candidates confirmées vont directement à la spectroscopie "
     "NIRSpec G395H/F290LP (fente fixe S200A1, R ≈ 2 700, 2,87–5,14 µm — la fente "
     "étroite du précédent GO-2124, la fente large S1600A1 étant réservée aux sources "
     "brillantes et aux séries temporelles BOTS), le réglage "
     "éprouvé sur les naines Y par les programmes du cycle 1 GO-2124 (12 naines T "
     "tardives et Y) et 2302 (PI Cushing) ; chaque visite de ≈ 2,5 h vise un rapport "
     "signal-bruit d'environ 100 par élément de résolution (2 h sur source d'après le "
     "modèle photonique calibré du dossier de préparation). <b>Voie B</b> — les 7 "
     "candidates de faible significativité conservent le chemin en deux temps : deux "
     "époques NIRCam F444W espacées d'au moins 90 jours mesurent le mouvement propre "
     "— par différence avec la position CatWISE 2015,40 de la découverte, qui sert "
     "d'époque d'ancrage sur une base de 12,6 ans — et écartent tout contaminant, "
     "avant toute spectroscopie. La parallaxe, elle, n'est séparée du mouvement "
     "propre qu'au prix d'une troisième époque : l'ancre CatWISE la fournit déjà, "
     "mais avec une précision limitée (≈ 150-250 mas) — <b>la troisième époque "
     "NIRCam est donc en baseline</b> (7 × 3 époques, ≈ 0,6 h par époque : la "
     "parallaxe est un objectif ferme du programme, pas une option). Les trois "
     "premières cibles du classement, toutes trois à mouvement confirmé, peuvent "
     "justifier une demande DDT 2027 (≤ 15 h) qui devancerait le cycle 7 — le "
     "modèle de rendement ci-dessous désigne en priorité J194046.45+804155.2, "
     "J181011.19+654319.0 et J195303.00+770413.4 (les trois candidates les plus "
     "brillantes de la file ; l'argument DDT, recalibré au 11ᵉ tour, n'est plus un "
     "rendement Y — P(Y) 0,13-0,23 à la limite stricte — mais l'extrême rougeur "
     "W2-only, unique à ces mouvements propres ; fenêtres DDT 2027 de "
     "217 à 365 jours ; trois spectres NIRSpec ≈ 11 h charges comprises), d'autant "
     "que la seule fenêtre qui se referme vraiment est spectroscopique et à 3-5 µm : "
     "SPHEREx livre déjà des naines froides à basse résolution (Rustamkulov et al. "
     "2026 ; Cepeda-Arroita & Rebolo 2026 — dont 3 de nos 28 candidates), sans "
     "pouvoir typer ; Euclid DR1 et LSST DR1 ne voient pas, elles, les sources "
     "W2-only. Aucune des 28 n'est répertoriée (§ 10.1 : 0/28 UltraCoolSheet, 0/48 "
     "cônes SIMBAD) et l'écran MAST a été repassé en tenant compte des mouvements "
     "propres réels — "
     "les positions CatWISE2020 datent de l'époque MJD 57170 (mai 2015) et les cibles "
     "se déplacent de 2 à 17 secondes d'arc d'ici 2029, d'où des cônes "
     "d'interrogation élargis — "
     "confirmant l'absence d'observation JWST pointée sur les candidates criblées "
     "(quelques visées HST fortuites, sans rapport avec nos sources ; détails "
     "dans le dossier de préparation). « Zéro doublon JWST » ne vaut pas « jamais "
     "observées » : trois candidates portent un spectre SPHEREx public basse "
     "résolution (Cepeda-Arroita & Rebolo 2026 : J010951 T8, J162509 Y0 — n° 19 du "
     "plan —, J194325 Y0) ; 24 des 28 restent sans aucun spectre, et toutes sans "
     "spectre R ≈ 2 700.")
para(story,
     "Combien de naines Y attendre, vraiment ? Plutôt qu'un empilement de "
     "« potentiellement », un modèle de rendement transparent chiffre l'attente "
     "(<i>byw_y_rendement_modele.csv</i>) : l'observable est la limite basse de "
     "couleur W1−W2 (2,47 à 3,63 — la couleur vraie lui est supérieure, W1 "
     "n'étant pas détecté) ; une sigmoïde calée sur les repères de la littérature "
     "(T8-T9 : W1−W2 ≈ 2,0-2,4 ; naines Y de WISE : ≈ 2,6-3,8 ; Cushing et al. "
     "2011, Kirkpatrick et al. 2019) convertit cette limite en probabilité. "
     "Résultat au modèle du tour 9 : <b>13 candidates Y probables</b> (P ≥ 0,70), "
     "<b>8 Y/T tardives à trancher par spectroscopie</b> (0,50 ≤ P < 0,70) et "
     "<b>7 T tardives probables</b> (P < 0,50) — un rendement attendu de "
     "<b>18 naines Y sur 28</b> présenté comme plancher (la censure du 10ᵉ tour "
     "le portait à 21). <b>Le 11ᵉ tour invalide cette calibration.</b> Recalibrée "
     "par maximum de vraisemblance sur l'étalon-or externe de Cepeda-Arroita & "
     "Rebolo 2026 (22 naines Y confirmées en littérature + 534 T5-T9.5 de la même "
     "sélection, couleurs CatWISE mesurées — données DOI 10.5281/zenodo.24527431), "
     "la sigmoïde migre du centre 2,9 au centre <b>4,07 [3,95-4,25]</b> : dans la "
     "plage des limites de nos candidates (W1−W2 = 2,5-3,7), l'ancien modèle "
     "surtestimait P(Y) d'un facteur 3-6 (0-13 % observés contre 37-79 % prédits). "
     "Le rendement recalculé tombe à <b>2 [0-6] à la limite stricte</b> et remonte "
     "avec la censure W1 — inévitable, W1 n'étant pas détecté à ~19,8 pour des "
     "W2 ≥ 16 : <b>4 à +0,2 mag d'excès, 6 à +0,4, 9 à +0,6, 12 à +0,8, 15 à "
     "+1,0</b> (figure 15). Le « plancher 18 » est retiré : ce n'était pas un "
     "plancher. Le rendement honnête des 28 W2-only est <b>2-12 selon la censure, "
     "sans exclure 0</b> ; le tri individuel par couleur ne résiste pas non plus "
     "(les 13 « probables » du tour 9 retombent pour la plupart sous P = 0,5). "
     "L'argument du programme se déplace donc : ces sources restent les plus "
     "rouges et les plus rapides jamais criblées (W1 non détecté à 19,8, "
     "mouvements jusqu'à 1 202 mas/an), et la calibration externe donne P(Y) > "
     "50 % dès W1−W2 ≥ 3,7 — la borne haute de nos limites : chaque spectre "
     "tranche, sans promesse de nombre. La validation du tour 10 sur 3 objets "
     "typés SPHEREx est elle-même relativisée : les auteurs n'attendent que ~6 "
     "vraies naines Y parmi leurs 15 candidates typées Y par le fit basse "
     "résolution. Une faible métallicité rougit aussi W1−W2 : c'est précisément "
     "la spectroscopie demandée qui tranche.")
figure(story, '15_rendement_y_calibration.png',
       "Calibration du modèle de rendement Y sur l'échantillon externe complet de "
       "Cepeda-Arroita & Rebolo 2026. À gauche, la fraction de naines Y observée "
       "par bande de couleur W1−W2 (étalon-or : 22 Y littérature contre 534 "
       "T5-T9.5) contre les courbes des modèles tour 9 (gris, centre 2,9) et "
       "recalibré (bleu, centre 4,07) : l'ancien modèle surtestimait P(Y) d'un "
       "facteur 3-6 dans la plage utile. À droite, le rendement recalculé des 28 "
       "candidates W2-only en fonction de l'excès de couleur au-delà de la limite "
       "(bande : IC 90 %) : 2 [0-6] à la limite, 4-12 pour des excès réalistes "
       "(+0,2 à +0,8) — l'ancien « plancher 18 » est retiré.",
       max_h=340)
figure(story, '11_y_jwst_cycles.png',
       "Fenêtres d'observabilité des 28 candidates Y dans les deux voies d'accès : à "
       "gauche, les fenêtres 2027 réservées au temps discrétionnaire du directeur "
       "(quand une urgence le justifie) ; à droite, celles de la période GO du cycle 7 "
       "(1er juillet 2028 – 30 juin 2029), accessibles à la prochaine échéance de "
       "dépôt. En bleu, les 21 candidates à mouvement confirmé d'après la Table 1 "
       "(voie A, spectroscopie directe) ; en orange, les 7 à significativité "
       "inférieure à 3σ (voie B, imagerie à trois époques d'abord — la "
       "parallaxe en baseline). La ligne "
       "pointillée sépare les deux voies.",
       max_h=340)
para(story,
     "Ce plan est décliné en une ébauche de proposition GO Cycle 7 — argumentaire "
     "scientifique, cibles classées, budget de temps à deux voies (A : 21 spectres "
     "NIRSpec ≈ 52,5 h ; B : 7 × 3 époques NIRCam ≈ 12,6 h, troisième époque en "
     "baseline ; C : suivi spectroscopique de 3 candidates B confirmées ≈ 7,5 h ; "
     "D : option MIRI F770W sur les trois plus rouges ≈ 3,6 h, hors demande ; "
     "<b>total demandé ≈ 73,3 h au 12ᵉ tour</b> — liste resserrée à 15 cibles "
     "avec snapshots d'acquisition, voie B à quatre époques phasées et "
     "contingence —, calendrier de dépôt et exigences du double "
     "anonymat — livrée séparément dans "
     "<i>proposition_jwst_cycle7_brouillon.pdf</i> (version anglaise : "
     "<i>proposition_jwst_cycle7_en_draft.pdf</i>), prête à être adaptée à l'appel "
     "attendu à l'été 2027. Le dossier <i>preparation_phase1_etc_apt_mast.pdf</i> en "
     "consigne la phase de préparation : écran MAST conscient des mouvements propres, "
     "estimations photoniques pré-ETC et cibles prêtes à importer dans APT — "
     "mouvements propres renseignés à l'époque du catalogue.")

sous_titre(story, '10.4 Recoupement Gaia DR4 : parallaxes contre distances photométriques')
para(story,
     "IRSA et le service TAP VizieR — les portes d'entrée habituelles de CatWISE et de "
     "NEOWISE — restent muets depuis l'environnement d'analyse ; c'est l'archive Gaia de "
     "l'ESA qui a répondu, elle, aux requêtes TAP — l'occasion d'un test que la table de "
     "Schneider et al. ne permet pas seule : elle ne conserve de Gaia que la "
     "photométrie G, BP, RP de 177 objets, sans les paramètres astrométriques. En "
     "réinterrogeant l'archive par cônes de 2 secondes d'arc autour des désignations "
     "propagées à l'epoch 2016,0 avec les mouvements propres de la Table 1, 171 de ces "
     "candidates retrouvent leur source <b>Gaia DR4</b> — parallaxe, erreur, mouvement "
     "propre, RUWE et drapeau de fiabilité astrométrique — sans discordance "
     "photométrique (|ΔG| inférieur à 0,2 ; séparation médiane 0,29\") ; les mouvements "
     "propres DR4 et CatWISE concordent (résidu médian 6 mas/an ; 118 des 120 "
     "parallaxes significatives à moins de 30 mas/an) : l'association n'est pas un "
     "alignement fortuit.")
para(story,
     "DR4 multiplie par 5,5 le nombre d'ancrages utilisables : <b>120 parallaxes "
     "significatives à au moins 3σ</b> (102 à 5σ, 69 à 8σ) contre 22 en DR3, le rapport "
     "signal sur bruit gagnant un facteur 1,49 (erreurs médianes de 1,08 à 0,73 mas). "
     "Le résultat DR3 se confirme et se précise : <b>deux régimes</b>. À 120 pc et moins "
     "(102 ancrages), le rapport d phot./d Gaia vaut <b>0,89</b> (intervalle 68 % "
     "0,88-0,94) — un décalage réel, puisque l'intervalle exclut 1,0 : même proches, "
     "les distances photométriques sous-estiment de l'ordre de 11 %. Au-delà de "
     "120 pc (18 ancrages), le rapport tombe à <b>0,50</b> (0,48-0,55), soit une "
     "sous-estimation d'un facteur 2. Ce résultat ne doit rien à des parallaxes "
     "marginales : il est stable en coupant à 5σ (0,90 et 0,45) comme à 8σ (0,89 et "
     "0,45). Les 18 lointaines sont en outre cinétiquement chaudes (11 d'entre elles "
     "dépassent 100 km/s, médiane 109 km/s) et trop brillantes pour leur type "
     "(M_G médiane 14,9 contre 16,7 aux proches) — la signature attendue de sous-naines "
     "pauvres en métaux. Un contre-exemple avertit toutefois : CWISE J192402.12+181726.0 "
     "passe de 16,94 ± 3,36 mas (DR3) à 2,50 ± 2,72 mas (DR4), soit de 59 à 400 pc — et "
     "74 % des 120 ancrages portent le drapeau « unreliable astrometry » de DR4, "
     "presque tous à G supérieur à 20,5. <b>Le durcissement systématique du 10ᵉ tour "
     "montre pourtant que les deux régimes ne sont pas des artefacts de drapeau</b> : "
     "sur les 31 ancrages sans drapeau (26 % de l'échantillon), les 23 proches donnent "
     "un rapport médian 0,79 [IC 90 % : 0,72-0,87] et les 8 lointaines 0,48 "
     "[0,40-0,63] — les deux intervalles excluent l'unité ; un Monte-Carlo Lutz–Kelker "
     "(prior de densité uniforme) déplace à peine le régime proche (0,79) et renforce "
     "le lointain (0,41), un point zéro ± 0,02 mas déplace les médianes de moins de "
     "0,001, et le découpage des régimes s'opère sur la distance Gaia. Restent deux "
     "limites assumées : les ancrages sont un sous-échantillon sélectionné — des L "
     "précoces optiquement brillantes (87 % de types L0-L3 contre 33 % du catalogue ; "
     "G de 19,2 à 21,2), les seules que Gaia détecte —, et l'astrométrie à cette "
     "magnitude reste fragile : la spectroscopie seule tranchera entre sous-naines "
     "et artefacts.")
para(story,
     "Les 120 lignes sont livrées dans <i>byw_gaia_dr4_parallaxes.csv</i> et la figure "
     "12 en résume le diagnostic ; la table DR3 (<i>byw_gaia_dr3_parallaxes.csv</i>) est "
     "conservée pour la trace du tour précédent. La démonstration est faite, aussi, que "
     "d'autres jeux de données restent exploitables depuis cet environnement : l'archive "
     "Gaia en tête ; l'interface classique VizieR, restaurée fin novembre 2026 sur ses "
     "miroirs (CfA Harvard, IDIA, China-VO), répond de nouveau — le catalogue de "
     "Schneider et al. n'y est d'ailleurs pas encore référencé à la date de rédaction —, "
     "et tout catalogue diffusé sur Zenodo reste exploitable, comme l'UltraCoolSheet "
     "recoupée au § 10.1.")
figure(story, '12b_gaia_dr4.png',
       "Distances photométriques du catalogue contre distances parallactiques Gaia DR4 "
       "(120 candidates appariées à au moins 3σ ; cercles gris : parallaxes non "
       "significatives exclues). À gauche, parallaxe DR4 contre parallaxe DR3 : les "
       "ancrages se déplacent peu. À droite, rapport d phot./d Gaia en fonction de la "
       "distance — deux régimes nets, 0,89 sous 120 pc et 0,50 au-delà.")
para(story,
     "<b>Le 11ᵉ tour modélise la fonction de sélection elle-même</b> (suggestion "
     "de l'évaluation indépendante du 15/12) — trois compléments à la lecture "
     "précédente. <b>(1) Le gap 0,89/0,79 est un effet de drapeau.</b> Les 79 "
     "ancrages proches portant le drapeau « unreliable astrometry » ont un "
     "rapport médian 0,95 [0,91-0,97], les 23 propres 0,786 [0,77-0,84] : "
     "l'échantillon complet est tiré vers 1 par des parallaxes DR4 non fiables "
     "(à G > 20,5, presque toutes), et le chiffre à calibrer est le "
     "sous-échantillon propre. <b>(2) La prescription du régime proche passe de "
     "× 1,12 à × 1,27 [1,19-1,30]</b> — médiane de 1/propre, 1/Lutz-Kelker et "
     "1/postérieur (ci-dessous) — et elle est <b>restreinte aux types calibrés "
     "L0-L3</b> à d phot. < 120 pc : les ancrages sont à 87 % des L0-L3, les "
     "relations magnitude-type des T et Y n'ont aucun ancre parallaxique dans "
     "l'échantillon, et les candidates T/Y proches ne sont donc plus rescalées "
     "(données marquées, pas corrigées). <b>(3) Le « facteur 2 » du régime "
     "lointain est dominé par la sélection.</b> Un posterior bayésien par ancre "
     "— vraisemblance gaussienne en parallaxe × prior galactique exponentiel "
     "(échelle testée 150-600 pc, effet < 0,02) × fenêtre Gaia G ≤ 21 (coupure "
     "douce 0,35 mag, M_G pris photométrique pour ne pas réintroduire la grandeur "
     "calibrée) — remonte le rapport lointain de 0,50 à 0,59 [0,48-0,60] ; mieux "
     ": une simulation Malmquist d'une population de naines L de champ <b>sans "
     "aucun décalage intrinsèque des distances photométriques</b> (séquence "
     "M_G(spt) du § 10.6, dispersion σ_M testée 0,5-1,2 mag, prior galactique) "
     "reproduit le rapport observé au-delà de 120 pc — 0,60 à σ_M = 0,8, 0,44 à "
     "1,2, contre 0,50 observé — avec une surbrillance médiane simulée de −1,1 à "
     "−1,8 mag contre −1,6 mesuré sur les 18 lointaines. <b>La recalibration "
     "× 2 des ancrages lointains, appliquée aux tours 9-10, est retirée</b> : "
     "la sélection Gaia suffit à expliquer leur sous-brillance apparente, leurs "
     "distances Gaia font foi, et la spectroscopie seule tranche leur nature. "
     "Le « facteur 2 » reste un fait empirique de l'échantillon observé, mais "
     "c'est une description sous sélection, pas une calibration défendable — "
     "la figure 12c résume le diagnostic.")
figure(story, '12c_fonction_selection.png',
       "Fonction de sélection Gaia et origine du « facteur 2 ». À gauche, "
       "l'horizon de détection : G prédit = M_G + 5·log₁₀(d/10 pc) pour quatre "
       "magnitudes absolues typiques ; seules les sources sous la limite G = 21 "
       "obtiennent une parallaxe — au-delà de 120 pc, Gaia ne voit que les objets "
       "sur-brillants. À droite, rapport d phot./d Gaia des 120 ancrages (bleu : "
       "sans drapeau ; gris : drapeau DR4) contre la simulation d'une population "
       "de champ sans décalage intrinsèque (orange : σ_M = 0,8 mag ; pointillé : "
       "1,2 mag) : la sélection seule reproduit le régime lointain.")

sous_titre(story, '10.5 Les 120 parallaxes croisées avec le classement spectroscopique')
para(story,
     "Dernier test, le plus direct : que devient le classement du § 10.1 quand on y "
     "substitue, pour les 120 candidates à parallaxe DR4 significative, la distance "
     "parallactique Gaia à la distance photométrique ? Les trois critères du score — "
     "proximité, mouvement propre, brillance W2 — sont recalculés sur la colonne "
     "modifiée, les 2 886 autres candidates gardant leurs valeurs, puis les 3 006 "
     "scores sont reclassés. <b>Correction du 17ᵉ tour</b> : la substitution des "
     "tours 4 à 9 portait un bug d'alignement d'index — les 120 distances Gaia "
     "étaient appliquées aux 120 premières <i>lignes</i> du classement (dont 11 "
     "ancrages seulement), pas aux ancrages ; les chiffres publiés jusque-là "
     "(94 progressent, 23 reculent, écart médian 28) étaient des artefacts de "
     "ce bug, repérés par la 5ᵉ évaluation (§ 3.3) et corrigés à la source "
     "(substitution par nom, <i>tour9_classement_dr4.py</i>). Le verdict "
     "corrigé est physiquement cohérent avec les deux régimes : <b>86 des 120 "
     "ancrages reculent, 33 progressent, 1 reste en place</b>, pour un écart "
     "médian de 225 places et un maximum de 1 756 — 89 des 120 étant plus "
     "lointaines en Gaia qu'en photométrie, leur proximité se dégrade. "
     "<b>Extension du 18ᵉ tour</b> : le balayage des 2 915 candidates "
     "restantes (§ 10.14) ajoute 10 ancrages ≥ 3σ, tous des L proches ; sur "
     "les 130 ancrages, 91 progressent, 38 reculent, 1 reste stable "
     "(médiane 228), le top 100 passant de 14 à 23 ancrages. Les "
     "bascules extrêmes concentrent l'anomalie déjà connue : "
     "J213116.50-125010.1 (700<sup>e</sup> → 2 456<sup>e</sup>), "
     "J010004.35-494635.9 (402<sup>e</sup> → 1 900<sup>e</sup>) et "
     "J011705.60-482856.9 (454<sup>e</sup> → 1 392<sup>e</sup>) s'effondrent "
     "parce que leurs distances photométriques étaient sous-estimées d'un "
     "facteur 2,5 à 5,6 ; à l'inverse, les deux ancrages que Gaia rapproche "
     "gagnent leurs places — J155825.01-311041.1 (118<sup>e</sup> → "
     "47<sup>e</sup> ; 64 pc annoncés, 47 mesurés) et J092222.06-323423.2 "
     "(113<sup>e</sup> → 36<sup>e</sup> ; 64 pc, 45 mesurés). Conséquence "
     "pratique : le classement doit utiliser les distances Gaia partout où "
     "elles existent — la version corrigée fait foi "
     "(<i>byw_parallaxes_classement_spt.csv</i>) — ; le top 100 gagne 5 "
     "membres parmi les ancrages (6 → 11), et le top 500 en perd 8 (40 → 32) : "
     "la priorisation des ancrages très discordantes relève désormais de la "
     "file « métallicité », pas du score de proximité.")
kpi_row(story, [
    ('225', 'écart de rang médian (places)'),
    ('1 756', 'bascule maximale (places)'),
    ('86 / 33 / 1', 'reculent / progressent / stables'),
    ('15', 'candidates à v_tan > 100 km/s'),
])
para(story,
     "Le croisement avec la classification spectrale confirme les deux populations du "
     "§ 10.4. Les 102 ancrages proches (120 pc et moins) ont des magnitudes absolues G "
     "de 15,3 à 18,3 (médiane 16,7), conformes à la séquence des naines L de champ, une "
     "vitesse tangentielle médiane de 40 km/s et une distance photométrique en accord "
     "avec la parallaxe (rapport médian 0,89). Les 18 lointaines (plus de 120 pc) sont "
     "trop brillantes pour leur type : M_G médiane 14,9 (de 12,8 à 15,7), soit environ "
     "1,8 magnitude de moins que leurs congénères proches de types pourtant "
     "semblables ; 11 d'entre elles dépassent 100 km/s (médiane 109 km/s), et leur "
     "distance photométrique dérape en apparence d'un facteur 2 (rapport médian "
     "0,50) — un écart que la fenêtre Gaia G ≤ 21 reproduit seule (§ 10.4, "
     "fig. 12c) : leurs distances Gaia font foi, la spectroscopie tranche.")
para(story,
     "Trois candidates concentrent l'anomalie, avec un rapport d phot./d Gaia "
     "inférieur à 0,4 : CWISE J011705.60−482856.9 (L1,5 : 69 pc annoncés contre 174 "
     "mesurés, à 187 km/s), CWISE J213116.50−125010.1, le cas limite — une « L6 » que "
     "Gaia place à 224 pc — parallaxe à 9,2σ, mouvement propre de 136 mas/an, RUWE de "
     "1,03 — mais dont la magnitude absolue tombe à 13,5, trois magnitudes de trop "
     "pour une naine L6 de champ — et CWISE J010004.35−494635.9 (L5,5 : 39 pc annoncés "
     "contre 107 mesurés), qui rejoint la file sans être cinétiquement chaude.")
disc_rows = [
    ['CWISE J011705.60−482856.9', 'L1,5', '69 → 174', '187', '0,40'],
    ['CWISE J213116.50−125010.1', 'L6', '40 → 224', '144', '0,18'],
    ['CWISE J010004.35−494635.9', 'L5,5', '39 → 107', '59', '0,36'],
]
data_table(story,
           ['Désignation', 'Type phot.', 'd phot. → d Gaia (pc)',
            'v_tan (km/s)', 'Rapport d phot./d Gaia'],
           disc_rows, [0.30, 0.12, 0.22, 0.16, 0.20],
           caption="Les trois candidates dont la distance photométrique dérape d'un "
                   "facteur supérieur à 2,5 — deux cinétiquement chaudes, la troisième "
                   "à confirmer par spectroscopie.",
           aligns=['l', 'c', 'c', 'c', 'c'])
para(story,
     "Deux lectures, toutes deux instructives. Ou bien ces objets sont des sous-naines "
     "de faible métallicité — disque épais ou halo, comme le suggèrent leurs vitesses — "
     "dont les couleurs décalées piègent les relations magnitude-type calibrées sur le "
     "disque mince : type photométrique surestimé, distance photométrique fausse. Ou "
     "bien l'astrométrie Gaia dérive pour ces sources très rouges de magnitude G 19 à "
     "21, au bord de ses capacités — et DR4 donne des deux côtés : il confirme les "
     "deux régimes et la cinématique chaude, mais signale 74 % de son échantillon "
     "comme astrométriquement non fiable. Dans les deux cas la réponse est "
     "spectroscopique : les candidates à v_tan > 100 km/s forment une file "
     "« métallicité » dédiée qui complète le classement du § 10.1 — leur fort "
     "mouvement propre les y maintient, quand bien même le score de proximité "
     "les relègue désormais (J011705.60−482856.9 : 454<sup>e</sup> → "
     "1 392<sup>e</sup>, +938 places) — et qui rejoint les 18 "
     "candidates sous-naines repérées au § 10.2 par extrapolation cinématique. Le "
     "détail des 120 ancrages — rangs avant/après, magnitudes absolues, drapeaux — est "
     "livré dans <i>byw_parallaxes_classement_spt.csv</i>. Concrètement : les deux "
     "anomalies les plus extrêmes — J011705.60−482856.9 (187 km/s, parallaxe 20,1σ) "
     "et J213116.50−125010.1 (la « L6 » que Gaia place à 224 pc, RUWE 1,03) — "
     "deviennent les <b>cibles n° 1 du plan sol</b> : un seul spectre GNIRS/FIRE ou "
     "X-shooter tranche sous-naine pauvre en métaux contre artefact, et c'est "
     "là, bien plus qu'un recalcul de rangs, le progrès réel que l'analyse peut "
     "livrer.")
figure(story, '13_parallaxes_classement.png',
       "Les 120 parallaxes DR4 croisées avec le classement. À gauche, rang initial "
       "contre rang recalculé : la plupart des ancrages reculent (au-dessus de la "
       "diagonale — cohérent avec d_Gaia > d_phot pour 89/120), les discordantes "
       "s'effondrent (annotées). Au centre, "
       "distribution de l'écart absolu de rang (médiane 225). À droite, rapport des "
       "distances en fonction de la distance parallactique : deux régimes, 0,89 sous "
       "120 pc et 0,50 au-delà.")

# ---------------------------------------------------------------- 10.6 MC
sous_titre(story, '10.6 Monte-Carlo : robustesse des chiffres sous incertitude')
mc = json.load(open('/home/z/my-project/data/mc_summary.json', encoding='utf-8'))
mc_sn = mc['sous_naines']
mc_cl = mc['classement']
para(story,
     "Distances photométriques à ± 30 %, mouvements propres porteurs de leurs "
     "erreurs : plutôt que de le répéter en guise de réserve (chapitre 9), ce tour "
     "propage explicitement ces incertitudes par simulation Monte-Carlo. Pour "
     "chacune des 3 006 candidates à mouvement confirmé, 10 000 tirages recombinent "
     "une distance log-normale de facteur multiplicatif 1,30 à 1σ (σ_ln = 0,26, "
     "c'est-à-dire ± 30 % en écart relatif approximatif) et un mouvement "
     "propre gaussien par composante, puis recalculent la vitesse tangentielle. La "
     "table complète — percentiles p16/p50/p84 et probabilité de dépasser 200 km/s — "
     "est livrée dans <i>byw_vtan_montecarlo.csv</i>.")
kpi_row(story, [
    (f"{mc_sn['P_sup200_ge_090']}/18", 'sous-naines robustes (P > 200 km/s ≥ 0,90)'),
    (f"{mc_sn['P_sup200_ge_050']}/18", 'sous-naines maintenues à 50 %'),
    (f"{mc_cl['spearman_median']:.3f}", 'Spearman classement nominal vs tirages'),
    (f"{mc_cl['top50_conserve']}/50", 'cibles du top 50 conservées'),
])
mc_rows = []
for nom, d in list(mc_sn['detail'].items())[:6]:
    mc_rows.append([
        'CWISE ' + nom,
        f"{d['v_tan_nominal']:.0f}",
        f"{d['v_tan_p16']:.0f}",
        f"{d['v_tan_p84']:.0f}",
        f"{d['P_vtan_sup_200']:.2f}".replace('.', ','),
    ])
data_table(story,
           ['Sous-naine candidate', 'v_tan nominale (km/s)', 'p16', 'p84',
            'P(v_tan > 200)'],
           mc_rows, [0.34, 0.20, 0.15, 0.15, 0.16],
           caption="Les six sous-naines candidates les plus rapides après tirages "
                   "Monte-Carlo (10 000 échantillons par objet) ; l'intervalle p16-p84 "
                   "englobe systématiquement le seuil de 200 km/s pour les cas "
                   "marginaux, jamais le signe du diagnostic pour les records.",
           aligns=['l', 'c', 'c', 'c', 'c'])
para(story,
     "Trois enseignements. D'abord, la file des 18 candidates sous-naines du § 10.2 "
     "résiste : aucune ne voit sa probabilité de dépasser 200 km/s tomber sous 0,52, "
     f"et {mc_sn['P_sup200_ge_090']} d'entre elles — jusqu'au record de la zone, "
     "J133928.30−513546.8 (910 km/s nominaux, intervalle p16-p84 de 688 à 1 202 ; "
     "arbitré au § 10.14 : la borne photométrique est physiquement incompatible, "
     "la distance est surestimée) — "
     "restent au-dessus du seuil dans au moins 90 % des tirages. Ensuite, la frontière "
     "est nette : parmi les 32 candidates nominativement entre 150 et 200 km/s, une "
     "seule franchit le seuil avec une probabilité d'au moins 50 % — le seuil ne "
     "fabrique pas de faux positifs. Enfin, le classement spectroscopique du § 10.1 "
     "est stable : sur 2 000 rééchantillonnages distance + mouvement propre, la "
     f"corrélation de Spearman entre classement nominal et classement tiré vaut "
     f"{mc_cl['spearman_median']:.3f} en médiane (entre {mc_cl['spearman_p5']:.3f} et "
     f"{mc_cl['spearman_p95']:.3f} à 90 %), l'écart de rang médian reste "
     f"{mc_cl['drang_median']:.0f} places sur 3 006 et {mc_cl['top50_conserve']} des "
     "50 premières cibles conservent leur place au classement médian. Autrement dit : "
     "les incertitudes déplacent des objets à la marge, mais ne redistribuent pas la "
     "science.")
para(story,
     "Deux réserves, relevées par l'évaluation externe, sont assumées ici. La "
     "première est une circularité partielle : les 18 sous-naines sont sélectionnées "
     "à v_tan > 200 km/s, et le Monte-Carlo confirme en partie la sélection qui "
     "l'alimente. La deuxième : le tirage log-normal ± 30 % ne capture pas le biais "
     "systématique documenté aux § 10.4-10.5 (distances photométriques "
     "sous-estimées d'un facteur ≈ 2 au-delà de 120 pc, 0,89 en deçà). Un scénario "
     "dédié y répond (<i>mc_biais_2026.json</i>) : sous la correction × 2,0 — le "
     "facteur du régime lointain, non le × 2,25 provisoire du tour précédent — "
     "appliquée aux seules candidates sélectionnées au-delà de 120 pc (3/18), les "
     "18/18 restent au-dessus de 200 km/s : dans le sens documenté, le biais renforce "
     "la sélection ; au stress inverse (toutes distances divisées par deux, scénario "
     "non documenté), 2/18 seulement survivraient. Le statut « sous-naine » dépend "
     "donc bien de l'échelle des distances : c'est l'ancrage Gaia DR4 (§ 10.4-10.5) et "
     "la spectroscopie au sol qui en sont l'arbitre, non le Monte-Carlo seul — "
     "d'autant que la majorité (15/18) est sélectionnée à moins de 120 pc, hors du "
     "régime du biais.")
figure(story, '14_montecarlo_vtan_scores.png',
       "Propagation Monte-Carlo des incertitudes. À gauche, distribution des "
       "corrélations de Spearman entre classement nominal et classement de chacun des "
       "2 000 tirages. Au centre, rang nominal contre rang médian des tirages (le "
       "top 50, en orange, reste compact autour de la diagonale). À droite, "
       "probabilité que chaque sous-naine candidate dépasse 200 km/s, en fonction de "
       "sa vitesse nominale ; la couleur code le percentile p16.")

# ---------------------------------------------------------------- 10.7 relevés
sous_titre(story, '10.7 Le relais des grands relevés : LSST, Euclid, SPHEREx')
para(story,
     "Les auteurs désignent LSST, Roman, Euclid et SPHEREx comme les instruments de la "
     "prochaine décennie pour exploiter l'héritage du catalogue. Un point vérifié en "
     "ligne le 14 décembre 2026 précise où en sont les trois premiers. <b>Rubin/LSST</b> "
     "a officiellement commencé sa campagne de dix ans le 29 juin 2026 ; le flux "
     "d'alertes vers les courtiers est ouvert en temps réel depuis le 24 février 2026, "
     "l'aperçu « Early Data Preview 2 » est public depuis le 27 juillet 2026 et le "
     "complément (images par visite et images différenciées) est attendu dès le "
     "15 décembre 2026. Pour le catalogue, l'enjeu est optique : les naines L — et les "
     "plus brillantes des T — seront mesurées en ugrizy au fil des visites répétées, "
     "fournissant astrométrie et photométrie multi-époques ; les 3 006 positions et "
     "dates du catalogue (§ 3) servent d'éphémérides directes pour ces recoupements. "
     "La démonstration en est déjà faite : Honaker et al. (2026) ont fouillé les "
     "produits précoces de LSST (Data Preview 1) — 89 candidates UCD dont 17 "
     "inédites, et plus de 17 000 objets attendus du Data Preview 2 — en recoupant "
     "les catalogues connus (UltracoolSheet comprise). "
     "Les candidates Y, elles, resteront invisibles : trop froides pour l'optique.")
para(story,
     "<b>Euclid</b> vient de franchir un jalon : après la publication rapide Q1 "
     "(19 mars 2025, champs profonds) et Q2 (24 juin 2026, dont le relevé du bulbe "
     "galactique), la première livraison de données proprement dite — « DR1 "
     "Foundation » — est sortie le 12 novembre 2026, la DR1 complète est attendue "
     "mi-2027 et la DR2 en mars 2029. La preuve de concept est déjà là : le numéro "
     "spécial d'<i>A&amp;A</i> du 30 juin 2026 (41 articles sur Q1) comprend une "
     "recherche d'ultrafroides dans les trois champs profonds — Žerjal et al. (2026), "
     "une <b>recherche photométrique</b> (correction du 10ᵉ tour : les spectres NIR "
     "font l'objet d'un travail distinct) — qui livre <b>5 306 "
     "candidates UCD</b> ; la chaîne spectroscopique est déjà là aussi : "
     "Dominguez-Tagle et al. (2026) confirment spectroscopiquement plus de 760 UCD "
     "des spectres DR1 (400 naines T, 600 découvertes nouvelles, 2 naines Y connues). "
     "Son imageur VIS (0,55 µm) et son spectrographe "
     "proche infrarouge NISP (1 à 2 µm, R ≈ 250) couvrent le domaine où les naines L "
     "rayonnent encore : photométrie homogène, spectres basse résolution et, à terme, "
     "parallaxes pour la partie australe de l'échantillon — mais là encore, les "
     "sources W2-only, dont l'énergie émerge au-delà de 3 µm, échappent à ses "
     "bandes.")
para(story,
     "<b>SPHEREx</b>, lancé le 11 mars 2025, a bouclé sa première carte spectrale du "
     "ciel entier en décembre 2025 ; sa première livraison (DR1) est disponible depuis "
     "le 12 novembre 2026 sur l'archive IRSA — un cube spectral tout ciel de "
     "102 canaux de 0,75 à 5 µm. C'est le seul des trois relevés à couvrir la fenêtre "
     "3-5 µm où les candidates Y émergent. Sa profondeur ponctuelle annoncée (5σ) "
     "va de 19,5 à 19,9 AB sous 3,8 µm, mais tombe à 17,8-18,8 AB au-delà — nos 28 "
     "candidates, à ≈ 18,6-19,9 AB vers 4,4 µm, sont donc au bord ou au-delà de la "
     "limite ; les plus brillantes restent atteignables en empilant les passages "
     "répétés, et le cube sert au minimum de référence tout ciel pour les couleurs et "
     "les non-détections. Ce n'est plus une promesse : la séquence de 37 naines L à Y "
     "proches (L0-Y4, 2 500-250 K) observée par SPHEREx est publiée (Rustamkulov et al. "
     "2026), méthane, dioxyde et monoxyde de carbone à l'appui, et l'équipe estime à des "
     "milliers les naines proches déjà couvertes par ses spectres R ≈ 40-100. "
     "L'espace est déjà occupé : l'atlas spectrophotométrique SUDA (1 675 "
     "ultrafroides, 0,75-5 µm ; arXiv:2604.26771) et l'étude de la diversité "
     "atmosphérique des analogues de géantes froides par SPHEREx (arXiv:2608.08908) "
     "précèdent quiconque. Pour les "
     "naines L et T de l'échantillon, en revanche, "
     "SPHEREx fournira un premier spectre faible résolution pour chacune — un filet "
     "spectroscopique de secours en attendant le JWST. La synergie est dans l'ordre : "
     "LSST et Euclid mesurent (astrométrie, photométrie), SPHEREx typifie à basse "
     "résolution (spectres 0,75-5 µm), le JWST tranche (§ 10.3) — et le sol prépare "
     "les métallicités (§ 10.5). <b>L'horizon de nouveauté, précisé au 10ᵉ tour, est "
     "asymétrique</b> : Euclid DR1 (mi-2027) et LSST DR1 (2028) caractériseront les "
     "naines L/T du catalogue (Dominguez-Tagle et al. 2026 : 760 UCD déjà confirmés "
     "dans DR1), mais les candidates Y W2-only leur échappent — leur énergie émerge "
     "au-delà de 3 µm ; la seule fenêtre qui se referme est donc spectroscopique et "
     "à 3-5 µm, où SPHEREx est déjà actif : Rustamkulov et al. (2026) livrent 37 "
     "naines L0-Y4, Cepeda-Arroita & Rebolo (2026) confirment spectroscopiquement "
     "296 naines T5-Y (452 nouvelles, dont 3 de nos 28 candidates), et l'atlas SUDA "
     "précède quiconque — avec la résolution R ≈ 40-130 en moins : c'est l'argument "
     "de la voie DDT 2027 du § 10.3, et de la complémentarité R ≈ 2 700 du JWST. "
     "L'équipe Backyard Worlds, elle, publie son propre suivi (Honaker et al. 2026b : "
     "81 nouvelles découvertes spectroscopiques, 23 pauvres en métaux, couleurs "
     "synthétiques Roman) et Roman ajoutera ses couleurs : le terrain bouge sous "
     "nos pas — déposer vite (Zenodo/GitHub publics) et demander le temps sont "
     "désormais des impératifs de calendrier, pas de comfort.")

# ---------------------------------------------------------------- 10.8 note
sous_titre(story, '10.8 Cap sur une publication ciblée : projet de note de recherche')
para(story,
     "Le croisement Gaia DR4 (§ 10.4-10.5) constitue un résultat autonome et "
     "publiable : 120 ancrages parallactiques inédits pour ce catalogue, deux régimes "
     "empiriques (0,89 — 0,79 sur les seuls ancrages propres — sous 120 pc, et 0,50 "
     "au-delà : un facteur 2 que la sélection Gaia reproduit seule), 15 candidates à "
     "cinématique chaude "
     "mesurée, et la mise en évidence d'un décalage de ~21-27 % sur les ancrages "
     "propres du régime "
     "réputé fiable. Pour donner à ce résultat sa forme publiable, un <b>projet de "
     "note de recherche</b> (Research Note, en anglais, brouillon de travail) est "
     "livré avec ce tour : <i>draft_note_rnaas_gaia_dr4_en.pdf</i> — les 120 ancrages, "
     "les deux régimes et la file « métallicité » — positionné explicitement par "
     "rapport à Burgasser et al. (2025), dont la voie spectroscopique complète notre "
     "voie astrométrique. Le brouillon est en outre <b>conforme au format RNAAS</b> : "
     "1 498 mots références comprises (limite 1 500), résumé de 143 mots "
     "(réserve 150), une table unique (la prescription à deux régimes — les ancrages "
     "restant dans les CSV publiés) et la première personne du singulier, selon les "
     "règles officielles de la revue.")

# ---------------------------------------------------------------- 10.9
sous_titre(story, '10.9 Douzième tour : hiérarchie bayésienne, acquisition et plan de réduction')
para(story,
     "La troisième évaluation indépendante (16 décembre 2026) demandait de "
     "réconcilier l'amplitude du résultat DR4, de traiter l'acquisition de "
     "cibles W2-only, d'étendre la voie B et de livrer un plan de réduction. "
     "<b>(1) Modèle hiérarchique bayésien</b> (tour12_hierarchical.py, emcee, "
     "320 marcheurs, graine 20261216) : chaque ancre porte sa parallaxe DR4 "
     "et son erreur dans la vraisemblance à travers une distance latente ; "
     "la population du rapport est lognormale par régime, la <b>cassure est "
     "ajustée</b> (a priori uniforme 60-200 pc) et les ancrages drapeautés "
     "portent un décalage propre estimé. Résultats : facteur proche "
     "<b>× 1,25 [1,19-1,31]</b> sur la population propre — réconciliant le "
     "plein échantillon (× 1,12) et Lutz-Kelker (× 1,28), publiés comme "
     "l'intervalle <b>× 1,12-1,28</b> — ; cassure <b>112 pc [100-124]</b> (le "
     "seuil fixe de 120 pc des tours 9-11 est validé a posteriori, il tombe "
     "dans l'intervalle 68 %) ; décalage des drapeautées × 1,18 [1,12-1,24] "
     "(leurs parallaxes se comportent comme si elles étaient biaisées hautes, "
     "comme le drapeau « unreliable astrometry » le prévient) ; dispersion "
     "intrinsèque τ ≈ 0,25. La note RNAAS devient <b>conditionnelle</b> : "
     "soumission différée jusqu'à un spectre test (GNIRS 2027B sur J011705 "
     "ou J213116, ou spectres d'archives de l'équipe Backyard Worlds — "
     "courriel de coordination préparé, non envoyé), l'anecdote Honaker "
     "(J110428 : L3 au spectre "
     "contre L6 en phototype, n = 1) pointant dans le sens de la lecture "
     "sous-naine.")
figure(story, '16_hierarchique_dr4.png',
       "Modèle hiérarchique bayésien du rapport "
       "d<sub>phot</sub>/d<sub>Gaia</sub> (tour 12) : données et modèle à deux "
       "régimes ajusté, posterior de la cassure, amplitude réconciliée. Les "
       "erreurs de parallaxe sont propagées par construction ; le seuil fixe "
       "de 120 pc des tours précédents tombe dans l'intervalle 68 % de la "
       "cassure ajustée.")
para(story,
     "<b>(2) Acquisition de cibles et voie B.</b> Les 28 sources W2-only "
     "n'ont aucune contrepartie optique/proche-IR : la WATA (F110W/F140X) "
     "est impossible et les positions prédites portent 0,6-1,8 pouce à "
     "2028-2029. La solution retenue : <b>snapshot NIRCam F444W + pointage "
     "aveugle référencé</b> — 67 mas de pointage télescope (Sohn 2026), "
     "~40 mas de rappel Gaia DR4 (≥ 10 références par champ, médiane 32, "
     "vérifié par requête d'archive), ≥ 93 % de capture par visite, une "
     "revisite de contingence budgétée ; l'alternative WATA-CLEAR "
     "(précédent WISE 0855, Luhman et al. 2024) sera testée dans l'ETC "
     "officiel. La voie B passe à <b>quatre époques phasées sur le facteur "
     "de parallaxe</b> (tour12_parallax_epochs.py) : σ<sub>π</sub> ≈ 8 mas, "
     "5 degrés de liberté, parallaxe à 4-12σ pour une naine Y à 10-30 pc. "
     "La liste spectroscopique du 12ᵉ tour était resserrée aux 15 premières "
     "du modèle de couleur recalibré (exception documentée : J162509, Y0 "
     "indiquée par SPHEREx, incluse malgré P(Y) = 0,03 ; symétriquement "
     "J010951, T8 au spectre, exclue malgré P(Y) = 0,18) pour tenir 73,3 h "
     "sous la frontière Medium/Large de 75 h alors crue ; <b>le 17ᵉ tour "
     "rétablit les 21 cibles confirmées</b> : le barème des cycles 1-3 était "
     "périmé — depuis l'appel du cycle 6 (JDox, publié 20/07/2026, consulté "
     "le 16/12/2026), Medium couvre > 50–≤ 130 h (accès exclusif 12 mois, "
     "5 pages) — d'où un budget total de <b>91,9 h</b> avec snapshots et "
     "contingence (95,5 h avec l'option MIRI), toujours en catégorie "
     "Medium (> 50–≤ 130 h) : les 6 cibles sacrifiées l'avaient été pour rien.")
para(story,
     "<b>(3) ETC et calibration.</b> L'ancre du tour 10 (« S/N = 10 à "
     "AB 22,1 en 10 ks, ~2 mag sous JDox ») est réparée : elle provenait "
     "d'une loi S/N ∝ F·√t appliquée hors du domaine limité par la source ; "
     "l'équation complète donne <b>AB 24,5 en 10 ks, conforme au repère "
     "JDox</b> — le budget de bruit par cible est publié "
     "(byw_bruit_par_cible.csv) et la DDT citait des flux périmés "
     "(39-69 µJy → 28,5-50,1 µJy corrigés). La calibration du rendement est "
     "publiée : diagramme de fiabilité, validation croisée 5-folds (AUC "
     "hors échantillon 0,916, pas de surajustement) et P(Y) régénérés dans "
     "byw_y_rendement_modele.csv, qui portait encore les valeurs du 9ᵉ tour "
     "(dérive corrigée). <b>(4) Réduction et retrieval</b> : pipelines "
     "calwebb (spec2/spec3 pour NIRSpec, image2/image3 + TweakReg pour "
     "NIRCam), typage par indices de bandes recoupés sur les grilles "
     "Sonora, retrieval de classe petitRADTRANS validé sur spectres "
     "simulés, livraison publique des produits. <b>(5) Coordination</b> : "
     "le courriel à l'équipe Backyard Worlds (Schneider, Faherty, "
     "Kirkpatrick, Meisner) est livré — offre de co-signature, état des "
     "spectres non publiés, coordination du suivi ; la DDT est refondée "
     "sur l'argument « pilote de validation du modèle de rendement » "
     "(1 [0-3] Y attendues sur le trio le plus rouge), plus « course à la "
     "priorité ».")
figure(story, '17_calibration_rendement.png',
       "Calibration publiée du modèle de rendement Y (tour 12) : "
       "diagramme de fiabilité sur l'étalon-or Cepeda-Arroita & Rebolo 2026, "
       "validation croisée 5-folds (AUC hors échantillon 0,916), sigmoïde "
       "recalibrée et 28 candidates. L'ancien modèle (tour 9) surtestimait "
       "P(Y) d'un facteur 3-6 dans la plage 2,5-3,7.")

# ================================================================ 10.10
sous_titre(story, '10.10 Treizième tour : quatrième évaluation, chiffres vérifiés à la source')
para(story,
     "Une quatrième évaluation indépendante (16 décembre 2026, examen du corpus "
     "dans son état du 10ᵉ tour — son décompte « dix tours » vient du LISEZMOI "
     "d'alors) relevait onze faiblesses et six suggestions. Sept faiblesses "
     "étaient déjà traitées par les 11ᵉ-12ᵉ tours (flux DDT, ancre ETC, "
     "acquisition, cassure ajustée, restriction aux types calibrés, textes "
     "périmés, coordination) ; <b>quatre restaient ouvertes et sont corrigées "
     "ici, chaque valeur étant reprise à la source</b>. "
     "<b>(1) RUWE médian du noyau 7</b> (plan sol, tableau 1) : annoncé à 1,07, "
     "le recalcul depuis byw_gaia_dr4_parallaxes.csv donne une médiane de "
     "1,035 — publié <b>1,04</b> ; les valeurs individuelles du tableau étaient "
     "exactes, seule la médiane divergeait. "
     "<b>(2) J192402.12+181726.0</b> : l'erreur de parallaxe DR3 (±3,36 mas) "
     "avait été copiée depuis la DR4 (±2,72) — requête d'archive Gaia ESA "
     "(TAP, source_id 4515423019506414592) : DR3 16,941 ± 3,355 mas ; "
     "DR4 2,468 ± 2,721 mas ; corrigé ici, dans la note RNAAS et dans la "
     "réponse du tour 9 — la chute « 59 → 400 pc » était et reste réelle, "
     "seule l'erreur affichée était fausse. "
     "<b>(3) Direction du biais W2</b> : l'ancien décalage +3,0 "
     "<b>surestimait</b> les flux d'environ 37 % — la correction vers +3,34 les "
     "réduit de 27 % (rapport des flux 0,73) — le dossier de préparation "
     "disait l'inverse ; corrigé. "
     "<b>(4) Figure 1</b> : les graduations s'arrêtaient à T8 alors que les "
     "bâtons s'étendaient jusqu'à la limite du catalogue — lu de l'extérieur "
     "comme des bins « T10/T11 » ; le catalogue ne dépasse pas T9,5 "
     "(38 objets entre T8,5 et T9,5, aucun au-delà) : les axes des figures 1 "
     "et 4 sont gradués jusqu'à « T9,5 », la limite du dictionnaire. "
     "Une passe de cohérence croisée (tour13_coherence.py) reprend chaque "
     "chiffre clé des sept documents — trio DDT 28,5/36,7/50,1 µJy et S/N "
     "80-106, budget 73,3 h, médianes DR4, intervalle ×1,12-1,28, cassure "
     "112 pc : 23 contrôles passent. La suggestion « science gratuite » "
     "(empilements SPHEREx DR1 / NEOWISE / Euclid DR1) est <b>différée et "
     "inscrite au journal</b> comme action à part entière ; les dépôts Zenodo "
     "v12 (10.5281/zenodo.25254331) à v15 horodatent publiquement hypothèses "
     "et code — un horodatage, pas un pré-enregistrement au sens strict : "
     "l'archive ayant été déposée après examen des données et des produits "
     "SPHEREx, le mot est retiré (17ᵉ tour ; le concept DOI "
     "10.5281/zenodo.25227975 pointe toujours sur la dernière version).")

# ================================================================ 10.11
sous_titre(story, '10.11 Quatorzième session : les empilements « science gratuite » exécutés (suggestion P4)')
para(story,
     "La suggestion P4 de la quatrième évaluation — « science gratuite avant le TAC : "
     "empilements SPHEREx DR1, NEOWISE, Euclid DR1 » — avait été différée sur décision "
     "de l'auteur et inscrite au journal comme chantier séparé (13ᵉ tour) ; elle est "
     "exécutée ce 16 décembre 2026. Les portes d'entrée officielles restent muettes "
     "depuis l'environnement d'analyse (IRSA pour SPHEREx DR1 et la base NEOWISE "
     "single-exposure ; l'archive Euclid ESA pour DR1-Foundation, § 10.4) : l'empilement "
     "passe donc par les produits dérivés publics — le jeu de données Cepeda-Arroita & "
     "Rebolo (2026 ; DOI 10.5281/zenodo.24527431), l'atlas SUDA (Tu et al. 2026 ; DOI "
     "10.5281/zenodo.20659257) — et par le miroir VizieR de CfA-Harvard (catalogue "
     "fusionné Euclid Q1 du champ EDF-N, II/388 ; candidates UCD de Žerjal et al. 2026 "
     "et Mohandasan et al. 2026 ; catalogue AllWISE II/328). Chaque association est "
     "consciente du mouvement propre : les positions sont propagées entre époques avec "
     "les PM de la Table 1, et le recoupement Cepeda contrôle les désignations nom à "
     "nom.")
para(story,
     "<b>SPHEREx DR1 (produits dérivés).</b> Sur les 3 086 candidates de la table "
     "(3 006 confirmées + 80 sans mouvement), <b>251</b> sont recoupées : 123 dans le "
     "catalogue de recherche de Cepeda-Arroita & Rebolo (2026) — autant de types "
     "spectraux basse résolution GRATUITS, de T4 à Y1, dont <b>12 candidates typées "
     "Y0/Y1</b> (J025232, J062038, J094402, J113556, J114242, J164910, J181134, "
     "J205339, J212520, J221713 et les deux déjà documentées J162509, J194325) — deux "
     "d'entre elles gagnent au passage une confirmation de mouvement indépendante "
     "(J114242 : pm_sig 5,3 ; J113556 : 2,3) — 127 récupérations de nos propres objets "
     "dans leur liste de naines « connues » (toutes à désignation BYW26/CWISE : zéro "
     "doublon externe, l'écran de duplication tient), et 1 dans SUDA. Les écarts type "
     "SPHEREx − phototype du projet (n = 123) valident systématiquement le phototypage "
     "W2 : médiane +0,5 sous-type, 80/123 dans ±1, 108/123 dans ±2 — l'anecdote "
     "Honaker (J110428, L3 contre L6) cesse d'être un cas isolé et devient une "
     "statistique de bord T/Y ; <b>123 spectres SPHEREx à 102 canaux sont livrés</b> "
     "(byw_spherex_spectres_recoupes/). La voie A du Cycle 7 reste intacte : les "
     "seules cibles spectroscopiques recoupées (J162509, J194325) sont l'exception "
     "documentée et sa jumelle, et le trio DDT n'a pas de spectre gratuit — personne "
     "n'a préempté la science JWST.")
para(story,
     "<b>Euclid (base Q1).</b> L'empreinte Q1 couvre <b>62 candidates</b> (49 EDF-S, "
     "10 EDF-F, 3 EDF-N), dont J181011 — la W2-only du trio DDT. Résultat négatif "
     "décisif : <b>0/62</b> dans les 5 306 candidates UCD photométriques de Žerjal "
     "et al. (2026) comme dans les 201 UCD analysés de Mohandasan et al. (2026) — les "
     "recherches UCD d'Euclid sont aveugles à nos mobiles, même brillants : la "
     "fenêtre de nouveauté défendue au § 10.7 en sort renforcée. Dans le catalogue "
     "fusionné EDF-N (II/388/mer1), J181011 présente une contrepartie à 0,76 seconde "
     "d'arc de la position propagée à 2024 : source <b>ponctuelle</b> (Diffmu −1,31), "
     "non détectée en VIS (> ~27 AB), Y = 24,33 / J = 22,96 / H = 23,58 AB ; Y est "
     "conforme au gabarit moyen Y0-Y1 de Cepeda-Arroita & Rebolo mis à l'échelle du "
     "W2 CatWISE à +0,08 mag près, J et H en excès de 0,7-0,9 mag ; le résidu à la "
     "trajectoire PM est de 0,73 seconde d'arc (≈ 1,8σ des erreurs CatWISE × Euclid) "
     "et l'époque impliquée par la position le long de la trajectoire (2023,3) est "
     "celle des visites Q1 ; l'alignement fortuit reste ~7 %. Cette contrepartie est "
     "consignée comme <b>piste, sans statut de preuve</b> — l'hypothèse d'un objet de "
     "fond n'est pas exclue par les seules couleurs, et seule la spectroscopie tranche "
     "(cap maintenu). Les deux autres candidates EDF-N tombent hors couverture "
     "effective du champ servi (cônes vides à 30 secondes d'arc), et EDF-S/EDF-F "
     "attendent une archive accessible.")
para(story,
     "<b>NEOWISE (deux époques WISE).</b> La pile single-exposure 2014-2024 reste à "
     "faire quand IRSA répondra ; l'empilement exécutable empile AllWISE (II/328, "
     "époque 2010,66) sur CatWISE2020 (2015,40) pour les 163 cibles prioritaires (28 "
     "W2-only, 15 métallicité, top-120 spectroscopique) : <b>129 matches fiables</b> "
     "à moins de 2,5 secondes d'arc de la position reculée par PM (22 voisins de fond "
     "exclus, 12 non-détectées à l'époque précoce). Huit W2-only gagnent une ancre "
     "2010,66 — dont J181011 (0,56 seconde d'arc, W2 17,15 contre 16,92 : ΔW2 "
     "+0,23), une confirmation précoce indépendante du mobile — tandis que J194046 et "
     "J195303, près de la limite AllWISE, n'y sont pas détectées (cohérent). La "
     "distribution des ΔW2 (médiane −0,03, MAD 0,04) montre des <b>flux stables "
     "entre époques</b> : les budgets ETC et DDT reposent sur des sources calmes ; "
     "deux cas à |ΔW2| > 0,5 (J004151, −0,65 ; J162600, +1,16) sont consignés pour "
     "vérification (variabilité ou confusion), pas comme résultats. Les colonnes "
     "pmRA/pmDE d'AllWISE sont non fiables pour ces sources faibles et mobiles (PSF "
     "étalée) : le test valable est la cohérence position/PM, qui passe.")
figure(story, "18_empilements_science_gratuite.png",
       "Les trois empilements « science gratuite » du 16/12/2026 : (A) les "
       "123 types SPHEREx gratuits contre les phototypes du projet ; (B) la contrepartie "
       "Euclid Q1 de J181011 face aux gabarits T9 et Y0-Y1 ; (C) la stabilité ΔW2 des deux "
       "époques WISE. Détails et méthodes : journal_empilements_science_gratuite_2026-12-16.pdf.")
para(story,
     "Conséquences pour les dossiers d'observation : le cap « seule la spectroscopie "
     "type » sort renforcé (aucune de nos cibles clés n'a été préemptée), le rendement "
     "recalibré du 12ᵉ tour reste l'étalon (les types SPHEREx Y0/Y1 basse résolution "
     "portent l'avertissement des auteurs eux-mêmes), et la file Y du catalogue "
     "s'étoffe de 12 candidates basse résolution à confirmer — un vivrier pour les "
     "cycles futurs, pas pour le Cycle 7 déjà bouclé. Fichiers : "
     "byw_spherex_dr1_empilement.csv, byw_euclid_q1_empilement.csv, "
     "byw_allwise_empilement.csv, les 123 spectres SPHEREx, figure 18, scripts "
     "tour14_*.py (sondes, empilements, figure) et JSON data/tour14_*.json.")

# ================================================================ 10.12
sous_titre(story, '10.12 Quinzième session : les suites des empilements — re-sondage et veille')
para(story,
     "Les suites inscrites au journal du 14ᵉ tour — re-sonder IRSA (pile NEOWISE "
     "2014-2024), l'archive Euclid ESA (champs EDF-S/EDF-F) et la sortie du "
     "catalogue spectroscopique DR1 de Dominguez-Tagle et al. (2026) — sont exécutées "
     "le même 16 décembre 2026. Le re-sondage utilise cette fois de vraies requêtes "
     "ADQL en POST : le « muet » du 14ᵉ tour sur l'archive Euclid ESA était la "
     "réponse normale (404) d'un serveur TAP à un GET sans paramètres — la porte "
     "n'était pas muette, elle avait migré vers le portail COSMOS et l'Euclid Data "
     "Space (accès sur compte). IRSA, lui, reste injoignable depuis l'environnement "
     "d'analyse (DNS résolu, connexion TCP filtrée : contrainte d'environnement, "
     "§ 10.4), et le miroir VizieR de CfA n'a ingéré aucun catalogue UCD nouveau. "
     "Mais la veille établit un fait qui change la donne : <b>les produits attendus "
     "sont désormais publics sur IRSA</b> — catalogues Euclid DR1 MER Wide et Deep "
     "Survey (DOI 10.26131/IRSA673 et 10.26131/IRSA675), spectres SPHEREx DR1 et "
     "QR3 au niveau des trames (10.26131/IRSA678 et 10.26131/IRSA662), catalogue "
     "unTimely 2010-2020 (10.26131/IRSA580). Les trois suites différées ne "
     "dépendent plus d'aucune livraison à venir : seulement d'un environnement "
     "joignant IRSA.")
para(story,
     "<b>La veille intercepte un concurrent daté.</b> Le dépôt indépendant Essai "
     "(2026) — « Six Ultracool Dwarf Candidates from ESA Euclid DR1 and "
     "CatWISE2020 », DOI 10.5281/zenodo.25244354, publié le 15/12/2026 — tire six "
     "candidates UCD du catalogue MER Wide d'Euclid DR1 (~2 052 deg²) recoupées à "
     "CatWISE2020, avec spectres SPHEREx regroupés et contrôle T7 publié. Le "
     "recoupement du projet (byw_essai2026_recoupement.csv, rejouable) vérifie "
     "ces six candidates contre notre table et quatre catalogues publics de "
     "référence : <b>0/6</b> dans nos 3 086 — donc aussi dans les 28 W2-only, les "
     "15 métallicité, le top-120 et les 62 de l'empreinte Q1 —, <b>0/6</b> dans "
     "Cepeda-Arroita & Rebolo (recherche et naines connues), SUDA et UltracoolSheet "
     "v2.1.0, l'entrée la plus proche étant à 229 secondes d'arc : nos files restent "
     "inviolées, et la revendication de nouveauté de l'auteur tient contre tous nos "
     "jeux. L'espace des paramètres qu'il mine (W2 16,4-17,2 ; mouvements propres "
     "80-236 mas/an) est exactement celui de notre file Y : l'argument DDT « fenêtre "
     "qui se referme » (§ 10.7, § 10.11) gagne sa preuve datée qu'un chercheur "
     "indépendant publie déjà dans cette fenêtre, au rythme d'une note RNAAS.")
para(story,
     "Le catalogue spectroscopique DR1 de Dominguez-Tagle et al. (2026, "
     "arXiv:2611.35138) reste introuvable au 16/12/2026 (VizieR, Zenodo et arXiv "
     "vérifiés) ; la veille rapporte deux dépôts adjacents de la même équipe, sans "
     "catalogues (Tsilia et al. 23/11/2026 — IMF substellaire de la nébuleuse de la "
     "Tête de Cheval, DOI 10.5281/zenodo.24481419 ; Sedighi et al. 08/06/2026 — "
     "grille ATMO2020 étendue, DOI 10.5281/zenodo.20596018, affiche seulement), et "
     "la table d'association SIR d'IRSA (euclid.objectid_spectrafile_association_dr1) "
     "offre une voie de reconstitution indépendante des spectres DR1. La recette de "
     "la prochaine session est consignée au journal : rejouer l'empilement Euclid sur "
     "le MER Deep/Wide (les 59 candidates EDF-S/EDF-F), empiler les époques unTimely "
     "sur les 163 cibles prioritaires, re-valider les 12 Y0/Y1 sur les trames "
     "DR1+QR3. Fichiers : journal_suites_empilements_2026-12-16.pdf, "
     "byw_essai2026_recoupement.csv, figure 19, scripts tour15_*.py et JSON "
     "data/tour15_*.json.")
figure(story, "19_suites_veille.png",
       "Les suites du 16/12/2026 (15ᵉ session) : (A) les 6 candidates "
       "d'Essai (2026) sont absentes de nos 3 086 candidates comme des 62 de "
       "l'empreinte Q1 — échantillons disjoints sur le ciel et dans les listes ; "
       "(B) elles minent la même fenêtre W2 × mouvement propre que nos 28 W2-only. "
       "Détails : journal_suites_empilements_2026-12-16.pdf.")

# ================================================================ 10.13
sous_titre(story, '10.13 Dix-septième session : corriger le faux, ajuster sans coupure, ancrer les T')
t17_prog = json.load(open('/home/z/my-project/data/tour17_programme.json'))
t17_h171 = json.load(open('/home/z/my-project/data/tour17_hierarchique_171.json'))
t17_como = json.load(open('/home/z/my-project/data/tour17_comobiles.json'))
t17_col = json.load(open('/home/z/my-project/data/tour17_spherex_couleur.json'))
t17_comp = json.load(open('/home/z/my-project/data/tour17_spherex_completude.json'))
t17_ifu = json.load(open('/home/z/my-project/data/tour17_ifu_alternative.json'))
para(story,
     "La cinquième évaluation indépendante (16 décembre 2026, corpus en cinq documents) "
     "relevait un barème réglementaire périmé, sept dérives de version, deux "
     "suraffirmations, un sens de classement invraisemblable et quatre analyses "
     "absentes. Ce tour les exécute sur les générateurs — jamais sur les PDF — "
     "chaque valeur étant recalculée depuis les CSV sources ou re-sourcée à l'URL "
     "officielle, avec date de consultation.")
para(story,
     "<b>(1) Le barème JWST re-sourcé, la voie A rétablie.</b> La frontière "
     "Medium/Large de 75 h utilisée depuis le 10ᵉ tour datait des cycles 1-3 ; "
     "l'appel du cycle 6 (JDox « JWST General Observer (GO) Proposals », publié "
     "le 20/07/2026, consulté le 16/12/2026) fixe les catégories GO à "
     "Very Small ≤ 20 h, Small > 20–≤ 50 h, <b>Medium > 50–≤ 130 h</b> (accès "
     "exclusif de 12 mois, 5 pages) et Large > 130 h. Le resserrement de la "
     "liste de spectroscopie à 15 cibles (12ᵉ tour) sacrifiait donc six cibles "
     "pour rien : <b>la voie A est rétablie à ses 21 candidates confirmées</b> "
     "(<i>byw_cycle7_liste_tour17.csv</i>), pour un budget de "
     f"<b>{t17_prog['budget_h']['total']:.1f} h</b> — A "
     f"{t17_prog['budget_h']['A_spectroscopie'] + t17_prog['budget_h']['A_snapshots_acquisition']:.1f} h "
     "(21 spectres + 21 snapshots) + B 16,8 h + C 7,5 h + 2,5 h de contingence — "
     f"soit {t17_prog['budget_h']['total_avec_MIRI']:.1f} h avec l'option MIRI : "
     "toujours Medium, toujours 12 mois d'accès exclusif. L'alternative IFU "
     "chiffrée honnêtement clôt la question : la pénalité officielle de "
     "l'IFU pour source ponctuelle (figures ETC v6.0, JDox NIRSpec "
     "Sensitivity, 10/06/2026 : rapport de flux 2,09, soit 0,80 mag) "
     "multiplie le temps par ≈ 4,4 à S/N égal, et le champ 3″×3″ n'absorbe "
     "l'incertitude de position que pour σ ≲ 1″ (P dans le champ : 0,53-1,00, "
     "médiane 0,80 — d'où ≈ 4,5 revisites attendues contre 1,5 en "
     "fente+snapshot) : total ≈ 260 h contre 91,9. <b>La fente S200A1 + "
     "snapshots reste la stratégie de référence</b> ; l'IFU devient le mode "
     "de sauvetage ciblé des rares cibles à σ ≳ 1,3″.")
para(story,
     "<b>(2) Le classement corrigé (renvoi § 10.5).</b> Les chiffres du "
     "croisement parallaxes × classement étaient des artefacts d'un bug "
     "d'alignement d'index pandas — substitution désormais faite par nom ; "
     "86/33/1 reculent/progressent/stables, écart médian 225 places, le "
     "« 9,2σ » réattribué à J213116 (J011705 est à 20,1σ).")
para(story,
     "<b>(3) Le modèle hiérarchique ajusté sans coupure.</b> "
     "La coupure à π/σ ≥ 3σ des tours précédents sélectionnait les fluctuations "
     "vers le haut ; l'ajustement sans sélection s'entend des <b>133 "
     "appariements à parallaxe mesurée</b> — 120 à ≥ 3σ plus les 13 mesures "
     "non significatives que la coupure ignorait (12 entre 0 et 3σ, 1 "
     "négative ; les 38 appariements restants sont sans mesure : aucune "
     "vraisemblance possible, ils sont documentés, pas inventés) : le "
     "facteur proche passe de "
     f"{t17_h171['comparaison_120_vs_171']['facteur_proche']['120 (tour 12, coupure 3σ)']:.2f} "
     f"à <b>{t17_h171['facteur_proche_171']['mediane']:.2f}</b> "
     f"[{t17_h171['facteur_proche_171']['ic68'][0]:.2f}-{t17_h171['facteur_proche_171']['ic68'][1]:.2f}] "
     f"(cassure {t17_h171['cassure_db_pc_171']['mediane']:.0f} pc, "
     f"drapeautées ×{t17_h171['decalage_drapeaux_171']['rapport_x']:.2f}) — "
     + ("l'écart est faible : la sélection à 3σ ne biaisait pas matériellement "
        "le facteur proche, et la prescription ×1,12–1,28 reste la lecture "
        "défendable."
        if abs(t17_h171['facteur_proche_171']['mediane']
               - t17_h171['comparaison_120_vs_171']['facteur_proche']['120 (tour 12, coupure 3σ)']) < 0.05
        else "la sélection à 3σ biaisait le facteur : la prescription est mise à jour.")),
para(story,
     "<b>(4) Les comobiles ancrent enfin les T (parallaxe du primaire).</b> Les "
     f"28 systèmes à primaire brillant portent tous une parallaxe DR4 ≥ 3σ "
     f"(cohérence avec les distances littérature du catalogue : écart médian "
     f"{t17_como['coherence_litterature']['ecart_median_pc']:.1f} pc) : leurs "
     f"secondaires héritent d'une distance parallactique — "
     f"{t17_como['n_nouvelles_ancres_3sigma']} nouvelles ancrages, dont "
     f"<b>{t17_como['n_nouvelles_ancres_T']} naines T "
     f"({t17_como['types_T_gagnes'].replace('.', ',').replace('23,5', 'T3,5').replace('27,5', 'T7,5')})</b> "
     "que Gaia ne voit pas directement. La séquence M_W2(type) s'étend de "
     "L0–L6 à <b>L0–T7,5</b> (pente "
     f"{t17_como['sequence_MW2']['etendue_L_plus_T_comobiles']['pente']:.2f} "
     "mag/sous-type, RMS "
     f"{t17_como['sequence_MW2']['etendue_L_plus_T_comobiles']['rms']:.2f} mag "
     "— <i>byw_comobiles_parallaxes.csv</i>) : le caveat « aucun ancrage "
     "parallaxique pour les T » était auto-infligé et est levé. Les 9 binaires "
     "rouge-rouge restent hors de portée de cette voie : 17 de leurs 18 "
     "composantes n'ont pas de parallaxe Gaia (seule J182241A, 13,8σ, ancre "
     "sa composante B) — résultat honnête, documenté.")
para(story,
     "<b>(5) Le terme de couleur F444W−W2 devient une mesure, le S/N de "
     "typage un chiffre.</b> Sur les 123 spectres SPHEREx recoupés "
     "(<i>byw_spherex_couleur_type.csv</i>), la photométrie synthétique "
     "confirme la conversion W2 Vega→AB ("
     f"{t17_col['zero_point_AB_Vega_W2']['median']:.2f} ± "
     f"{t17_col['zero_point_AB_Vega_W2']['mad']:.2f} mag) et mesure la couleur "
     "synthétique par groupe : "
     + " ; ".join(
        f"{k} {v['couleur_mediane']:+.2f} ± {v['couleur_scatter']:.2f}"
        for k, v in t17_col['groupes'].items())
     + " mag — le « ± 0,6 mag » de l'hypothèse F444W = W2 + 3,34 devient un "
     "scatter mesuré de 0,32 mag. La profondeur CH₄ à 3,3 µm croît vers les "
     "types froids (0,44 / 0,56 / 0,81 pour T0-T5 / T5-T9,5 / Y0-Y1) et la "
     "bande est <b>noire</b> pour les Y (flux mesuré ≈ 0 au sol SPHEREx) : le "
     "S/N par élément des 21 cibles de la voie A tombe de "
     f"{t17_col['snr_typage']['snr_continuum_par_element_4um']['min']:.0f}-"
     f"{t17_col['snr_typage']['snr_continuum_par_element_4um']['max']:.0f} "
     "(continuum 4,0 µm) à ≈ 7-11 dans la bande qui type — une visite de 2 h "
     "détecte la profondeur à "
     f"{t17_col['snr_typage']['snr_typage_combine_scenario_T']['median']:.0f}-"
     f"{t17_col['snr_typage']['snr_typage_combine_scenario_Y_bord']['median']:.0f}σ "
     "combinés. C'est ce chiffre — pas le S/N ≈ 100 du continuum — qui "
     "dimensionne le typage.")
para(story,
     "<b>(6) La non-détection SPHEREx devient une information.</b> Le domaine "
     "de la recherche aveugle de Cepeda-Arroita & Rebolo 2026 (|b| > 10°, "
     "W2 < 16,5) contient "
     f"{t17_comp['effectifs']['dans_domaine']} des 28 candidates ; "
     f"{t17_comp['effectifs']['dans_domaine_non_retrouvees']} n'y ont pas été "
     "retrouvées — pas seulement les 5 citées par l'évaluation. La mise à "
     "jour bayésienne (complétude 0,98 à W2 < 15, décroissant vers 0,60 au "
     " bord ; scénario neutre) réduit la probabilité d'astre froid réel : "
     "pour J194046 (cible n° 1 du DDT), P(Y) passe de 0,228 à "
     "<b>0,160</b> et P(froid) de 0,768 à <b>0,539</b> — la non-détection "
     "modère la cible sans la disqualifier (à W2 = 16,3 la complétude au bord "
     "n'est que de ~65 %) ; le rendement attendu des 28 passe de 2,5 à 2,1 "
     "naines Y (<i>byw_spherex_completude_PY.csv</i>). Limite assumée : le "
     "critère formel de la sélection Cepeda exige des couleurs <i>mesurées</i>, "
     "que nos W2-only (W1 non détecté) n'ont pas — la lecture « dans "
     "l'esprit » est documentée, seule la spectroscopie tranche.")
para(story,
     "<b>(7) Suraffirmations retirées.</b> « Coordination engagée/initiée » "
     "partout remplacé par l'état réel : courriel préparé, non envoyé "
     "(§ 10.9, proposition EN, DDT, dossier de préparation) ; « "
     "pré-enregistrement effectif » requalifié en horodatage public (§ 10.10). "
     "Les journaux conservent les valeurs périmées avec leur provenance.")

# ================================================================ 10.14
sous_titre(story, '10.14 Dix-huitième session : consignes différées — le record arbitré, les 2 915 balayées')
t18_j13 = json.load(open('/home/z/my-project/data/tour18_j133928_arbitrage.json'))
t18_bal = json.load(open('/home/z/my-project/data/tour18_dr4_balayage.json'))
t18_cla = json.load(open('/home/z/my-project/data/tour18_classement_130.json'))
para(story,
     "La liste du « NON vérifié » du 17ᵉ tour était un engagement : les "
     "points exécutables depuis l'environnement sont traités à la session "
     "suivante, avec la même discipline de preuve — chaque valeur ci-dessous "
     "est recalculable ou traçable à une requête datée.")
para(story,
     "<b>(1) Le record de J133928 arbitré : une incompatibilité, pas une "
     "vitesse.</b> Le couple (µ = 1 882 ± 174 mas/an, d_J = 102 pc) donne "
     "v_tan = 910 km/s — au-delà de la vitesse de libération locale "
     "(≈ 550 km/s à R₀). Le PM est celui de la publication (11,0σ, source 11 : "
     "ajustement sur détections individuelles) : l'arbiter n'est pas le "
     "mouvement mais la distance. Test de cohérence exécuté "
     "(<i>byw_j133928_arbitrage.csv</i>) : à d ≤ 61,6 pc l'objet reste lié à "
     "la Galaxie (v_tan ≤ 550) ; à d_W2 = 73 pc il faudrait déjà 651 km/s — "
     "les deux distances photométriques sont donc exclues, la distance "
     "réelle est probablement plus petite encore. À la borne physique, "
     "M_J = 15,5 — sous-lumineux de ~2 mag pour une T3.5 de champ — et sa "
     "couleur W1−W2 = 1,30 est bleue d'environ 0,2-0,3 mag sur la séquence T "
     "(médiane T : 1,51). Recoupements externes exécutés ce jour : SIMBAD "
     "(miroir Harvard, cône 15″) ne connaît pas l'objet ; Gaia DR4 (cône 10″ "
     "sur la position propagée 2016,0) ne le voit pas non plus — la seule "
     "source du champ est une étoile de fond quiescente à 9,98″ (PM 5,8 "
     "mas/an). <b>Lecture retenue</b> : candidate <b>sous-naine T du halo "
     "probable</b> — PM record, couleur bleue, M_J anormalement faible — dont "
     "la distance photométrique est surestimée ; le chiffre 910 km/s est "
     "requalifié en « borne photométrique incompatible » et retiré des "
     "usages comme vitesse. Monte-Carlo sur le couple (µ, d) : "
     "P(v_tan > 550 km/s) = 0,974 [705-1 165 km/s à 68 %]. Seule la "
     "spectroscopie tranche — l'objet rejoint la file métallicité du plan "
     "sol (§ 10.3) au même titre que les 18 sous-naines candidates.")
para(story,
     "<b>(2) Les 2 915 candidates restantes balayées contre Gaia DR4.</b> "
     "Le 9ᵉ tour n'avait requêté que les 177 candidates dotées d'une "
     "photométrie Gaia dans la Table 1 ; le chantier séparé inscrit au "
     "journal est exécuté : cônes de 2″ sur les positions propagées à "
     "l'époque DR4 (2016,0), requêtes ADQL groupées "
     f"({t18_bal['balayees']} candidates, 30 requêtes, reprise sur incident "
     "— <i>byw_gaia_dr4_balayage_complet.csv</i>). Résultat : "
     f"{t18_bal['avec_contrepartie_2as']} contreparties dans 2″, dont "
     f"<b>{t18_bal['ancre_pm_coherent']} seulement partagent le mouvement du "
     "candidat</b> — les "
     f"{t18_bal['fortuites_rejetees_pm_incoherent']} autres sont des étoiles "
     "de champ fortuites (leurs « parallaxes » de 0,4-1,9 mas sont des bruits "
     "d'astrométrie de quiescents : le contrôle de cohérence du mouvement, "
     "absent du 9ᵉ tour, est ici obligatoire — six contreparties à π/σ ≥ 3 "
     "ont été rejetées par ce seul test). "
     f"<b>{t18_bal['parallaxes_s3sigma_pm_coherent']} nouvelles parallaxes "
     "significatives (≥ 3σ)</b> dont "
     f"{t18_bal['parallaxes_s5sigma_pm_coherent']} à ≥ 5σ : toutes portent le "
     "drapeau « unreliable astrometry » (G ≈ 21, la limite), toutes sont des "
     "L0-L4,5 à ≤ 120 pc — le catalogue passe de 120 à "
     f"<b>{t18_bal['total_ancrages_3sigma_catalogue']} ancrages DR4</b>.")
para(story,
     "<b>(3) Le classement consolidé sur les 130 ancrages.</b> Substitution "
     "des distances Gaia par nom (protocole du 17ᵉ tour) sur les "
     f"{t18_cla['ancrages_total']} ancrages : {t18_cla['progressent']} "
     f"progressent, {t18_cla['reculent']} reculent, {t18_cla['stables']} "
     f"stable (médiane |Δrang| {t18_cla['mediane_absdrang']:.0f}) — "
     "les dix nouvelles ancrages, toutes proches, progressent massivement "
     "au classement ; l'ancrage « discordant » J213116 remonte de la "
     f"{t18_cla['max_drang']['avant']}ᵉ à la {t18_cla['max_drang']['apres']}ᵉ "
     "place (sa parallaxe Gaia le rapproche : la lecture « sous-naine "
     "lointaine » s'affaiblit au profit de la parallaxe). Le top 100 du "
     "classement gagne des ancrages : "
     f"{t18_cla['top100_ancrages'][0]} → {t18_cla['top100_ancrages'][1]} "
     "(figure 13 régénérée, figure 20 nouvelle ; le rapport médian des "
     "nouvelles ancrages, 0,88, est cohérent avec le régime proche du "
     "9ᵉ tour).")
para(story,
     "<b>(4) Veille du jour.</b> VizieR (miroir CfA, requêtes réelles) : le "
     "catalogue Schneider+2026 reste <b>non ingéré</b> au 16/12/2026 — la "
     "recherche « Backyard Worlds » ne retourne que les 10 catalogues "
     "historiques (Kiwy 2022 à Kirkpatrick 2024) ; Zenodo répond toujours "
     "403 « unusual traffic » (blocage IP réseau, deux sondes espacées) : "
     "le dépôt v16 du 17ᵉ tour reste différé, la recette d'envoi est "
     "consignée ; IRSA reste injoignable (TCP 443 en timeout : filtrage "
     "réseau § 10.4) — unTimely et les produits Euclid MER attendent un "
     "environnement joignant IRSA. Le GAIA DR4, VizieR CfA, SIMBAD, MAST et "
     "arXiv répondent normalement depuis cet environnement.")
figure(story, "20_dr4_balayage_complet.png",
       "Dix-huitième session. Gauche : statut des 2 915 candidates balayées "
       "au tour 18 (aucune contrepartie / fortuite à PM incohérent / ancre "
       "PM cohérent / dont ≥ 3σ). Droite : rapport des distances "
       "photométrique/Gaia des 10 nouvelles ancrages (médiane 0,88) contre "
       "les ancrages proches du tour 9 — le régime proche est renforcé, pas "
       "déplacé.")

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
    ['pm_ra_mas_an, e_pm_ra', 'mas/an', 'Mouvement propre en ascension droite et son erreur'],
    ['pm_dec_mas_an, e_pm_dec', 'mas/an', 'Mouvement propre en déclinaison et son erreur'],
    ['pm_total_mas_an *', 'mas/an', 'Norme du mouvement propre'],
    ['pm_signif_sigma *', 'σ', 'Signification quadratique du mouvement : √((µα/σα)² + (µδ/σδ)²) — formule de l\'article (tour 6) ; 3 004/3 006 confirmées à ≥ 3σ (2 artefacts d\'arrondi), 80/80 note 2 sous 3σ'],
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
    ['mouvement_confirme *', 'booléen', 'Vrai si note ≠ 2 — mouvement ≥ 3σ selon la classification de l\'article (3 006 objets ; les 28 W2-only y figurent : 21 confirmées, 7 de faible significativité)'],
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

# ================================================================ References
chapter(story, 'Références')
refs = [
    "Schneider, A. C., Kuchner, M. J., Faherty, J. K., Meisner, A. M., Kirkpatrick, J. D., "
    "et al. (dont The Backyard Worlds : Planet 9 Collaboration), 2026, « Three Thousand "
    "Motion-Confirmed L and T Dwarf Candidates from the Backyard Worlds : Planet 9 Citizen "
    "Science Project », <i>Astronomical Journal</i> (accepté), arXiv:2604.01323 — source "
    "principale (table machine-readable Table1.mrt).",
    "NASA, 2026, « NASA Volunteers Double Known Population of Brown Dwarfs », communiqué "
    "de la NASA, science.nasa.gov/get-involved/citizen-science/nasa-volunteers-double-known-"
    "population-of-brown-dwarfs (200 000 volontaires, 16 ans de données, 61 auteurs "
    "bénévoles sur 76).",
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
    "Žerjal, M., et al. (Euclid Collaboration), 2026, « Euclid: Quick Data Release (Q1) — "
    "A photometric search for ultracool dwarfs in the Euclid Deep Fields », <i>A&amp;A</i>, "
    "711, A37, numéro spécial Q1 (30 juin 2026) — "
    "5 306 candidates UCD dans les trois champs profonds (vérifié en ligne le "
    "14/12/2026 ; attribution corrigée au 7ᵉ tour : premier auteur M. Žerjal, et non "
    "« Beaulieu et al. » comme l'écrivait par erreur la version précédente) ; "
    "calendrier des livraisons : Q1 19/03/2025, Q2 24/06/2026, DR1-Foundation "
    "12/11/2026, DR1 complète mi-2027 (cosmos.esa.int, euclid.caltech.edu).",
    "Burgasser, A. J., Schneider, A. C., Meisner, A. M., Caselden, D., et al., 2025, "
    "« New Cold Subdwarf Discoveries from Backyard Worlds and a Metallicity "
    "Classification System for T Subdwarfs », <i>Astrophysical Journal</i>, 982, 79, "
    "DOI 10.3847/1538-4357/adb39f, arXiv:2411.01378 — 31 sous-naines T, dont 3 "
    "new metal-poor ([M/H] ≤ −0,5) et 19 « mild » ; travail directement adjacent aux "
    "files « sous-naines » et « métallicité » (§ 10.2, § 10.5), cité pour la "
    "différenciation (référence corrigée au tour 9 : journal, titre et effectif "
    "étaient faux dans la version précédente).",
    "Honaker, E. J., Gizis, J. E., et al., 2026a, « Searching for Ultracool Dwarfs in "
    "Early LSST Data Products », <i>Astrophysical Journal</i>, 1004, 214, "
    "DOI 10.3847/1538-4357/ae6ce9, arXiv:2604.08387 — "
    "89 candidates UCD dans le Data Preview 1 de LSST, dont 17 inédites ; plus de "
    "17 000 objets attendus du Data Preview 2 (ajout du 7ᵉ tour).",
    "Honaker, E. J., et al. (64 auteurs, Backyard Worlds: Planet 9 Collaboration), "
    "2026b, « New Backyard Worlds: Planet 9 Discoveries and Roman Space Telescope "
    "Substellar Object Colors », arXiv:2612.08216 — suivi spectroscopique de 200 "
    "candidates (81 nouvelles découvertes, 23 pauvres en métaux, 5 binaires "
    "spectrales) et couleurs synthétiques Roman (ajout du 10ᵉ tour).",
    "Mohandasan, M., et al., 2026, « Ultracool dwarfs in the Euclid Deep Fields », "
    "<i>Astronomy & Astrophysics</i> 713, A245 (VizieR J/A+A/713/A245) — 201 UCD "
    "analysés des champs profonds Q1 ; types, Teff et distances (consulté le "
    "16/12/2026 via le miroir CfA).",
    "Euclid Collaboration, 2025, « Euclid Quick Data Release (Q1) », <i>Astronomy & "
    "Astrophysics</i> 697, A1 — catalogue fusionné final de la Q1 (VizieR II/388 ; "
    "champ EDF-N servi, flux VIS/Y/J/H en µJy, ouvertures 4 FWHM ; consulté le "
    "16/12/2026).",
    "Cutri, R. M., et al., 2021, « AllWISE Source Catalog » (VizieR II/328) — "
    "photométrie et astrométrie à l'époque 2010,66 de la paire d'époques WISE du "
    "§ 10.11 (consulté le 16/12/2026).",
    "Cepeda-Arroita, R. C., & Rebolo, R., 2026, « New cold brown dwarfs with "
    "SPHEREx », arXiv:2611.37777 — recherche spectroscopique SPHEREx de naines "
    "T5-Y : 452 nouvelles naines T et Y, 296 confirmations spectroscopiques, dont "
    "4 candidates du dossier (3 W2-only : J010951 T8, J162509 Y0, J194325 Y0 ; "
    "1 sous-naine : J101655 T8) (vérifié en ligne le 15/12/2026 ; ajout du 10ᵉ tour).",
    "Essai, Y., 2026, « Six Ultracool Dwarf Candidates from ESA Euclid DR1 and "
    "CatWISE2020 », dépôt Zenodo DOI 10.5281/zenodo.25244354 (publié le "
    "15/12/2026, auteur indépendant, tables dérivées CC BY 4.0) — six UCD du "
    "catalogue MER Wide d'Euclid DR1 recoupées 0/6 contre la table du projet et "
    "0/6 contre Cepeda, SUDA et l'UltracoolSheet : aucune préemption, preuve "
    "datée que la fenêtre de nouveauté est activement minée (ajout du 15ᵉ tour).",
    "Meisner, A. M., Caselden, D., Schlafly, E. F., & Kiwy, A., 2023, « The "
    "unTimely Catalog », <i>Astronomical Journal</i>, 165, 36 — photométrie WISE "
    "par époque 2010-2020, IRSA DOI 10.26131/IRSA580 ; porte publique de la pile "
    "NEOWISE multi-époques différée au journal (ajout du 15ᵉ tour).",
    "Aussel, E., et al. (Euclid Collaboration), 2026, catalogues Euclid DR1 MER "
    "Wide Survey et MER Deep Survey servis par IRSA — DOI 10.26131/IRSA673 et "
    "10.26131/IRSA675, DOI ESA 10.57780/esa-d079c51, arXiv:2611.16510 ; avec les "
    "spectres SPHEREx DR1 et QR3 (10.26131/IRSA678, 10.26131/IRSA662) — portes "
    "publiques des suites différées des empilements (ajout du 15ᵉ tour).",
    "Dominguez-Tagle, C., Muñoz Torres, S., Sedighi, N., Žerjal, M., et al., 2026, "
    "« Euclid DR1 Legacy Science on Ultracool Dwarfs: Search, Classify and Analyze "
    "L-, T- and Y-type Objects », arXiv:2611.35138 — plus de 760 UCD confirmés "
    "spectroscopiquement dans les spectres DR1 (400 naines T, 600 découvertes "
    "nouvelles, 2 naines Y connues) ; soumis à ApJ (ajout du 10ᵉ tour).",
    "SPHEREx Ultracool Dwarf spectrophotometric Atlas (SUDA), 2026, arXiv:2604.26771 — "
    "atlas homogène de 1 675 ultrafroides sur 0,75-5 µm ; « Atmospheric Diversity of "
    "Giant Planet Analogs from 3-5 µm with SPHEREx », 2026, arXiv:2608.08908 — "
    "l'espace SPHEREx des naines brunes est déjà occupé (ajouts du 7ᵉ tour).",
    "Rustamkulov, Z., et al., 2026, « SPHEREx 0.75 to 5 µm Spectra for a Sequence of "
    "Nearby Brown Dwarfs », arXiv:2607.00543 — 37 naines L0-Y4, molécules CH<sub>4</sub>, "
    "CO<sub>2</sub>, CO (vérifié en ligne le 14/12/2026 ; SPHEREx DR1 disponible sur IRSA "
    "depuis le 12/11/2026, spherex.caltech.edu).",
    "Rubin Observatory, 2026, « Early Science Program » et « Recent data releases » "
    "(rubinobservatory.org, consultés le 14/12/2026) — DR1 attendue entre juillet et "
    "novembre 2028 (deux ans après le début du relevé décennal) ; Early Data Preview 2 "
    "publié le 27/07/2026.",
    "Gaia Collaboration, 2023, Gaia DR3 ; 2MASS (Skrutskie et al. 2006) ; Pan-STARRS "
    "(Chambers et al. 2016) ; UKIDSS/UHS ; DES ; NSC DR2 — catalogues croisés dans la table "
    "de Schneider et al. 2026.",
    "The UltracoolSheet, bit.ly/UltraCoolSheet — compilation de référence des naines "
    "ultrafroides spectroscopiquement confirmées (2 930 objets de type L0 et plus tardifs, "
    "version citée par Schneider et al. 2026).",
    "STScI, 2026, « STScI Announces the Timeline for the JWST Cycle 6 Call for "
    "Proposals » et « Calls for Proposals and Policy » (stsci.edu), JDox « JWST Cycle 5 "
    "Director's Discretionary (DD) Time Proposals » (jwst-docs.stsci.edu) — calendrier du "
    "cycle 6 (dépôt le 30/09/2026, comité d'allocation du 01 au 11/02/2027, observations "
    "à partir du 01/07/2027 ; dates du cycle 7 attendues par analogie) ; demandes DD "
    "courtes — une quinzaine d'heures au plus ; élongation solaire observable 85°–135°, "
    "deux fenêtres par cible et par an.",
    "Faherty, J. K., et al., 2024, « Methane emission from a cool brown dwarf », "
    "<i>Nature</i> — y décrit le programme JWST GO-2124 (cycle 1) : spectroscopie NIRSpec "
    "G395H de 12 naines T tardives et Y, précédent direct du plan du chapitre 10.3.",
    "Luhman, K. L., 2024, <i>Astronomical Journal</i>, 167 — cite le programme JWST 2302 "
    "(PI M. Cushing), spectroscopie des naines Y les plus froides.",
    "Fontanive, C., et al., 2026, « The Y Dwarf Population with HST — III. Near-Infrared "
    "Photometry », arXiv:2602.09160 — photométrie HST uniforme de 21 naines Y.",
    "Wikipedia, « Backyard Worlds » — contexte historique (lancement en 2017, Marc "
    "Kuchner, portail Zooniverse).",
    "Marocco, F., et al., 2021, « The CatWISE2020 Catalog », <i>Astrophysical Journal "
    "Supplement Series</i> 253, 8, arXiv:2012.13084 — coordonnées ICRS à l'époque "
    "MJD 57170 (28 mai 2015), base des propagations d'éphémérides du tour 6.",
    "Caltech/IPAC-Europe Consortium, « Euclid Data Release Timeline » "
    "(euclid.caltech.edu/page/data-release-timeline) et ESA « Quick Data Release Q2 » "
    "(cosmos.esa.int) — Q1 : 19/03/2025 ; Q2 : 24/06/2026 ; DR1 Foundation : "
    "12/11/2026 ; DR1 complète : mi-2027 ; DR2 : mars 2029 (consultés le "
    "14/12/2026).",
    "Rubin Observatory / LSST — « Survey Progress » "
    "(survey-strategy.lsst.io/progress) : début du relevé LSST le 29/06/2026 ; "
    "« Recent data releases » (rubinobservatory.org) : alertes en temps réel "
    "depuis le 24/02/2026, Early Data Preview 2 le 27/07/2026, DP2 complet visé "
    "au 15/12/2026 (consultés le 14/12/2026).",
    "SPHEREx — spherex.caltech.edu : lancement le 11/03/2025, première carte "
    "spectrale du ciel entier en décembre 2025, Data Release 1 disponible à l'IRSA "
    "depuis le 12/11/2026 (cube tout ciel, 102 canaux, 0,75-5 µm) ; profondeur "
    "ponctuelle 5σ de 19,5-19,9 AB sous 3,8 µm et 17,8-18,8 AB au-delà "
    "(arXiv:2511.02985) (consultés le 14/12/2026).",
]
for r in refs:
    story.append(Paragraph(r.replace(' — ', '\u00A0— '), S['ref']))

# ---------------------------------------------------------------- build
doc = TocDocTemplate(
    OUT_BODY, pagesize=A4,
    leftMargin=MARGIN, rightMargin=MARGIN,
    topMargin=MARGIN + 0.35 * cm, bottomMargin=MARGIN,
    title=DOC_TITLE, author='Alexis Lopez (analyse assistée Z.ai)', creator='Z.ai',
    subject='Analyse des données publiques du projet Backyard Worlds: Planet 9')
doc.multiBuild(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK corps :', OUT_BODY)
