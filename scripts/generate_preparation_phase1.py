"""Dossier de préparation Phase I — écran MAST, dossier ETC, fichiers APT.

Corps + couverture (gabarit de la proposition Cycle 7). Compile les résultats
d'exécution de décembre 2026 : écran de duplication MAST réel (API CAOM),
paramètres et estimations photoniques ETC, fichiers d'import APT, calendrier
et checklist de dépôt. Sortie :
download/preparation_phase1_etc_apt_mast.pdf
"""
import os
import sys

import pandas as pd

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, HRFlowable, KeepTogether,
                                Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)
from pypdf import PdfReader, PdfWriter

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

DATA = '/home/z/my-project/data'
OUT_BODY = os.path.join(DATA, 'prep1_body.pdf')
COVER = os.path.join(DATA, 'cover_preparation.pdf')
OUT = '/home/z/my-project/download/preparation_phase1_etc_apt_mast.pdf'
CSV_MAST = '/home/z/my-project/download/donnees/byw_mast_ecran.csv'
CSV_ETC = '/home/z/my-project/download/donnees/byw_y_jwst_etc_apt.csv'

FONT_DIR = '/usr/share/fonts'
pdfmetrics.registerFont(TTFont('FreeSerif', f'{FONT_DIR}/truetype/freefont/FreeSerif.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Bold', f'{FONT_DIR}/truetype/freefont/FreeSerifBold.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Italic', f'{FONT_DIR}/truetype/freefont/FreeSerifItalic.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-BoldItalic', f'{FONT_DIR}/truetype/freefont/FreeSerifBoldItalic.ttf'))
registerFontFamily('FreeSerif', normal='FreeSerif', bold='FreeSerif-Bold',
                   italic='FreeSerif-Italic', boldItalic='FreeSerif-BoldItalic')
install_font_fallback()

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

HEADER_TEXT = ("Préparation Phase I · Écran MAST, dossier ETC et fichiers "
               "APT — programme Cycle 7")
FOOTER_TEXT = "Alexis Lopez — Dossier de préparation JWST (décembre 2026)"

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
    s = f'{x:.{dec}f}'
    return s.replace('.', ',')


# ---------------------------------------------------------------- data
mast = pd.read_csv(CSV_MAST, encoding='utf-8-sig')
jwst_all = mast[mast['obs_collection'] == 'JWST']
val = jwst_all[jwst_all['groupe'] == 'validation']
jwst_prog = jwst_all[jwst_all['groupe'] != 'validation']
hst_y = mast[(mast['groupe'] == 'jwst_y') & (mast['obs_collection'] == 'HST')]
hst_cibles = sorted(hst_y['cible'].unique())
n_y_ecran = mast[mast['groupe'] == 'jwst_y']['cible'].nunique()
n_met_ecran = mast[mast['groupe'] == 'metallicite']['cible'].nunique()
etc = pd.read_csv(CSV_ETC, encoding='utf-8-sig')
etc['SNR_spec_2h'] = pd.to_numeric(etc['SNR_spec_2h_par_element'])
med_m = etc['F444W_AB_estime'].median()
med_flux = etc['flux_444W_uJy'].median()
med_t300 = etc['t_img_SNR300_s'].median()
max_t300 = etc['t_img_SNR300_s'].max()
med_snr2h = etc['SNR_spec_2h'].median()
min_snr2h = etc['SNR_spec_2h'].min()
med_t25 = etc['t_spec_SNR25_min'].median()
max_t25 = etc['t_spec_SNR25_min'].max()
N_Y_TOT = n_y_ecran + 1
N_MET_TOT = n_met_ecran + 1
print(f"MAST : {len(mast)} appariements ; JWST {len(jwst_all)} dont "
      f"validation {len(val)} ; candidates criblées Y {n_y_ecran}/28, "
      f"métallicité {n_met_ecran}/7")
