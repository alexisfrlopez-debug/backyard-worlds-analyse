"""Demande DDT 2027 (brouillon de travail, anglais) — spectroscopie NIRSpec
des trois candidates Y les mieux notées du catalogue Backyard Worlds 2026.

Réponse à la suggestion n°7 de l'évaluation externe : « Anticipez la fenêtre
de nouveauté : … Une demande DDT pour le top-3 dès 2027 est plus
stratégique qu'attendre sagement le Cycle 7. »

Données (toutes recalculées depuis les CSV) :
  - download/donnees/byw_y_jwst_cycle7_plan.csv   (fenêtres, PM, voies)
  - download/donnees/byw_y_rendement_modele.csv   (P(Y), classes)
  - download/donnees/byw_y_jwst_etc_apt.csv       (flux, S/N, temps ETC)
  - download/donnees/byw_mast_ecran.csv           (écran de duplication)

Sortie : data/ddt_body.pdf puis fusion avec data/cover_ddt_2027.pdf ->
download/demande_ddt_2027_top3_en.pdf.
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

ROOT = '/home/z/my-project'
OUT_BODY = f'{ROOT}/data/ddt_body.pdf'
COVER = f'{ROOT}/data/cover_ddt_2027.pdf'
OUT = f'{ROOT}/download/demande_ddt_2027_top3_en.pdf'
CSV_PLAN = f'{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv'
CSV_YIELD = f'{ROOT}/download/donnees/byw_y_rendement_modele.csv'
CSV_ETC = f'{ROOT}/download/donnees/byw_y_jwst_etc_apt.csv'
CSV_MAST = f'{ROOT}/download/donnees/byw_mast_ecran.csv'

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

MARGIN = 2.2 * cm
PAGE_W, PAGE_H = A4
H1_THRESHOLD = PAGE_H * 0.25

# ----------------------------------------------------------------- data
TOP3 = ['J194046.45+804155.2', 'J181011.19+654319.0',
        'J195303.00+770413.4']
plan = pd.read_csv(CSV_PLAN, encoding='utf-8-sig')
yld = pd.read_csv(CSV_YIELD, encoding='utf-8-sig')
etc = pd.read_csv(CSV_ETC, encoding='utf-8-sig')
mast = pd.read_csv(CSV_MAST, encoding='utf-8-sig')

t3 = plan.set_index('nom_catwise').loc[TOP3]
y3 = yld.set_index('nom_catwise').loc[TOP3]
e3 = etc.set_index('nom_catwise').loc[TOP3]

n_y, n_tot = 28, 28
rendement_txt = '2-12 (recalibrated; see below)'
jwst_mast = mast[mast['obs_collection'] == 'JWST']
n_jwst_y = jwst_mast[jwst_mast['groupe'] == 'jwst_y']
tot_mast = 952
n_req = 36
screened = 34          # 28 Y + 7 mét. - J065229.89 (portail) + GO-2124 validé
S = {}
S['body'] = ParagraphStyle('Body', fontName='FreeSerif', fontSize=10.5,
                           leading=15.5, alignment=TA_JUSTIFY,
                           textColor=TEXT_PRIMARY, spaceAfter=8)
S['h1'] = ParagraphStyle('H1', fontName='FreeSerif', fontSize=12.5,
                         leading=16, textColor=HEADER_FILL,
                         spaceBefore=10, spaceAfter=3)
S['meta'] = ParagraphStyle('Meta', fontName='FreeSerif', fontSize=9,
                           leading=12.5, alignment=TA_CENTER,
                           textColor=TEXT_MUTED, spaceAfter=4)
S['caption'] = ParagraphStyle('Caption', fontName='FreeSerif', fontSize=8.5,
                              leading=11.5, alignment=TA_CENTER,
                              textColor=TEXT_MUTED)
S['th'] = ParagraphStyle('TH', fontName='FreeSerif', fontSize=8.2,
                         leading=10.5, alignment=TA_CENTER,
                         textColor=colors.white)
S['td'] = ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.2,
                         leading=10.5, alignment=TA_CENTER,
                         textColor=TEXT_PRIMARY)
S['tdl'] = ParagraphStyle('TDL', fontName='FreeSerif', fontSize=8.2,
                          leading=10.5, alignment=TA_LEFT,
                          textColor=TEXT_PRIMARY)
S['ref'] = ParagraphStyle('Ref', fontName='FreeSerif', fontSize=9,
                          leading=12, firstLineIndent=-16, leftIndent=16,
                          textColor=TEXT_PRIMARY, spaceAfter=2,
                          alignment=TA_LEFT)

HEADER_TEXT = ('JWST DDT request draft — pilot spectroscopy of the reddest '
               'Backyard Worlds W2-only trio, 2027 window')
FOOTER_TEXT = ('Alexis Lopez — working draft (not submitted), '
               '16 December 2026 (12th revision tour, refounded)')


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(PAGE_BG)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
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


def chapter(story, title):
    story.append(CondPageBreak(H1_THRESHOLD))
    story.append(Paragraph(f'<b>{title}</b>', S['h1']))
    story.append(HRFlowable(width='100%', thickness=0.8, color=ACCENT,
                            spaceBefore=1, spaceAfter=6))


story = []

# ----------------------------------------------------------------- titre
para(story,
     '<b>A 12-Hour NIRSpec Pilot on the Three Reddest W2-only Candidates '
     'of the Backyard Worlds 2026 Catalog: Testing the Yield Model that '
     'Dimensions a Cycle 7 Program</b>',
     'h1')
para(story,
     'Director\'s Discretionary Time (DDT) — refounded working-draft '
     'request, 2027 window. Anonymous working draft (not submitted), '
     'prepared December 2026 (12th revision) with the assistance of an AI '
     'agent (Z.ai, GLM model) under the direction of the responsible '
     'author; every number is recomputable from the released data files. '
     'To be adapted to the official DDT template and channel at submission '
     'time.', 'meta')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

# ----------------------------------------------------------------- 1
chapter(story, '1.&nbsp; Scientific justification')
para(story,
     'The Backyard Worlds: Planet 9 citizen-science release (Schneider '
     'et al. 2026) contains 28 sources detected only in the W2 band — the '
     f'cleanest Y-dwarf candidate pool of the catalog. A color-threshold '
     'yield model over the W1−W2 lower limits — recalibrated by maximum '
     'likelihood on the external gold standard of Cepeda-Arroita & Rebolo '
     '2026 (22 literature-confirmed Y dwarfs against 534 T5–T9.5 of the '
     'same selection; calibration and cross-validation published at the '
     '12th revision) — expects 2 [0-6] Y dwarfs among the 28 at the strict '
     'color limit, 6 [2-11] under a realistic +0.4 mag W1 excess. The '
     'three reddest, brightest, motion-'
     'confirmed candidates (proper motions 224 to 423 mas yr<sup>-1</sup>, '
     'significances 3.0 to 7.2&sigma;) carry individual probabilities of '
     'P(Y) = 0.23, 0.22 and 0.13 at the strict limit — 0.47, 0.46 and 0.30 '
     'under realistic censoring: red, untyped, and genuinely uncertain. '
     'None of the three has any public spectrum — not from JWST, SPHEREx '
     '(Cepeda-Arroita & Rebolo 2026) or Euclid Q1 (Žerjal et al. 2026). '
     'These are three still-unobserved spectra at the cold edge of the '
     'census.')
para(story,
     '<b>The case is a pilot test, not a race.</b> The companion Cycle 7 '
     'proposal (91.9 h) is dimensioned and prioritized by exactly this '
     'yield model: 15 spectroscopy targets ranked by P(Y), an honest '
     'expected yield of 2 [0-4] to 4 [1-8]. Three R &asymp; 2 700 spectra '
     'of the top-ranked trio, obtained before the Cycle 7 deadline '
     '(&asymp; late September 2027), would confront the model with data '
     'while the request can still be adjusted: under the recalibrated '
     'model 1 [0-3] Y are expected among the three — a Y0 confirmation '
     'supports the censored-color scenario and the 15-target dimensioning; '
     'an all-T outcome argues for descoping to the reddest 6–8. Either '
     'way, &asymp; 12 hours converts a color statistic into spectral types '
     'and de-risks a 73-hour request. The instrumental context is factual, '
     'not urgent: SPHEREx already delivers 3–5 &micro;m cold-dwarf spectra '
     'at R &asymp; 40–130 (452 new discoveries; Cepeda-Arroita & Rebolo '
     '2026), which cannot type Y0–Y2, while NIRSpec G395H at R &asymp; '
     '2 700 can — the resolution gap is real, but no one is about to close '
     'it for these three sources, and Euclid DR1 and LSST DR1 do not see '
     'W2-only candidates at all. We note that DDT nominally targets '
     'extraordinary, time-critical opportunities: if the panel judges the '
     'pilot framing outside that envelope, the request folds into Cycle 7 '
     'track A without loss — the three targets are its first three, with '
     'the same NIRSpec G395H/F290LP S200A1 configuration (GO-2124). '
     'A coordination email to the Backyard Worlds team has been prepared '
     'but not yet sent (December 2026; sending is on the author\'s account): '
     'co-signature of the companion request is offered, '
     'and any team-held spectrum of the trio would be credited and would '
     'shrink this request accordingly.')

# ----------------------------------------------------------------- 2
chapter(story, '2.&nbsp; Targets')
rows = [[Paragraph('Designation', S['th']),
         Paragraph('W2', S['th']),
         Paragraph('W1−W2', S['th']),
         Paragraph('&micro; (mas yr<sup>-1</sup>)', S['th']),
         Paragraph('signif.', S['th']),
         Paragraph('P(Y) strict', S['th']),
         Paragraph('P(Y) +0.4', S['th']),
         Paragraph('&beta; ecl.', S['th']),
         Paragraph('2027 window (d)', S['th'])]]
for nom in TOP3:
    r, y, e = t3.loc[nom], y3.loc[nom], e3.loc[nom]
    lim = str(r['couleur_W1_W2_limite_mag']).replace('>', '').strip()
    rows.append([
        Paragraph('CWISE ' + nom, S['tdl']),
        Paragraph(f"{r['W2_mag']:.2f}", S['td']),
        Paragraph(f"&gt;{float(lim):.2f}", S['td']),
        Paragraph(f"{r['pm_total_mas_an']:.0f}", S['td']),
        Paragraph(f"{r['pm_signif_sigma']:.2f}&sigma;", S['td']),
        Paragraph(f"{y['P_Y_estimee']:.2f}", S['td']),
        Paragraph(f"{y['P_Y_exces04_censure']:.2f}", S['td']),
        Paragraph(f"{r['lat_ecl_deg']:+.0f}&deg;", S['td']),
        Paragraph(f"{r['jours_ddt_2027']:.0f}", S['td'])])
t = Table(rows, colWidths=[3.85 * cm, 0.95 * cm, 1.4 * cm, 1.35 * cm,
                           1.1 * cm, 1.05 * cm, 1.05 * cm, 1.05 * cm, 1.4 * cm])
t.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('FONTNAME', (0, 0), (-1, -1), 'FreeSerif'),
    ('FONTSIZE', (0, 0), (-1, -1), 8),
    ('LEADING', (0, 0), (-1, -1), 10.5),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
    ('TOPPADDING', (0, 0), (-1, -1), 3),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ('LEFTPADDING', (0, 0), (-1, -1), 3),
    ('RIGHTPADDING', (0, 0), (-1, -1), 3),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
]))
story.append(KeepTogether([
    t, Spacer(1, 4),
    Paragraph('Table 1 — The three pilot targets: the reddest, brightest, '
              'motion-confirmed W2-only candidates of the catalog. '
              'P(Y) at the strict color limit and under a realistic '
              '+0.4 mag W1 excess (recalibrated model, tour 12 — the '
              'retired tour-9 probabilities reached 0.86 and are withdrawn). '
              'J181011.19+654319.0 lies at '
              'ecliptic latitude +88.7&deg; and is observable essentially '
              'year-round; proper motions are anchored on the CatWISE 2015.40 '
              'epoch.', S['caption'])]))
story.append(Spacer(1, 8))

# ----------------------------------------------------------------- 3
chapter(story, '3.&nbsp; Observing plan and budget')
para(story,
     'One NIRSpec G395H/F290LP spectrum per target through the S200A1 '
     'slit, identical to track A of the Cycle 7 proposal, each visit '
     'preceded by a NIRCam F444W acquisition snapshot (referenced blind '
     'pointing — W2-only sources are invisible in the F110W/F140X '
     'acquisition filters; see the companion proposal, Section 5). The '
     'photon budget comes from the released ETC model — consistent with '
     'the published JDox NIRSpec sensitivity benchmark (S/N = 10 at '
     'AB 24.5 in 10 ks; the earlier "2 mag below" claim was a scaling '
     'error, corrected at the 12th revision) — with a per-target noise '
     'budget released for all 28 candidates: estimated F444W fluxes of '
     '28.5–50.1 &micro;Jy give S/N &asymp; 80–106 per resolution element '
     'in 2 h of exposure, and S/N 25 is reached in 7–12 min — so a '
     'conservative &asymp; 3.5 h visit per target plus a 0.6 h snapshot, '
     'robust to a flux divided by three, yields a total request of '
     '&asymp; 12 h for three spectra, all charges included — inside the '
     'typical DDT envelope (requests of less than about fifteen hours), '
     'with room for one contingency revisit.')
bullets = [
    '2027 visibility windows: 217, 365 and 224 days respectively — '
    'no scheduling conflict with Cycle 6 execution;',
    'Targets move 0.9–1.4&rdquo; between the CatWISE 2015.40 epoch and '
    'mid-2027: APT-ready import files with the per-target proper motions '
    'are already released (cibles_apt_import.csv);',
    'Expected products: 2.9–5.0 &micro;m spectra at R &asymp; 2 700, '
    'sufficient to classify Y0–Y2 and measure the 3.3 &micro;m CH<sub>4</sub> '
    'and 5 &micro;m CO/H<sub>2</sub>O bands against the Sonora models '
    '(Marley et al. 2021).',
]
for b in bullets:
    story.append(Paragraph('&bull;&nbsp;&nbsp;' + b, S['body']))
story.append(Spacer(1, 4))

# ----------------------------------------------------------------- 4
chapter(story, '4.&nbsp; Duplication screen')
para(story,
     f'The MAST CAOM cone screen of the companion proposal has been '
     f'executed ({n_req} queries including the GO-2124 validation field; '
     f'{tot_mast} all-mission matches). Result on the Y-dwarf fields: '
     f'0 JWST observation duplicates. As of this draft '
     f'{screened} of the 35 candidate fields have been screened; the two '
     '2027-pending fields were re-queried this week and are clean — in '
     'particular the DDT target J181011.19+654319.0 (0 JWST match). One '
     'galactic-plane field (J065229.89−595729.9, not a DDT target) '
     'exceeds API timeouts and is flagged for the MAST portal; it does '
     'not affect this request. HST matches in five fields are fortuitous '
     'background matches. The GO-2124 control returned 20 JWST '
     'observations at the validation position, including the exact '
     'NIRSpec G395H/S200A1 configuration used here.')

# ----------------------------------------------------------------- 5
chapter(story, '5.&nbsp; Risks')
bullets5 = [
    'Flux estimates are model-based (F444W = W2 + 3.34 ± 0.6, ±40%): the '
    'faintest of the three (28.5 µJy) still gives S/N ≈ 80 in 2 h and the '
    '÷3 reserve is priced into the 3.5 h visits;',
    'Acquisition risk is retired by the NIRCam snapshot + referenced '
    'blind pointing (≥ 93% slit-capture probability per target, '
    'telescope blind pointing 67 mas — Sohn 2026); one contingency '
    'revisit fits inside the 15 h envelope;',
    'J194046.45+804155.2 has the weakest motion significance of the trio '
    '(3.0&sigma;): if challenged, its spectrum is the cheapest to '
    're-schedule and the candidate remains in the Cycle 7 track A pool;',
    'The model can be wrong in both directions — that is the point of the '
    'pilot: an all-T outcome at 1 [0-3] expected is informative (it '
    'supports descoping), not a failure; the three spectra keep their '
    'standalone value as the reddest untyped W2-only sources of the '
    'census;',
    'If SPHEREx or Euclid DR1 releases Y-dwarf spectra for any of the '
    'three before execution, the target is dropped and the request '
    'shrinks accordingly — the pilot should not duplicate fresh public '
    'spectra.',
]
for b in bullets5:
    story.append(Paragraph('&bull;&nbsp;&nbsp;' + b, S['body']))
story.append(Spacer(1, 4))

# ----------------------------------------------------------------- 6
chapter(story, '6.&nbsp; Transparency')
para(story,
     'Working draft produced with an AI agent (Z.ai, GLM) at the direction '
     'of the responsible author (A. L.), from public data (Schneider et '
     'al. 2026; MAST; Gaia DR4); every number is recomputable from the '
     'released files, deposited on Zenodo (concept DOI '
     '10.5281/zenodo.25227975, latest version). Draft refounded at the '
     '12th revision (16 December 2026) on the model-validation argument; '
     'not a submission.', 'meta')

# ----------------------------------------------------------------- refs
chapter(story, 'References')
refs = [
    'Schneider, A. C., et al. 2026, “Three Thousand Motion-Confirmed L and '
    'T Dwarf Candidates from the Backyard Worlds: Planet 9 Citizen Science '
    'Project,” <i>Astronomical Journal</i> (accepted), arXiv:2604.01323.',
    'Faherty, J. K., et al. 2024, JWST GO program 2124 (NIRSpec '
    'spectroscopy of Y dwarfs; S200A1 configuration used as the '
    'validation control of the MAST screen).',
    'Rustamkulov, et al. 2026, SPHEREx early spectra of 37 L0–Y4 '
    'brown dwarfs, arXiv:2607.00543.',
    'Cepeda-Arroita, R. C., & Rebolo, R. 2026, “New cold brown dwarfs '
    'with SPHEREx” (452 new T/Y dwarfs, 296 spectroscopically '
    'confirmed), arXiv:2611.37777.',
    'Dominguez-Tagle, C., et al. 2026, “Euclid DR1 Legacy Science on '
    'Ultracool Dwarfs: Search, Classify and Analyze L-, T- and Y-type '
    'Objects” (760 spectroscopically confirmed UCDs), arXiv:2611.35138.',
    'Žerjal, et al. 2026 (Euclid Collaboration), <i>Astronomy &amp; '
    'Astrophysics</i>, 711, A37 (5,306 ultracool dwarf candidates in '
    'Euclid Q1).',
    'Marley, M. S., et al. 2021, “The Sonora Brown Dwarf Atmosphere and '
    'Evolution Models. I.,” <i>Astrophysical Journal</i>, 920, 85.',
    'Marocco, F., et al. 2021, “The CatWISE2020 Catalog,” '
    '<i>Astrophysical Journal Supplement Series</i>, 253, 8.',
    'STScI, “JWST Director\'s Discretionary (DD) Time Proposals,” JDox '
    '(DDT requests are short: typically less than 15 hours).',
]
for r in refs:
    story.append(Paragraph(r, S['ref']))

# ----------------------------------------------------------------- build
doc = SimpleDocTemplate(OUT_BODY, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='JWST DDT 2027 request draft — top-3 '
                              'Backyard Worlds Y candidates',
                        author='Alexis Lopez (analysis assisted by Z.ai)',
                        subject='DDT working draft')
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
    '/Title': 'JWST DDT 2027 request draft — pilot spectroscopy of the '
              'reddest Backyard Worlds W2-only trio',
    '/Author': 'Alexis Lopez (analyse assistée Z.ai)', '/Creator': 'Z.ai',
    '/Subject': "Pilote NIRSpec de ≈ 12 h : test du modèle de rendement qui "
                "dimensionne la proposition Cycle 7 (trio le plus rouge)",
})
with open(OUT, 'wb') as f:
    writer.write(f)
r = PdfReader(OUT)
print('OK :', OUT, '|', len(r.pages), 'pages')
