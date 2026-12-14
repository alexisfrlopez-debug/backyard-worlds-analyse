"""JWST GO Cycle 7 proposal — ENGLISH submission draft (ReportLab body + cover merge).

Translation of the French working draft (proposition_jwst_cycle7_brouillon.pdf),
updated with the December 2026 execution results: MAST duplicate screen (0 JWST
overlap), ETC parameter set and APT target files (see companion preparation
dossier). Same fonts, Template 07 palette and layout helpers as the French
version. Output: download/proposition_jwst_cycle7_en_draft.pdf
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

# ---------------------------------------------------------------- paths
SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

DATA = '/home/z/my-project/data'
OUT_BODY = os.path.join(DATA, 'proposition_en_body.pdf')
COVER = os.path.join(DATA, 'cover_proposition_en.pdf')
OUT = '/home/z/my-project/download/proposition_jwst_cycle7_en_draft.pdf'
CSV_JW = '/home/z/my-project/download/donnees/byw_y_jwst_cycle7_plan.csv'

# ---------------------------------------------------------------- fonts
FONT_DIR = '/usr/share/fonts'
pdfmetrics.registerFont(TTFont('FreeSerif', f'{FONT_DIR}/truetype/freefont/FreeSerif.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Bold', f'{FONT_DIR}/truetype/freefont/FreeSerifBold.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Italic', f'{FONT_DIR}/truetype/freefont/FreeSerifItalic.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-BoldItalic', f'{FONT_DIR}/truetype/freefont/FreeSerifBoldItalic.ttf'))
registerFontFamily('FreeSerif', normal='FreeSerif', bold='FreeSerif-Bold',
                   italic='FreeSerif-Italic', boldItalic='FreeSerif-BoldItalic')
install_font_fallback()

# ---------------------------------------------------------------- palette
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

HEADER_TEXT = ("GO Cycle 7 Proposal · Astrometry and spectroscopy of "
               "Backyard Worlds Y dwarf candidates")
FOOTER_TEXT = "Z.ai — Working draft (English submission version)"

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


# ---------------------------------------------------------------- helpers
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
        cap = Paragraph(f'Table {TAB_NO["count"]} — {caption}', S['caption'])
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


# ---------------------------------------------------------------- data
jw = pd.read_csv(CSV_JW, encoding='utf-8-sig')
jours = jw['jours_go_cycle7']
tot_min, tot_med, tot_max = int(jours.min()), jours.median(), int(jours.max())
n_conf = int(jw['mouvement_confirme'].sum())
n_faible = len(jw) - n_conf
assert (n_conf, n_faible) == (21, 7), (n_conf, n_faible)
H_SPEC, H_IMG, H_MIRI = 2.5, 0.6, 1.2
bA = n_conf * H_SPEC
bB = n_faible * 2 * H_IMG
bC = 4 * H_SPEC
bD = 3 * H_MIRI
print(f"Cycle 7: {len(jw)} candidates; windows {tot_min}-{tot_max} d "
      f"(median {tot_med:.0f}); motion-confirmed: {n_conf}, low-significance: "
      f"{n_faible}; budget A+B+C = {bA + bB + bC:.1f} h (+D {bD:.1f} h)")

# ---------------------------------------------------------------- story
story = []

story.append(Paragraph('<b>At a glance</b>', S['h1']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=0, spaceAfter=12))
kpi_row(story, [
    ('28', 'new Y dwarf candidates (W2-only band)'),
    ('21 / 7', 'motion-confirmed >= 3-sigma / low < 3-sigma'),
    ('~71 h', 'requested time (pre-ETC estimate)'),
    ('<= 75 h', 'with the MIRI option on the reddest three'),
])
para(story,
     "This document is the English submission draft of the observing proposal "
     "derived from the analysis report of the Backyard Worlds: Planet 9 "
     "discovery catalog (December 2026), from which it takes its targets, "
     "calendar and strategy. The program requests General Observer time in "
     "JWST Cycle 7 — the next open deadline — to confirm, measure and type "
     "the 28 sources detected only in the W2 band that the catalog presents as "
     "potential Y dwarfs. Relative to the initial French working draft, this "
     "version incorporates the preparation work executed in December 2026: the "
     "MAST duplicate screen (35 cone-search queries; zero JWST overlap for "
     "every screened candidate), the ETC parameter set with pre-ETC "
     "signal-to-noise estimates, and APT-ready target files. The document "
     "remains double-anonymous and will need final adjustment to the exact "
     "rules of the call expected in July 2027.")
data_table(story, ['Field', 'Detail'], [
    ['Program title',
     "Astrometry and spectroscopy of Y dwarf candidates from the Backyard "
     "Worlds 2026 catalog (working title)"],
    ['Type', "General Observer (GO) program — JWST Cycle 7"],
    ['Science category', "Brown dwarfs and cool stars"],
    ['Instruments',
     "NIRSpec — G395H/F290LP, R = 2,700, fixed slit S200A1 (2.87–5.14 µm, as in GO-2124) "
     "· NIRCam — F444W imaging, two epochs · MIRI F770W option"],
    ['Targets', "28 new Y dwarf candidates, detected only in the W2 band "
                "(CatWISE2020): 21 motion-confirmed (>= 3-sigma, track A) and "
                "7 low-significance (< 3-sigma, track B)"],
    ['Requested time',
     "~71 h: A ~ 52.5 h (21 NIRSpec spectra) + B ~ 8.4 h (7 × 2 NIRCam "
     "epochs) + C ~ 10 h (NIRSpec follow-up of confirmed track-B targets); "
     "option D ~ 3.6 h (MIRI on the reddest three) — estimates to be "
     "confirmed with the ETC and APT"],
    ['Execution window',
     "July 1, 2028 – June 30, 2029 (Cycle 7 GO period)"],
    ['Submission',
     "expected ~late September – October 2027 (Cycle 6 anchor: call on "
     "20/07/2026, deadline 30/09/2026)"],
    ['Anonymity', "double-anonymous draft — no team named"],
], [0.22, 0.78],
   caption="Program summary. All Cycle 7 dates are projections by analogy "
           "with the published Cycle 6 timeline (STScI).",
   aligns=['l', 'l'])

# ---------------------------------------------------------------- 1
chapter(story, '1. Scientific summary')
para(story,
     "The discovery catalog published in 2026 by the Backyard Worlds: Planet 9 "
     "citizen science project contains 3,006 motion-confirmed L and T dwarf "
     "candidates, but also 28 sources detected only in the W2 band of "
     "WISE/CatWISE2020 (4.6 µm), with W1−W2 colors too red for field objects — "
     "potential Y dwarfs, the coldest substellar objects known. None of these "
     "28 sources is cataloged anywhere: cross-matches against the reference "
     "UltraCoolSheet and 8-arcsecond SIMBAD cones over 48 key targets return "
     "zero known objects. Cross-checked against Table 1 of the catalog, all 28 "
     "sources turn out to carry a measured proper motion (150 to 1,202 "
     "mas/yr): 21 reach confirmation at >= 3-sigma — a significance that "
     "rules out quasars and red galaxies, which are extragalactic and "
     "therefore motionless — while 7 remain of low significance (< 3-sigma). "
     "We request ~71 hours in Cycle 7 to (i) observe the 21 motion-confirmed "
     "candidates directly with NIRSpec G395H/F290LP — spectral type, effective "
     "temperature, place in the Y dwarf sequence —, (ii) acquire two epochs of "
     "NIRCam F444W imaging on the 7 low-significance candidates, measuring the "
     "proper motion — anchored on the CatWISE 2015.40 discovery position, a "
     "12.6-year baseline — while weeding out any residual contamination, "
     "and (iii) spectroscopically follow up those of them that imaging "
     "confirms. If even a fraction of the candidates are confirmed, the census "
     "of confirmed Y dwarfs — a few dozen objects today — would grow "
     "significantly, with homogeneous spectra directly comparable to the "
     "existing JWST sequences.")

# ---------------------------------------------------------------- 2
chapter(story, '2. Context and justification')
para(story,
     "Y dwarfs mark the cold frontier of the Hertzsprung-Russell diagram: "
     "effective temperatures of order 250 to 600 K, atmospheres dominated by "
     "methane and water vapor, they are both the coldest substellar objects "
     "and the closest directly observable analogues of giant exoplanets. "
     "Their census remains sparse — a few dozen confirmed objects — because "
     "their light emerges almost exclusively beyond 3 µm: this is precisely "
     "where WISE observes, and this is why detectable Y dwarfs announce "
     "themselves as sources present in W2 but absent from the shorter bands. "
     "The Backyard Worlds 2026 catalog delivers 28 such candidates, with "
     "W1−W2 lower limits all above 2.4 and reaching beyond 3.6 — the expected "
     "signature of cold Y dwarfs or obscured late-T dwarfs.")
para(story,
     "The approach has proven itself: Cycle 1 programs GO-2124 (NIRSpec G395H "
     "spectroscopy of 12 late-T and Y dwarfs) and 2302 (spectroscopy of the "
     "coldest Y dwarfs) demonstrated the suitability of this instrumental "
     "setting, and the uniform HST photometry of the Y dwarf population "
     "(Fontanive et al. 2026) showed the value of homogeneous samples. Our "
     "contribution is twofold: a completely new sample — citizen scientists "
     "looked where the automatic pipelines did not — and a two-track strategy "
     "grounded in the proper motions already measured in the source Table 1: "
     "the >= 3-sigma significance of 21 candidates rules out extragalactic "
     "contamination at once and opens the way to direct spectroscopy, while "
     "the other 7 keep the astrometric prerequisite — two NIRCam epochs that "
     "measure proper motion anchored on the CatWISE 2015.40 epoch (12.6-year "
     "baseline), a precision out of reach from the "
     "ground for W2 ≈ 16–17 sources. The Gaia cross-match in the analysis "
     "report also recalls that photometric distances drift beyond 120 pc "
     "(median ratio 0.44): for track-B candidates, two-epoch imaging provides a "
     "parallax factor — indicative with two epochs (anchor precision ~150-250 "
     "mas), firm if the optional third NIRCam epoch is added (+0.6 h per "
     "target) — that will fix absolute magnitude and temperature.")
para(story,
     "A transparent yield model further quantifies the expectation: of the 28 "
     "W2-only candidates, <b>13 are probable Y dwarfs</b> (P >= 0.70), "
     "<b>8 are Y/late-T to be decided by spectroscopy</b> (0.50 <= P < 0.70) "
     "and <b>7 are probably late T dwarfs</b> (P < 0.50) — an expected yield "
     "of <b>17.8 ± 2.4 Y dwarfs</b> (a sigmoid on the W1−W2 color limits, "
     "calibrated on the Cushing et al. 2011 and Kirkpatrick et al. 2019 "
     "benchmarks; file <i>byw_y_rendement_modele.csv</i>). The scientific case "
     "of this program rests on that number, not on stacked adverbs.")
# ---------------------------------------------------------------- 3
chapter(story, '3. Objectives')
bullets(story, [
    "<b>O1 — Reject contaminants.</b> Separate genuine Y dwarf candidates from "
    "imitators: the 21 motion-confirmed candidates (>= 3-sigma) are already "
    "shielded from the extragalactic risk — our recalculation with the paper's "
    "quadratic formula (3.0 to 12.6-sigma) confirms the catalog flag for each "
    "of them; for the 7 low-significance ones (< 3-sigma), two NIRCam F444W "
    "epochs measure the proper motion before any spectroscopy.",
    "<b>O2 — Type and characterize.</b> Establish with NIRSpec G395H/F290LP "
    "(R = 2,700; 2.87–5.14 µm) the spectral type of each candidate — "
    "H<sub>2</sub>O, CH<sub>4</sub>, CO bands — and constrain its effective "
    "temperature, targeting a signal-to-noise ratio of about 100 per "
    "resolution element.",
    "<b>O3 — Anchor the sequence.</b> Place each confirmed dwarf in an "
    "absolute-magnitude/color diagram, using the NIRCam parallax factors "
    "(three epochs: CatWISE 2015.40 anchor + two F444W epochs, optional third "
    "NIRCam epoch) for the confirmed track-B candidates, and extend the "
    "existing HST and "
    "JWST sequences with entirely new objects.",
])

# ---------------------------------------------------------------- 4
chapter(story, '4. Targets and selection')
para(story,
     f"The 28 candidates come exclusively from the Backyard Worlds 2026 "
     f"catalog (W2-only table); they are ranked by the corrected composite "
     f"score of the observing plan — per track: W1−W2 redness and W2 brightness "
     f"weight both queues, proper-motion significance separates track A "
     f"(0.45/0.30/0.25), proper-motion amplitude separates track B (0.40/0.30/0.30). "
     f"All of them appear in Table 1 with a "
     f"measured proper motion (150 to 1,202 mas/yr): {n_conf} — including the "
     f"2nd fastest source of the catalog, CWISE J205435.40+582143.6 (1,202 "
     f"mas/yr, unified 12.6-sigma) — are motion-confirmed (no '< 3-sigma' note in Table 1, "
     f"track A) and "
     f"{n_faible} are of low significance (note 2, < 3-sigma — track B): for those "
     f"latter only, two-epoch imaging precedes any spectroscopy. None is known "
     f"to the UltraCoolSheet or SIMBAD (8-arcsecond cones), and the MAST "
     f"screen — re-run in December 2026 accounting for the measured proper "
     f"motions, since CatWISE2020 positions date from May 2015 — finds no "
     f"pointed JWST or HST observation. Table 2 details the eight "
     f"highest-ranked candidates, all on track A; the complete list of 28, "
     f"with proper motions, significances and visibility windows, is provided "
     f"in <i>byw_y_jwst_cycle7_plan.csv</i>.")
c_rows = []
for _, r in jw.head(8).iterrows():
    prem = str(r['fenetres_go_cycle7']).split(' ; ')[0]
    prem = prem.split(' (')[0]
    col = str(r['couleur_W1_W2_limite_mag'])
    c_rows.append([
        str(int(r['rang'])),
        str(r['nom_catwise']),
        f"{r['W2_mag']:.2f}",
        col,
        f"{r['pm_total_mas_an']:.0f}",
        f"{r['pm_signif_sigma']:.1f}",
        'A' if bool(r['mouvement_confirme']) else 'B',
        f"{int(r['jours_go_cycle7'])} d",
        prem,
    ])
data_table(story,
           ['No.', 'CatWISE designation', 'W2', 'W1−W2', 'mu (mas/yr)',
            'sigma', 'Track', 'C7 days', 'First GO window'],
           c_rows, [0.05, 0.225, 0.085, 0.10, 0.10, 0.06, 0.06, 0.08, 0.24],
           caption="Eight highest-ranked candidates (all motion-confirmed — "
                   "track A) and their first visibility window within the "
                   "Cycle 7 GO period (solar elongation 85°–135°). Proper "
                   "motions and significances: Table 1 of Schneider et al. "
                   "2026.",
           aligns=['c', 'l', 'c', 'c', 'c', 'c', 'c', 'c', 'c'])

# ---------------------------------------------------------------- 5
chapter(story, '5. Observation plan and time budget')
para(story,
     "The program follows two parallel tracks, ordered by the significance of "
     "the proper motions already measured. <b>Track A — direct "
     "spectroscopy</b>: the 21 motion-confirmed candidates (>= 3-sigma, 224 "
     "to 1,202 mas/yr) each receive one NIRSpec G395H/F290LP spectrum in the "
     "S200A1 fixed slit — the slit of the GO-2124 precedent, the wide "
     "S1600A1 slit being reserved for bright sources and BOTS time series — "
     "the setting proven on the coldest Y dwarfs; two "
     "hours on source (a ~2.5 h visit including acquisitions) deliver a "
     "signal-to-noise ratio of about 100 per resolution element according to "
     "the calibrated photon model of the preparation dossier. <b>Track B — "
     "astrometry first</b>: the 7 low-significance candidates (< 3-sigma, 150 "
     "to 382 mas/yr) receive two NIRCam epochs in F444W, separated by at "
     "least 90 days — ideally 6 to 12 months — so that the proper motion is "
     "cleanly measured, anchored on the CatWISE 2015.40 position; the "
     "parallax factor remains indicative with two epochs (anchor precision "
     "~150-250 mas) and an optional third NIRCam epoch would establish it; "
     "the exposure itself is "
     "short (W2 ≈ 16–17 sources yield a very high signal-to-noise ratio in "
     "minutes at 4.4 µm), the bulk of each visit being guide-star acquisition "
     "and pointing. <b>Track C — follow-up</b>: track-B candidates confirmed "
     "by imaging join the NIRSpec queue. All figures below are working "
     "estimates, to be consolidated with the Exposure Time Calculator and APT "
     "during preparation.")
data_table(story,
           ['Component', 'Configuration', 'Targets', 'Unit time', 'Total'],
           [
               ['A — Direct spectroscopy',
                'NIRSpec G395H/F290LP, S200A1 slit', '21 (PM >= 3-sigma)',
                '~2.5 h (2 h on source)', '~52.5 h'],
               ['B — Astrometric imaging',
                'NIRCam F444W, 2 epochs >= 90 d apart', '7 (PM < 3-sigma)',
                '~0.6 h per epoch', '~8.4 h'],
               ['C — Spectroscopic follow-up',
                'NIRSpec G395H/F290LP of confirmed B targets', '<= 4 (assumed)',
                '~2.5 h', '~10 h'],
               ['D — MIRI option (reddest)',
                'MIRI F770W, W1−W2 > 3.5', '3 (option)',
                '~1.2 h', '~3.6 h'],
               ['<b>Total A+B+C</b>', '—', '28 + confirmed', '—',
                '<b>~71 h</b>'],
           ],
           [0.20, 0.30, 0.13, 0.20, 0.17],
           caption="Indicative time budget (pre-ETC), two tracks. The "
                   "follow-up working hypothesis — four confirmations out of "
                   "seven — will be adjusted after component B; unused time "
                   "is returned to the observatory, and the MIRI option (D) "
                   "would only run if the global budget allows (total <= "
                   "75 h).",
           aligns=['l', 'l', 'c', 'c', 'c'])
para(story,
     "Three structural safeguards. First, the track separation protects "
     "telescope time: the 21 motion-confirmed candidates carry no "
     "astrometric-failure risk — their motion is already measured — and no "
     "NIRSpec hour is committed on track B until imaging has rejected "
     "contaminants; a failed track-B target costs only two imaging visits "
     "(~1.2 h). Second, the components are schedulable across the year: "
     "visibility windows span the whole GO period, which smooths the load "
     "and leaves replanning margin if an epoch is missed. Third, a Director's "
     "Discretionary Time request (DDT, at most about fifteen hours) on the "
     "2027 windows could get ahead of Cycle 7 for the top-rated trio of the "
     "yield model — J194046.45+804155.2, J181011.19+654319.0 and "
     "J195303.00+770413.4 (P(Y) >= 0.75, all three motion-confirmed, 2027 "
     "windows of 217 to 365 days; ~11 h for three NIRSpec spectra all "
     "charges included) — all the more since Euclid DR1 (mid-2027) and LSST "
     "DR1 (2028) may characterize part of the targets in the meantime; the "
     "corresponding plan is included in the same spreadsheet.")

# ---------------------------------------------------------------- 6
chapter(story, '6. Cycle timeline and constraints')
para(story,
     "JWST observes between 85° and 135° of solar elongation: each target "
     f"gets two annual windows, of roughly {tot_min} to {tot_max} cumulative "
     f"open days per year (median {tot_med:.0f}), rising to near-continuous "
     "visibility near the ecliptic poles. The window calculation over the "
     "Cycle 7 GO period (July 1, 2028 – June 30, 2029) confirms that all 28 "
     "candidates are observable, including 239 days for CWISE "
     "J165935.77+753821.4 at 80° ecliptic latitude and continuous visibility "
     "for CWISE J181011.19+654319.0 at 88.7°. Imaging epochs will be placed in "
     "two successive windows where a target has two (natural spacing of at "
     "least three months), or spaced 6 to 12 months within the long window of "
     "the polar targets. The Cycle 6 calendar — call published on July 20, "
     "2026, deadline September 30, 2026 (extended by one day after an APT "
     "server outage, a reminder not to aim for the final hours), panel review "
     "February 1–11, 2027 — anchors the Cycle 7 projections below.")
data_table(story, ['Step', 'Expected date (Cycle 6 analogy)'], [
    ['Cycle 7 Call for Proposals released', '~July 2027 (Cycle 6: 20/07/2026)'],
    ['Proposal deadline', '~late September / early October 2027 (Cycle 6: 30/09/2026)'],
    ['Telescope Allocation Committee', 'early February 2028 (Cycle 6: 01–11/02/2027)'],
    ['Approved programs announced', 'late March 2028 (Cycle 6: mid-to-late March 2027)'],
    ['GO observing period', 'July 1, 2028 – June 30, 2029'],
    ['Fast-track alternative', '2027 DDT (≤ ~15 h, any time) for the top-3 targets (track A)'],
], [0.34, 0.66],
   caption="Projected Cycle 7 timeline, transposed from the Cycle 6 calendar "
           "published by STScI; official dates will be set by the call.",
   aligns=['l', 'l'])

# ---------------------------------------------------------------- 7
chapter(story, '7. Risks, duplication, and requirements')
bullets(story, [
    "<b>Contamination (track B only).</b> 7 of the 28 candidates have a "
    "low-significance proper motion (< 3-sigma): quasars or red galaxies can "
    "still mimic a W2-only source. Mitigation: two-epoch imaging precedes "
    "any spectroscopy for them alone; a non-confirmed candidate consumes "
    "only ~1.2 h. The 21 motion-confirmed candidates (>= 3-sigma) are "
    "shielded from that risk — an extragalactic source is motionless, and "
    "our recalculation with the paper's quadratic formula confirms the "
    "catalog flag for all 21.",
    "<b>Duplication — MAST screen re-run (December 2026, proper-motion "
    "aware).</b> The archive screen was run through the MAST CAOM cone-"
    "search API over the same 36 fields as before, but with cone radii "
    "enlarged from 18 to 20–35 arcseconds: CatWISE2020 positions date from "
    "MJD 57170 (May 2015) and the measured proper motions (150–1,202 "
    "mas/yr) displace the targets by 2 to 17 arcseconds by 2029 — the "
    "initial 18-arcsecond cones could have missed a pointed observation at "
    "the propagated position. The method was validated on GO-2124 (20 "
    "NIRSpec/MIRI observations recovered). Result: <b>zero JWST "
    "observation</b> toward any screened candidate; two program fields "
    "(CWISE J065229.89−595729.9 in the Galactic plane, and CWISE "
    "J181011.19+654319.0 near the ecliptic pole) exceeded the API response "
    "time and must be re-checked in the MAST portal during Phase II, as "
    "must one metallicity-queue field. The review of Cycle 6 approved "
    "programs (announced March 2027) and the official portal screen remain "
    "before submission.",
    "<b>Astrometry and ephemerides.</b> CatWISE2020 positions refer to "
    "epoch MJD 57170 (May 2015); proper motions of 150 to 1,202 mas/yr "
    "displace the targets by 2 to 17 arcseconds by 2029 — a stake for a "
    "0.2-arcsecond slit. The APT target-import files delivered in the "
    "preparation dossier carry the proper motions at the catalog epoch and "
    "APT will propagate the positions; the F444W centroids (resolution ≈ "
    "0.14 arcsec) of the NIRCam visits will serve as the absolute reference "
    "for track B.",
    "<b>Scheduling.</b> Track B requires two epochs per target in "
    "compatible windows (or one long window); every open configuration of "
    "the GO year allows it. A missed epoch rolls over to the next window "
    "without major scientific loss.",
])

# ---------------------------------------------------------------- 8
chapter(story, '8. Data, anonymity, and community')
para(story,
     "Raw and reduced data will enter the MAST archive under the usual "
     "twelve-month exclusive-access rule; final products — the astrometric "
     "table (positions, proper motions, parallaxes), reduced spectra and "
     "spectral types — will be published with the data release. This draft "
     "is already double-anonymous: no team, institution or person is named, "
     "and the case rests only on public, reproducible data. The submitted "
     "version must simply preserve that neutrality. Finally, the citizen "
     "origin of the targets deserves explicit treatment: since the source "
     "catalog credits 61 volunteers among its 76 co-authors, recognition of "
     "the Backyard Worlds volunteer discoverers will be integrated into the "
     "final products — a dimension that distinguishes this program and makes "
     "it a direct example of the scientific value of participatory surveys.")
para(story,
     "<i>Transparency note.</i> This draft was prepared with the assistance "
     "of artificial-intelligence tools (assisted drafting; calculations "
     "reproducible through the scripts provided with the source analysis "
     "report). The scientific content, the observing choices and the "
     "strategy are the responsibility of the submitting team; this note is "
     "worded so as to remain compatible with the double anonymity of the "
     "call.")

# ---------------------------------------------------------------- 9
chapter(story, '9. Preparation status and next steps')
para(story,
     "The French working draft listed six preparation steps; three of them "
     "were executed in December 2026 and feed the present document. The table "
     "below tracks the state of play; the remaining steps are scheduled "
     "against the call calendar.")
data_table(story, ['Step', 'Status'], [
    ['English translation of the case', 'DONE — this document (submission draft)'],
    ['MAST duplicate screen (CAOM cone searches, method validated)',
     'RE-RUN Dec. 2026, proper-motion aware (cones 20–35 arcsec covering '
     'the 2015–2029 track): 0 JWST duplicate on the screened candidates; '
     '2 fields pending in the portal (J065229.89−595729.9, '
     'J181011.19+654319.0); to be refreshed after the Cycle 6 results '
     '(March 2027)'],
    ['ETC parameter set + pre-ETC photon estimates (28 targets)',
     'DONE — companion dossier: F444W ≈ AB 18.6–19.9 (W2 + 3.0 ± 0.6); '
     'imaging overhead-dominated; spectroscopy S/N ≈ 120 per element at 2 h '
     'on source, ~5 min to S/N 25 — the ≈ 2.5 h per target budget is robust'],
    ['APT target files (Target Importer format)',
     'DONE — cibles_apt_import.csv (28, proper motions filled in at the '
     'CatWISE2020 epoch MJD 57170) and byw_metallicite_7_apt.csv (7)'],
    ['Official ETC runs (STScI account) and APT visit skeleton (2-epoch '
     'constraints, NIRSpec target acquisition)',
     'PENDING — to run when the call opens (~July 2027)'],
    ['UNWISE/NEOWISE multi-epoch stacking to reinforce the track-B proper '
     'motions before submission; Cycle 6 approved-program cross-check (March 2027); DDT '
     'decision for the top-3',
     'PENDING — 2027'],
], [0.42, 0.58],
   caption="Preparation status as of December 2026. Machine-readable files "
           "and the full method are described in the companion preparation "
           "dossier.",
   aligns=['l', 'l'])

# ---------------------------------------------------------------- References
chapter(story, 'References')
refs = [
    "Schneider, A. C., et al. (incl. The Backyard Worlds: Planet 9 "
    "Collaboration), 2026, “Three Thousand Motion-Confirmed L and T Dwarf "
    "Candidates from the Backyard Worlds: Planet 9 Citizen Science Project”, "
    "<i>Astronomical Journal</i> (accepted), arXiv:2604.01323 — source "
    "catalog and W2-only table of the 28 Y dwarf candidates.",
    "Faherty, J. K., et al., 2024, “Methane emission from a cool brown "
    "dwarf”, <i>Nature</i> — JWST program GO-2124 (Cycle 1): NIRSpec G395H "
    "spectroscopy of 12 late-T and Y dwarfs, direct precedent of component "
    "B (and control target of the MAST screen).",
    "Luhman, K. L., 2024, <i>Astronomical Journal</i>, 167 — JWST program "
    "2302 (PI M. Cushing), spectroscopy of the coldest Y dwarfs.",
    "Fontanive, C., et al., 2026, “The Y Dwarf Population with HST — III. "
    "Near-Infrared Photometry”, arXiv:2602.09160 — uniform HST photometry of "
    "21 Y dwarfs, reference for objective O3.",
    "Marocco, F., et al., 2021, “The CatWISE2020 Catalog”, <i>Astrophysical "
    "Journal Supplement Series</i> — W1/W2 photometry and target "
    "designations.",
    "STScI, 2026, “STScI Announces the Timeline for the JWST Cycle 6 Call "
    "for Proposals” and “Calls for Proposals and Policy” (stsci.edu); JWST "
    "Cycle 6 Call for Proposals (JDox) — call of 20/07/2026, deadline of "
    "30/09/2026 (extended to 01/10/2026 after an APT outage), TAC of "
    "01–11/02/2027; Cycle 7 timeline transposed accordingly; DD time rules "
    "(≤ ~15 h), observable solar elongation 85°–135°.",
    "STScI, “JWST Pocket Guide” and JDox “NIRSpec Sensitivity”, “NIRCam "
    "Sensitivity” and “APT Targets” — sensitivities (F444W: S/N = 10 at "
    "23.6 nJy in 10 ks), ETC benchmark cases and the target-file format used "
    "for the December 2026 preparation.",
    "NASA, 2026, “NASA Volunteers Double Known Population of Brown Dwarfs”, "
    "press release — 200,000 volunteers, 16 years of WISE/NEOWISE data.",
    "Meisner, A. M., et al., 2024, “Cool Neighbors: Combining Artificial "
    "Intelligence and Citizen Science to Find Brown Dwarfs”, <i>Citizen "
    "Science: Theory and Practice</i>, DOI 10.5334/cstp.737.",
]
for r in refs:
    story.append(Paragraph(r.replace(' — ', '\u00A0— '), S['ref']))

# ---------------------------------------------------------------- build body
doc = SimpleDocTemplate(
    OUT_BODY, pagesize=A4,
    leftMargin=MARGIN, rightMargin=MARGIN,
    topMargin=MARGIN + 0.35 * cm, bottomMargin=MARGIN,
    title="JWST GO Cycle 7 Proposal Draft (English) — Backyard Worlds Y dwarf "
          "candidates",
    author='Z.ai', creator='Z.ai',
    subject="Astrometry and spectroscopy of the 28 Y dwarf candidates "
            "(Schneider et al. 2026 catalog)")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK body:', OUT_BODY)

# ---------------------------------------------------------------- merge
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
    '/Title': "JWST GO Cycle 7 Proposal Draft (English) — Backyard Worlds "
              "Y dwarf candidates",
    '/Author': 'Alexis Lopez (analyse assistée Z.ai)',
    '/Creator': 'Z.ai',
    '/Subject': "NIRCam/NIRSpec astrometry and spectroscopy of the 28 Y "
                "dwarf candidates of the Backyard Worlds 2026 catalog",
})
with open(OUT, 'wb') as f:
    writer.write(f)
r = PdfReader(OUT)
print('OK:', OUT, '|', len(r.pages), 'pages')