print(f"ETC : F444W médian {med_m:.1f} AB ; flux médian {med_flux:.1f} µJy "
      f"t(SNR300) {med_t300:.0f}-{max_t300:.0f} s ; SNR spec 2h "
      f"{min_snr2h:.0f}-{etc['SNR_spec_2h'].max():.0f}")

# ---------------------------------------------------------------- story
story = []

story.append(Paragraph('<b>En bref</b>', S['h1']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=0, spaceAfter=12))
kpi_row(story, [
    ('36', 'requêtes cône MAST exécutées (PM-conscientes)'),
    ('0', 'doublon JWST sur les candidates'),
    ('28 + 7', 'cibles au format d\u2019import APT (PM renseignés)'),
    ('≈ 91,9 h', 'budget Cycle 7 (catégorie Medium, > 50–≤ 130 h)'),
])
para(story,
     "La proposition GO Cycle 7 (28 candidates naines Y, NIRCam F444W puis "
     "NIRSpec G395H) listait quatre étapes de préparation : traduction "
     "anglaise, écran de duplication MAST, calculs ETC et squelette APT. "
     "Trois sont exécutées — la traduction fait l'objet d'un document "
     "séparé — et ce dossier en consigne les résultats : l'écran MAST a "
     "été passé <i>pour de vrai</i> via l'API publique de l'archive, puis "
     "<b>repassé en tenant compte des mouvements propres réels des cibles</b> "
     "(tour 6 : les positions CatWISE2020 datent de mai 2015 et les 28 Y ont "
     "des mouvements propres mesurés de 150 à 1 202 mas/an, d'où des cônes "
     "élargis à 20-35 secondes d'arc), le "
     "dossier ETC couvre les 28 cibles avec un modèle photonique calibré "
     "sur la sensibilité officielle publiée, et les cibles sont prêtes à "
     "importer dans APT. Restent à exécuter à la publication de l'appel "
     "(~juillet 2027) : l'ETC officiel — il requiert un compte STScI — et "
     "la construction des visites dans APT. "
     "<i>Divulgation.</i> Dossier mis à jour le 16 décembre 2026 (12ᵉ tour : "
     "ancre ETC réparée et budget de bruit par cible publié, époques "
     "phasées parallaxe, stratégie d'acquisition par snapshot, écran 34/35 "
     "consolidé) avec "
     "l'assistance d'un agent d'intelligence artificielle (Z.ai, modèle "
     "GLM) sous la direction de l'auteur responsable, Alexis Lopez ; "
     "chaînage reproductible (scripts diffusés avec le dossier).")

# ---------------------------------------------------------------- 1
chapter(story, '1. Écran de duplication MAST — exécuté')
para(story,
     "<b>Méthode (tour 6, PM-consciente).</b> Requêtes de cône sur le "
     "service CAOM de l'archive (Mast.Caom.Cone, API v0) : pour les 28 "
     "candidates Y, cônes de <b>20 à 35 secondes d'arc</b> autour des "
     "positions CatWISE2020 — toutes ont un mouvement propre mesuré dans la "
     "Table 1 (150 à 1 202 mas/an) et les positions datent de l'époque "
     "MJD 57170 (28 mai 2015) : le rayon couvre la dérive complète de chaque "
     "cible jusqu'à la fin du cycle 7 (2029, jusqu'à 17 secondes) plus la marge "
     "d'appariement de 18 secondes ; et 94 secondes d'arc autour des "
     "positions <i>prédites à l'époque 2026,5</i> pour les 7 candidates "
     "« métallicité » de la file sol — leurs mouvements propres Gaia "
     "atteignent 264 mas/an (0,26\"/an), et le cône centré sur la position "
     "prédite couvre la trace 2016-2029 complète avec une large marge. "
     "Une cible de contrôle a été ajoutée : J171104.60+350036.8, l'une des "
     "12 naines T/Y du programme GO-2124 (Cycle 1), observée en NIRSpec "
     "G395H/fente S200A1 — exactement la configuration de la composante B "
     "de notre proposition.")
bullets(story, [
    "<b>Validation.</b> Le contrôle retourne 20 observations JWST à sa "
    "position (GO-2124 : NIRSpec G395H/S200A1 et MIRI ; programme 11133 : "
    "MIRI/IFU et NIRSpec/IFU), plus 28 observations HST : le cône CAOM "
    "indexe bien les visées pointées JWST/HST des cibles fixes. Une absence "
    "d'appariement est donc significative.",
    "<b>Leçon de méthode.</b> Les cibles <i>mobiles</i> (éphémérides) sont "
    "hors de portée du cône : les 292 observations JWST de TRAPPIST-1 sont "
    "enregistrées à ~114° de sa position réelle. Sans conséquence ici — "
    "les 35 cibles du programme sont toutes des cibles fixes — mais "
    "l'écran du portail MAST (qui gère aussi les mobiles) reste l'outil "
    "officiel de la phase II.",
    f"<b>Résultat.</b> <b>Zéro observation JWST</b> sur les "
    f"{n_y_ecran + n_met_ecran + 2} candidates criblées ({n_y_ecran + 1} Y + "
    f"{n_met_ecran + 1} métallicité, y c. re-requêtes 8ᵉ tour). HST a fortuitement observé des champs à "
    f"moins de 18 secondes de {len(hst_cibles)} candidates Y ({', '.join(hst_cibles)}"
    ") — visées non liées à nos sources, invisibles en optique. Aucun "
    "produit Spitzer pointé.",
    "<b>Un seul champ reste en attente (tour 10 : 34/35 criblées).</b> "
    "J065229.89−595729.9 (rang 12, plan galactique) dépasse le délai "
    "serveur à tous les rayons essayés (timeout confirmé ×2 au 8ᵉ tour — "
    "trace durable data/mast_pending_t8.json). Les deux champs restés en "
    "attente au tour précédent ont été re-requêtés avec succès : "
    "J181011.19+654319.0 (89 appariements, 0 JWST — cible DDT) et "
    "J182341.71+631525.0 (métallicité ; 92 appariements, 0 JWST). Reste "
    "à passer le portail MAST en phase II pour J065229 — procédure : "
    "recherche par position, rayon 20-35\", filtre « JWST », vérifier "
    "la colonne « Instrument ».",
])
LECTURES = {
    'HLSP': 'produits hérités de haut niveau (relevés)',
    'TESS': 'champs photométriques TESS (sans incidence)',
    'PS1': 'PanSTARRS (contexte de champ)',
    'GALEX': 'champs UV GALEX (sans incidence)',
    'HST': 'visées pointées HST — fortuites, sans rapport',
    'SDSS': 'spectres Sloan de vérification (contexte)',
    'JWST': 'toutes sur la cible de contrôle GO-2124',
    'SWIFT': 'détails enregistrés, sans incidence',
    'ROMAN': 'champs Roman (sans incidence)',
    'K2FFI': 'images complètes K2 (sans incidence)',
    'K2': 'photométrie K2 (sans incidence)',
}
rows = []
for mission, count in mast['obs_collection'].value_counts().items():
    rows.append([str(mission), str(int(count)),
                 LECTURES.get(str(mission), 'sans incidence')])
data_table(story, ['Mission (CAOM)', 'Appariements', 'Lecture'],
           rows, [0.28, 0.18, 0.54],
           caption=f"Les {len(mast)} appariements des 36 requêtes, par "
                   "mission. Les visées pointées JWST et HST sont les seules "
                   "pertinentes pour un écran de duplication.",
           aligns=['l', 'c', 'l'])
para(story,
     "Deux mises à jour restent nécessaires avant le dépôt : passer en revue "
     "les programmes du Cycle 6 retenus (annoncés fin mars 2027) pour tout "
     "chevauchement thématique — naines Y déjà observées — et réexécuter "
     "l'écran officiel du portail MAST à la préparation de la phase II, "
     "l'archive s'enrichissant en continu.")

# ---------------------------------------------------------------- 2
chapter(story, '2. Dossier ETC — paramètres et estimations')
para(story,
     "L'Exposure Time Calculator officiel requiert un compte STScI et "
     "n'est pas automatisable depuis cet environnement ; le dossier ci-dessous "
     "livre tout ce qui doit y être saisi, avec des estimations photoniques "
     "indépendantes pour dimensionner le budget. L'hypothèse centrale : "
     "les candidates sont des sources du pic bleu de naines T/Y, de flux "
     "comparable à 4,44 et 4,6 µm — soit F444W(AB) = W2(Vega) + 3,34 ± 0,6 "
     "(décalage AB-Vega du zéro-point W2 : +3,34 mag, Jarrett et al. 2011 ; "
     "l'ancienne valeur +3,0 surestimait les flux de ~37 % — la correction "
     "les réduit de ~27 %). Le tableau 2 donne "
     "les huit premières cibles du classement ; les 28 sont dans "
     "<i>byw_y_jwst_etc_apt.csv</i>.")
e_rows = []
for _, r in etc.head(8).iterrows():
    e_rows.append([
        str(int(r['rang'])), r['nom_catwise'], fr(r['W2_vega']),
        fr(r['F444W_AB_estime'], 1), f"{r['flux_444W_uJy']:.1f}",
        f"{r['t_img_SNR300_s']:.0f} s", fr(r['SNR_spec_2h'], 0),
        f"{r['t_spec_SNR25_min']:.0f} min",
    ])
data_table(story,
           ['N°', 'Désignation', 'W2', 'F444W (AB est.)', 'Flux 4,44 µm (µJy)',
            't imagerie S/N 300', 'S/N spectro à 2 h', 't spectro S/N 25'],
           e_rows, [0.05, 0.24, 0.08, 0.13, 0.15, 0.12, 0.11, 0.12],
           caption="Huit premières cibles : temps sur source imagerie "
                   "(pose pure) et spectroscopie (par élément de résolution "
                   "à 4,0 µm, continuum). Estimations pré-ETC ± 40 %.",
           aligns=['c', 'l', 'c', 'c', 'c', 'c', 'c', 'c'])
para(story,
     f"<b>Imagerie.</b> Le modèle est calibré sur l'ancre officielle du "
     f"JWST Pocket Guide — S/N = 10 à 23,6 nJy en 10 ks à F444W — puis "
     f"extrapolé : nos sources, à {med_flux:.1f} µJy médians "
     f"({med_flux*1000:,.0f} nJy ; unité µJy depuis le 7ᵉ tour, décalage "
     f"W2 corrigé au 9ᵉ tour : l'ancienne valeur +3,0 surestimait les "
     f"flux de 37 % (la correction les réduit de 27 %) et rendait les S/N trop "
     f"optimistes) "
     f"(F444W ≈ AB {fr(med_m, 1)}), atteignent S/N = 300 en "
     f"{med_t300:.0f} s médian de pose pure ({max_t300:.0f} s au pire). "
     f"Conclusion inchangée : le coût d'une visite d'imagerie est dominé "
     f"par l'acquisition d'étoile guide et le pointage — ≈ 0,6 h par "
     f"époque — soit ≈ 16,8 h pour les 28 époques de la voie B (7 candidates à "
     f"mouvement faible, quatre époques par cible <b>phasées sur le facteur de "
     f"parallaxe</b> : les dates optimisées par cible sont livrées dans "
     f"<i>byw_voieB_epoques_parallaxe.csv</i> et donnent σ<sub>π</sub> ≈ 8 mas "
     f"— 10 mesures, 5 paramètres, 5 degrés de liberté ; une cinquième époque "
     f"en option ne rachète que ~10 %). Aux 28 époques s'ajoutent les 15 "
     f"snapshots d'acquisition de la voie A (même coût unitaire).")
para(story,
     f"<b>Spectroscopie.</b> À 4,0 µm par élément de résolution "
     f"(R ≈ 2 700), le modèle (rendement total 0,22 : PCE mesurée ~0,4 "
     f"× fente 0,8 × extraction 0,7 ; fond ~0,5 MJy/sr) donne S/N "
     f"≈ {med_snr2h:.0f} par élément après 2 h sur source (minimum "
     f"{min_snr2h:.0f}), et S/N = 25 en {med_t25:.0f} min médian "
     f"({max_t25:.0f} min au pire). Deux réserves expliquent la marge "
     f"gardée : la bande CH<sub>4</sub> à 3,3 µm, où se joue le typage des "
     f"naines Y, voit le flux divisé par 5 à 20 selon la température ; et "
     f"l'incertitude systématique de ± 0,6 mag sur F444W. Même cumulées "
     f"(flux ÷ 3, S/N cible × 2), le budget de ≈ 2,5 h par cible tient. "
     "<b>Contrôle de cohérence RÉPARÉ au tour 12</b> (le contrôle du tour 10 "
     "déviait d'une erreur de mise à l'échelle, corrigée ici). L'ancre du "
     "tour 10 — « S/N = 10 à AB ≈ 22 en 10 ks, soit ~2 mag sous le repère "
     "JDox » — avait été dérivée par la loi S/N ∝ F·√t, qui n'est valable "
     "qu'en régime limité par le fond ; or à 47 µJy en 2 h le modèle est "
     "limité par la source (n<sub>s</sub> ≈ 107 n<sub>b</sub> : S/N ≈ "
     "√n<sub>s</sub> ∝ √F·√t). En résolvant l'équation complète "
     "n<sub>s</sub>/√(n<sub>s</sub>+n<sub>b</sub>) = 10 en 10 ks, le modèle "
     "atteint S/N = 10 par élément à <b>AB 24,5 en 10 ks — conforme au "
     "repère publié JDox</b> (S/N = 10 vers AB 24-24,5), et non « 2 mag en "
     "dessous ». Les S/N du tableau sont donc des estimations nominales "
     "d'un modèle qui reproduit le repère publié ; l'incertitude dominante "
     "est le flux estimé (F444W = W2 + 3,34 ± 0,6 mag → S/N × 0,57-1,74), "
     "et l'ETC officiel du STScI — à exécuter à l'ouverture de l'appel — "
     "reste l'arbitre. Le budget de 2 h sur source par spectre, bâti sur ce "
     "modèle, est robuste par construction. Le <b>budget de bruit par cible</b> "
     "(flux, électrons source et fond, régime, S/N à 2 h et sensibilité au "
     "flux) est publié dans <i>byw_bruit_par_cible.csv</i> pour les 28 "
     "candidates.")
bullets(story, [
    "<b>À saisir dans l'ETC officiel (une fois l'appel publié)</b> — la "
    "feuille de saisie est livrée dans "
    "<i>byw_etc_jdox_saisie.csv</i> (une ligne par calcul JDox : spectroscopie "
    "des 21 cibles de la voie A + époques NIRCam, avec par cible la densité de "
    "flux, le fond, la trame et le S/N attendu ; à étendre aux calculs "
    "d'acquisition WATA-CLEAR du tour 12) ; la recette : classeur "
    "« NIRSpec Fixed Slit », G395H/F290LP, fente S200A1 (la fente du "
    "précédent GO-2124 ; la fente large S1600A1 est réservée aux sources "
    "brillantes et aux séries temporelles BOTS — correction du 7ᵉ tour : "
    "la recette précédente contredisait le contrôle décrit au § 1), "
    "source ponctuelle, "
    "spectre continu plat en F<sub>ν</sub> à la densité de flux du tableau 2, "
    "fond 1,2 × zodiacal minimal, NRSIRS2, ~10 ks totaux — la recette du "
    "benchmark JDox (S/N = 10 en ~10 ks) que le modèle reproduit désormais "
    "exactement (AB 24,5) ; classeur « NIRCam Imaging », F444W, trame complète, "
    "S/N attendu > 300 en pose de l'ordre de la minute ; classeur "
    "« NIRSpec Target Acquisition » : test WATA filtre CLEAR par cible de la "
    "voie A (précédent WISE 0855 — Luhman et al. 2024 : CLEAR, NRSRAPID, "
    "SUB2048 — source ~2-3 mag plus brillante que les nôtres : faisabilité à "
    "trancher par l'ETC).",
])

# ---------------------------------------------------------------- 3
chapter(story, '3. Fichiers APT — prêts à importer')
para(story,
     "Deux fichiers au format « Target Importer » d'APT documenté : "
     "première ligne d'en-têtes (noms de colonnes insensibles à la casse), "
     "positions en degrés décimaux acceptées, lignes « # » en commentaires, "
     "texte entre guillemets doubles.")
rows = [
    ['cibles_apt_import.csv', '28', 'PM Table 1 (mas/an)',
     'Aucune ; époque CatWISE 2015,396',
     'Import APT phase II du programme Cycle 7'],
    ['byw_metallicite_7_apt.csv', '7', 'PM Gaia (mas/an)',
     'Gaia DR3 (mas), époque 2016,0', 'File sol — aussi Gemini OT / ESO P2'],
]
data_table(story, ['Fichier', 'Cibles', 'Mouvement propre', 'Parallaxe', 'Usage'],
           rows, [0.26, 0.08, 0.24, 0.20, 0.22],
           caption="Contenu des fichiers d'import. Les positions de la file "
                   "sol sont les positions Gaia J2016.0 ; les éphémérides "
                   "2026,5-2028,5 sont dans byw_metallicite_7_candidates.csv "
                   "(noyau) et byw_metallicite_file_dr4.csv (file DR4 complète).",
           aligns=['l', 'c', 'l', 'l', 'l'])
para(story,
     "<b>Squelette recommandé pour la phase II (12ᵉ tour).</b> Voie B : "
     "7 candidates à mouvement faible × 4 époques NIRCam F444W (visites "
     "indépendantes), dither court à 4 pas sous-pixel, pose pure ~1 min, "
     "les dates PHASÉES SUR LE FACTEUR DE PARALLAXE livrées par cible dans "
     "<i>byw_voieB_epoques_parallaxe.csv</i> (chaque combinaison vérifiée "
     "contre les fenêtres GO Cycle 7 de "
     "<i>byw_y_jwst_cycle7_plan.csv</i>). Voie A : par cible spectroscopique "
     "(15), d'abord une visite NIRCam F444W d'acquisition (snapshot, ~1 min "
     "de pose, S/N ≈ 300), puis à quelques semaines la visite NIRSpec — "
     "le pointage aveugle à la position mesurée et propagée remplace la "
     "WATA, impossible ici (sources invisibles dans les filtres "
     "d'acquisition F110W/F140X ; incertitude de position prédictive "
     "0,6-1,8 pouce à 2028-2029, contre une demi-fente de 0,1 pouce) ; le budget "
     "d'erreur résiduel (67 mas pointage Sohn 2026 + ~40 mas rappel Gaia "
     "DR4 + ~10 mas propagation) donne ≥ 93 % de capture par visite, une "
     "revisite de contingence est budgétée ; chaque champ NIRCam compte "
     "≥ 10 étoiles de référence G ≤ 21,5 (médiane 32 — "
     "<i>byw_champs_references_gaia.csv</i>). Les candidates de la voie B "
     "que l'imagerie confirme (≤ 3) rejoignent la file NIRSpec sans "
     "snapshot (positions connues des époques B). Option MIRI "
     "F770W pour les 3 candidates les plus rouges (W1−W2 > 3,5). Les "
     "mouvements propres sont renseignés dans les fichiers d'import, à "
     "l'époque du catalogue : APT propage les positions à la date "
     "d'observation. Les visites se groupent par fenêtre de visibilité "
     "pour lisser la charge annuelle.")

# ---------------------------------------------------------------- 4
chapter(story, '4. Calendrier et checklist de dépôt')
rows = [
    ['Appel Cycle 7 publié', '~juillet 2027 (cycle 6 : 20/07/2026)', 'ouvrir le classeur ETC officiel'],
    ['Dépôt', '~fin sept. / oct. 2027 (cycle 6 : 30/09/2026)', 'ne pas viser la dernière heure'],
    ['Comité d\u2019allocation', '~début février 2028', '—'],
    ['Annonce des retenus', '~fin mars 2028', 'phase II dans les 6 semaines'],
    ['Observations GO', '1<sup>er</sup> juillet 2028 – 30 juin 2029', 'fenêtres déjà calculées'],
    ['Voie rapide', 'pilote DDT 2027 refondé (~12 h, demande séparée)',
     'test du modèle de rendement (trio le plus rouge)'],
]
data_table(story, ['Étape', 'Date attendue (analogie cycle 6)', 'Note'],
           rows, [0.28, 0.44, 0.28],
           caption="Calendrier projeté (cycle 6 réel : appel 20/07/2026, "
                   "dépôt 30/09/2026 prolongé au 01/10 après une panne du "
                   "serveur APT, TAC 01-11/02/2027, notifications mars 2027).",
           aligns=['l', 'l', 'l'])
bullets(story, [
    "<b>Fait (déc. 2026)</b> : traduction anglaise (brouillon de dépôt) ; "
    "écran MAST (36 requêtes PM-conscientes, 0 doublon, 34/35 champs criblés, "
    "1 en attente au portail — J065229) ; dossier ETC "
    "complet avec budget de bruit par cible publié ; fichiers d'import APT "
    "(28 + 7) ; feuille de saisie JDox ; époques phasées parallaxe et champs "
    "de référence Gaia vérifiés (tour 12).",
    "<b>À l'ouverture de l'appel (~juil. 2027)</b> : recenser les règles "
    "financières et de catégories, saisir l'ETC officiel (compte STScI), "
    "importer les cibles dans APT et construire les visites, adapter le "
    "texte au gabarit STScI (LaTeX ou Word) en respectant le double "
    "anonymat.",
    "<b>Protocole d'anonymisation (12ᵉ tour, avant dépôt)</b> : retirer de la "
    "version soumise (i) les noms d'auteur et mentions de responsabilité, "
    "(ii) les liens de dépôt — Zenodo (concept DOI 10.5281/zenodo.25227975), "
    "dépôt GitHub et dossier Drive — qui Brisent le double anonymat, "
    "(iii) les numéros de tours/révisions internes, (iv) les remerciements "
    "et toute référence aux bénévoles nominatifs (la reconnaissance citoyenne "
    "est réintégrée dans les produits finaux, après évaluation) ; conserver "
    "la note de transparence IA neutre (formulation déjà anonyme) ; la note "
    "RNAAS, dont la soumission est conditionnée à un spectre test, ne cite "
    "le dépôt qu'en version finale post-évaluation.",
    "<b>Avant le dépôt</b> : revue des programmes Cycle 6 retenus (annoncés "
    "fin mars 2027) ; consolidation des mouvements propres par empilement "
    "UNWISE/NEOWISE ; écran MAST refait sur le portail (dont J065229) ; "
    "décision du pilote DDT refondé (trio le plus rouge) ; coordination "
    "avec l'équipe Backyard Worlds (courriel préparé, non envoyé — décembre "
    "2026 ; l'envoi dépend du compte de l'auteur).",
])

# ---------------------------------------------------------------- 5
chapter(story, '5. Fichiers livrés')
rows = [
    ['proposition_jwst_cycle7_en_draft.pdf', 'brouillon anglais de dépôt (mise à jour § duplication, § prochaines étapes)'],
    ['preparation_phase1_etc_apt_mast.pdf', 'le présent dossier'],
    ['plan_suivi_sol_metallicite_gnirs.pdf', 'programme sol des 7 candidates « métallicité »'],
    ['cibles_apt_import.csv', '28 cibles Y au format Target Importer APT'],
    ['byw_metallicite_7_apt.csv', '7 candidates métallicité avec PM/parallaxes Gaia (APT, Gemini OT, ESO P2)'],
    ['byw_y_jwst_etc_apt.csv', 'paramètres ETC et estimations des 28 '
                              'cibles, avec voie (A/B) et mouvements propres'],
    ['byw_mast_ecran.csv', f'{len(mast)} appariements bruts de ' 
                            f'l\u2019écran MAST v2 PM-conscient (36 requêtes, '
                            'dont validation)'],
    ['byw_metallicite_7_candidates.csv', 'file métallicité enrichie : éphémérides 2026,5-2028,5'],
    ['byw_metallicite_file_dr4.csv', 'tour 10 — file « métallicité » DR4 complète : '
     '15 chaudes (noyau 2027B + extension 2028A), éphémérides 2026,5-2028,5, '
     'drapeaux DR4'],
]
data_table(story, ['Fichier', 'Contenu'], rows, [0.34, 0.66],
           caption="Livraisons de la session de décembre 2026 (dossier "
                   "download/, synchronisées GitHub et Drive).",
           aligns=['l', 'l'])

# ---------------------------------------------------------------- Références
chapter(story, 'Références')
refs = [
    "STScI, « JWST Pocket Guide » — sensibilité NIRCam F444W : S/N = 10 à "
    "23,6 nJy en 10 ks (mesures en vol) ; ancre de calibration du modèle "
    "photonique d'imagerie.",
    "STScI, « NIRSpec Sensitivity » (JDox) — cas de benchmark S/N = 10 en "
    "~10 ks (NRSIRS2, 14 groupes, fond 1,2 × zodiacal minimal, continuum "
    "plat F<sub>ν</sub>) : recette appliquée pour la spectroscopie.",
    "STScI, « APT Targets » (JDox) et Roman User Documentation « Target "
    "Importer » — format des fichiers d'import de cibles fixes (CSV/TSV, "
    "degrés décimaux acceptés, en-têtes insensibles à la casse).",
    "STScI, 2026, « STScI Announces the Timeline for the JWST Cycle 6 Call "
    "for Proposals » ; « JWST Call for Proposals for Cycle 6 » (JDox) — "
    "appel 20/07/2026, dépôt 30/09/2026 (prolongé au 01/10 après panne du "
    "serveur APT), TAC 01-11/02/2027, notifications mars 2027.",
    "MAST (Mikulski Archive for Space Telescopes), API v0 — service "
    "Mast.Caom.Cone ; programme JWST GO-2124 (Faherty et al., Nature 2024) "
    "utilisé comme cible de contrôle de l'écran.",
    "Schneider, A. C., et al. 2026, arXiv:2604.01323 — catalogue source des "
    "28 candidates Y et des 120 ancrages Gaia DR4 (171 appariements).",
]
for r in refs:
    story.append(Paragraph(r.replace(' — ', '\u00A0— '), S['ref']))

# ---------------------------------------------------------------- build
doc = SimpleDocTemplate(
    OUT_BODY, pagesize=A4,
    leftMargin=MARGIN, rightMargin=MARGIN,
    topMargin=MARGIN + 0.35 * cm, bottomMargin=MARGIN,
    title="Préparation Phase I — écran MAST, dossier ETC et fichiers APT",
    author='Alexis Lopez (analyse assistée Z.ai)', creator='Z.ai',
    subject="Résultats de préparation du programme JWST Cycle 7 "
            "(Backyard Worlds) : duplication MAST, ETC, APT")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK corps :', OUT_BODY)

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
    '/Title': "Préparation Phase I — écran MAST, dossier ETC et fichiers APT",
    '/Author': 'Alexis Lopez (analyse assistée Z.ai)', '/Creator': 'Z.ai',
    '/Subject': "Préparation du programme JWST Cycle 7 : écran de duplication "
                "MAST exécuté, paramètres ETC, fichiers APT",
})
with open(OUT, 'wb') as f:
    writer.write(f)
r = PdfReader(OUT)
print('OK :', OUT, '|', len(r.pages), 'pages')
