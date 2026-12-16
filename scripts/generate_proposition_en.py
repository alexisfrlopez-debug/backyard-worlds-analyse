"""JWST GO Cycle 7 proposal — ENGLISH submission draft (ReportLab body + cover merge).

Translation of the French working draft (proposition_jwst_cycle7_brouillon.pdf),
updated with the December 2026 execution results: MAST duplicate screen (0 JWST
overlap), ETC parameter set and APT target files (see companion preparation
dossier). Same fonts, Template 07 palette and layout helpers as the French
version. Output: download/proposition_jwst_cycle7_en_draft.pdf
"""
import json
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
ROOT = '/home/z/my-project'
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
liste17 = pd.read_csv(f'{ROOT}/download/donnees/byw_cycle7_liste_tour17.csv',
                      encoding='utf-8-sig')            # 15 cibles voie A, tour 12
prog12 = json.load(open(f'{ROOT}/data/tour12_programme.json', encoding='utf-8'))
yld12 = json.load(open(f'{ROOT}/data/tour12_yield_regen.json', encoding='utf-8'))
jours = jw['jours_go_cycle7']
tot_min, tot_med, tot_max = int(jours.min()), jours.median(), int(jours.max())
n_conf = int(jw['mouvement_confirme'].sum())
n_faible = len(jw) - n_conf
assert (n_conf, n_faible) == (21, 7), (n_conf, n_faible)
N_A17 = len(liste17)
assert N_A17 == 21, N_A17
H_SPEC, H_IMG, H_MIRI = 2.5, 0.6, 1.2
bA = N_A17 * H_SPEC + N_A17 * H_IMG                     # spectro + snapshots
bB = n_faible * 4 * H_IMG                               # 4 époques phasées parallaxe
bC = 3 * H_SPEC
bCONT = H_SPEC                                          # 1 visite de contingence
bD = 3 * H_MIRI
TOT17 = bA + bB + bC + bCONT
assert abs(TOT17 - 91.9) < 0.05, TOT17
assert 50.0 < TOT17 <= 130.0   # Medium category, Cycle 6 scale (JDox 2026-07-20)
print(f"Cycle 7 (tour 17): {len(jw)} candidates; windows {tot_min}-{tot_max} d "
      f"(median {tot_med:.0f}); track A: all {N_A17} of {n_conf} confirmed; "
      f"budget A(snapshots incl.)+B(4 epochs)+C+contingency = {TOT17:.1f} h "
      f"(+MIRI = {TOT17 + bD:.1f} h) - Medium category > 50 and <= 130 h")

# ---------------------------------------------------------------- story
story = []

story.append(Paragraph('<b>At a glance</b>', S['h1']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=0, spaceAfter=12))
kpi_row(story, [
    ('28', 'W2-only Y candidates (24 with no public spectrum)'),
    ('21 / 7', 'direct spectroscopy (track A) / imaging-first (B)'),
    ('91.9 h', 'requested time (Medium category, > 50 and <= 130 h)'),
    ('4 epochs', 'parallax-phased, for the 7 track-B targets'),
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
     "MAST duplicate screen (36 proper-motion-aware cone queries; zero JWST "
     "overlap on the 34 screened fields, one pending in the portal), the ETC "
     "parameter set with a published per-target noise budget, and APT-ready "
     "target files. The 12th revision (16 December 2026) adds the target-"
     "acquisition strategy, four parallax-phased track-B epochs, a data-"
     "reduction plan; the 17th revision (16 December 2026) restores track A to "
     "all 21 motion-confirmed targets after re-sourcing the Cycle 6 GO size "
     "categories (JDox: Medium > 50 and <= 130 h). The document "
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
     "· NIRCam — F444W imaging (acquisition snapshots + four parallax-phased "
     "epochs) · MIRI F770W option "],
    ['Targets', "28 Y dwarf candidates detected only in the W2 band "
                "(CatWISE2020): 21 motion-confirmed (>= 3-sigma) form track A "
                "(direct NIRSpec spectroscopy), 7 low-significance "
                "(< 3-sigma) form track B (imaging first); 24 have no public "
                "spectrum, 3 already carry a low-resolution SPHEREx spectrum "
                "(Cepeda-Arroita & Rebolo 2026)"],
    ['Requested time',
     "91.9 h: A ~ 65.1 h (21 NIRSpec spectra + 21 NIRCam F444W acquisition "
     "snapshots) + B ~ 16.8 h (7 × 4 NIRCam epochs phased on the parallax "
     "factor) + C ~ 7.5 h (NIRSpec follow-up of 3 confirmed track-B targets) "
     "+ 2.5 h contingency (one repeat visit); Cycle 6 Medium category: "
     "> 50 and <= 130 h, 12-month exclusive access by default, 5 pages "
     "(JDox 'JWST General Observer (GO) Proposals', published 2026-07-20, "
     "consulted 2026-12-16); the MIRI option D "
     "(~3.6 h, total 95.5 h) is not costed — estimates to be confirmed with "
     "the ETC and APT"],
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
     "We request 91.9 hours in Cycle 7 to (i) observe all 21 of "
     "the motion-confirmed candidates — ranked by the color model externally "
     "recalibrated on the SPHEREx gold standard; the only documented "
     "exclusion is evidence-driven (J010951: T8 in its SPHEREx spectrum, on "
     "track B) — each with an NIRCam F444W acquisition snapshot followed "
     "by a NIRSpec G395H/F290LP spectrum: spectral type, effective "
     "temperature, place in the Y dwarf sequence; (ii) acquire four epochs of "
     "NIRCam F444W imaging on the 7 low-significance candidates, phased on "
     "the parallax factor and measuring the "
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
     "the other 7 keep the astrometric prerequisite — four NIRCam epochs "
     "phased on the parallax factor that "
     "measure proper motion anchored on the CatWISE 2015.40 epoch (12.6-year "
     "baseline), a precision out of reach from the "
     "ground for W2 ≈ 16–17 sources. The Gaia cross-match in the analysis "
     "report also recalls that photometric distances drift beyond ~120 pc "
     "(median ratio 0.50 in DR4, a selection-driven break): for track-B "
     "candidates the four parallax-phased epochs give a parallax uncertainty "
     "of ≈ 8 mas — 10 measurements for 5 fitted parameters (position, proper "
     "motion, parallax), 5 degrees of freedom — a 4-12-sigma parallax for any "
     "Y dwarf within 10–30 pc, which will fix absolute magnitude and "
     "temperature.")
para(story,
     "A transparent yield model further quantifies the expectation — and its "
     "limits. Of the 28 W2-only candidates, the tour-7 model (a sigmoid on "
     "the W1−W2 color limits; file <i>byw_y_rendement_modele.csv</i>) counted "
     "<b>13 probable Y dwarfs</b> for a floor of <b>18 [12-23]</b>. Tour 11 "
     "recalibrates that sigmoid by maximum likelihood on the external gold "
     "standard of Cepeda-Arroita & Rebolo 2026 (22 literature-confirmed Y "
     "dwarfs against 534 T5-T9.5 of the same selection, measured CatWISE "
     "colors — data DOI 10.5281/zenodo.24527431): the center moves from 2.9 "
     "to <b>4.07 [3.95-4.25]</b> and the honest yield becomes <b>2 [0-6] at "
     "the strict limit, 6 [2-11] for a realistic +0.4 mag W1 excess (up to 12 "
     "at +0.8), without excluding 0</b> — the earlier floor of 18 is withdrawn: it was "
     "not a floor. The 12th revision publishes the full calibration — "
     "reliability diagram and 5-fold cross-validation (out-of-sample AUC "
     "0.916, no overfitting at 2 parameters for 556 objects) — and the "
     "regenerated per-candidate file now carries the recalibrated "
     "probabilities (the previous CSV still held the retired tour-9 values: "
     "a version drift, corrected). The request is not weakened for all that: these sources "
     "are the reddest and fastest ever screened (W1 undetected at ~19.8, "
     "proper motions up to 1,202 mas/yr); P(Y) exceeds 50% only beyond "
     "W1−W2 ≈ 4.1, redder than every limit of the file — hence the interval "
     "framing and a list ranked by the same model. Each spectrum settles one; no number is promised. (The "
     "3-object SPHEREx internal check is itself relativized: 0.3 Y expected "
     "under the recalibrated model against 2 fit-typed Y0 — either the true "
     "colors are redder than the limits, or the low-resolution fits overcall "
     "Y; the model dimensions, the spectrum types.) The "
     "requested spectroscopy remains the only typer.")
# ---------------------------------------------------------------- 3
chapter(story, '3. Objectives')
bullets(story, [
    "<b>O1 — Reject contaminants.</b> Separate genuine Y dwarf candidates from "
    "imitators: the 21 motion-confirmed candidates (>= 3-sigma) are already "
    "shielded from the extragalactic risk — our recalculation with the paper's "
    "quadratic formula (3.0 to 12.6-sigma) confirms the catalog flag for each "
    "of them; for the 7 low-significance ones (< 3-sigma), four NIRCam F444W "
    "epochs measure the proper motion before any spectroscopy.",
    "<b>O2 — Type and characterize.</b> Establish with NIRSpec G395H/F290LP "
    "(R = 2,700; 2.87–5.14 µm) the spectral type of each candidate — "
    "H<sub>2</sub>O, CH<sub>4</sub>, CO bands — and constrain its effective "
    "temperature, targeting a signal-to-noise ratio of about 100 per "
    "resolution element.",
    "<b>O3 — Anchor the sequence.</b> Place each confirmed dwarf in an "
    "absolute-magnitude/color diagram, using the NIRCam parallaxes "
    "(CatWISE 2015.40 anchor + four F444W epochs phased on the parallax "
    "factor; σ<sub>π</sub> ≈ 8 mas) for the confirmed track-B candidates, "
    "and extend the "
    "existing HST and "
    "JWST sequences with entirely new objects.",
])

# ---------------------------------------------------------------- 4
chapter(story, '4. Targets and selection')
para(story,
     f"The 28 candidates come exclusively from the Backyard Worlds 2026 "
     f"catalog (W2-only table). The spectroscopy list of the 12th revision is "
     f"ranked by the externally recalibrated color model (P(Y), file "
     f"<i>byw_y_rendement_modele.csv</i> regenerated) — the model that "
     f"dimensions the program also prioritizes it: the 21 targets "
     f"of track A (all motion-confirmed) carry the expected yield "
     f"(2 [0-6] at the strict limit, 5 [2-10] under realistic censoring). One "
     f"documented exclusion cuts one way: J010951.45+061301.3 (T8 at "
     f"spectrum, P(Y) = 0.18) is kept out of any spectroscopy — evidence "
     f"beats the color prior. The three SPHEREx-typed candidates "
     f"(J010951 T8; J162509 and J194325, Y0-indicated) remain in the plan: "
     f"none has any R = 2 700 spectrum, and the Y0 indications argue for "
     f"keeping them. All "
     f"28 appear in Table 1 with a "
     f"measured proper motion (150 to 1,202 mas/yr): all {n_conf} motion-confirmed "
     f"ones form track A and "
     f"{n_faible} are of low significance (note 2, < 3-sigma — track B): for those "
     f"latter only, four-epoch imaging precedes any spectroscopy. None is known "
     f"to the UltraCoolSheet or SIMBAD (8-arcsecond cones), and the MAST "
     f"screen — re-run in December 2026 accounting for the measured proper "
     f"motions, since CatWISE2020 positions date from May 2015 — finds no "
     f"pointed JWST or HST observation. 'Zero JWST duplicate' is not 'never "
     f"observed', however: three candidates already carry a low-resolution "
     f"SPHEREx spectrum (Cepeda-Arroita & Rebolo 2026: J010951 T8, J162509 "
     f"Y0, J194325 Y0) — 24 of the 28 have no public spectrum at all, and "
     f"none has any R ≈ 2 700 spectrum. Table 2 details the eight "
     f"highest-ranked candidates, all on track A; the complete list of 28, "
     f"with proper motions, significances and visibility windows, is provided "
     f"in <i>byw_y_jwst_cycle7_plan.csv</i>, the 21-target track-A list in "
     f"<i>byw_cycle7_liste_tour17.csv</i>.")
c_rows = []
jw_sel = jw[jw['nom_catwise'].isin(liste17['nom_catwise'])].merge(
    liste17[['nom_catwise', 'rang_PY']], on='nom_catwise')
jw_sel = jw_sel.sort_values('rang_PY')
for _, r in jw_sel.head(8).iterrows():
    prem = str(r['fenetres_go_cycle7']).split(' ; ')[0]
    prem = prem.split(' (')[0]
    col = str(r['couleur_W1_W2_limite_mag'])
    c_rows.append([
        str(int(r['rang_PY'])),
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
           caption="Eight highest-ranked candidates of the 21-target track-A "
                   "selection (recalibrated color model; all motion-confirmed) "
                   "and their first visibility window within the "
                   "Cycle 7 GO period (solar elongation 85°–135°). Proper "
                   "motions and significances: Table 1 of Schneider et al. "
                   "2026. J162509 (No. 19 of the selection, SPHEREx-indicated "
                   "Y0) is included on external evidence — the documented "
                   "exception.",
           aligns=['c', 'l', 'c', 'c', 'c', 'c', 'c', 'c', 'c'])

# ---------------------------------------------------------------- 5
chapter(story, '5. Observation plan and time budget')
para(story,
     "The program follows two parallel tracks, ordered by the significance of "
     "the proper motions already measured and ranked by the recalibrated "
     "color model. <b>Track A — snapshot-referenced spectroscopy</b>: the 21 "
     "motion-confirmed candidates (224 to 1,202 mas/yr) each "
     "receive one NIRCam F444W acquisition snapshot followed, within weeks, "
     "by one NIRSpec G395H/F290LP spectrum in the "
     "S200A1 fixed slit — the slit of the GO-2124 precedent, the wide "
     "S1600A1 slit being reserved for bright sources and BOTS time series — "
     "the setting proven on the coldest Y dwarfs; two "
     "hours on source (a ~2.5 h visit) deliver a "
     "signal-to-noise ratio of about 100 per resolution element according to "
     "the photon model of the preparation dossier, consistent with the "
     "published JDox sensitivity benchmark (per-target noise budget "
     "released). <b>Track B — astrometry first</b>: the 7 low-significance "
     "candidates (< 3-sigma, 150 "
     "to 382 mas/yr) receive four NIRCam epochs in F444W, <i>phased on the "
     "parallax factor</i> — the epoch dates are optimized per target "
     "(exhaustive search over the visibility grid, tour12_parallax_epochs.py) "
     "and yield a parallax uncertainty of ≈ 8 mas (10 measurements, 5 "
     "parameters, 5 degrees of freedom), a firm parallax for any Y dwarf "
     "within ~30 pc; the anchor is the CatWISE 2015.40 position; "
     "the exposure itself is "
     "short (W2 ≈ 16–17 sources yield a very high signal-to-noise ratio in "
     "minutes at 4.4 µm), the bulk of each visit being guide-star acquisition "
     "and pointing. <b>Track C — follow-up</b>: three track-B candidates "
     "confirmed by imaging join the NIRSpec queue (their positions are then "
     "known from the imaging epochs — no snapshot needed). All "
     "figures below are working "
     "estimates, to be consolidated with the Exposure Time Calculator and APT "
     "during preparation.")
para(story,
     "<b>Target acquisition — the W2-only problem and its solution.</b> The "
     "28 sources have no optical or near-infrared counterpart: the standard "
     "NIRSpec WATA acquisition, performed in the F110W/F140X filters, cannot "
     "see them, and the positions predicted from CatWISE 2015.40 plus the "
     "proper motions are uncertain by 0.6–1.8 arcsec at the 2028–2029 "
     "epochs (proper-motion error × 13 years + astrometric centroid) — against "
     "a 0.2-arcsec slit. The program therefore acquires each spectroscopy "
     "target with a <b>referenced blind pointing</b>: (i) a 0.6 h NIRCam "
     "F444W snapshot measures the target's actual position at the observation "
     "epoch (signal-to-noise ≈ 300 in ~76 s) against Gaia DR4 reference "
     "stars — a Gaia query confirms ≥ 10 references brighter than G = 21.5 "
     "in every field (median 32; distortion solved by the standard TweakReg "
     "step); (ii) the NIRSpec visit points at the measured position "
     "propagated over the few weeks to the spectroscopy date. The residual "
     "error budget — 67 mas telescope blind pointing (Sohn 2026, "
     "JWST-STScI-009458) in quadrature with ~40 mas field registration and "
     "~10 mas proper-motion propagation — gives ≈ 80 mas radial, a ≥ 93% "
     "probability of placing the target in the slit per visit; one "
     "contingency revisit (2.5 h) is budgeted. The first science exposure "
     "doubles as a verification (flux present at the expected level). As an "
     "alternative to be tested in the official ETC, WATA through the CLEAR "
     "filter was used successfully on WISE 0855, the reddest known dwarf "
     "(Luhman et al. 2024): our targets are 2–3 magnitudes fainter, so the "
     "snapshot baseline is retained.")
data_table(story,
           ['Component', 'Configuration', 'Targets', 'Unit time', 'Total'],
           [
               ['A — Spectroscopy',
                'NIRSpec G395H/F290LP, S200A1 slit', '21 (PM >= 3-sigma)',
                '~2.5 h (2 h on source)', '~52.5 h'],
               ['A\' — Acquisition snapshots',
                'NIRCam F444W, referenced position', '21 (same targets)',
                '~0.6 h', '~12.6 h'],
               ['B — Astrometric imaging',
                'NIRCam F444W, 4 parallax-phased epochs', '7 (PM < 3-sigma)',
                '~0.6 h per epoch', '~16.8 h'],
               ['C — Spectroscopic follow-up',
                'NIRSpec G395H/F290LP of confirmed B targets', '3 (positions known)',
                '~2.5 h', '~7.5 h'],
               ['Contingency',
                'one repeat visit (slit-placement failure)', '1', '~2.5 h', '~2.5 h'],
               ['D — MIRI option (reddest)',
                'MIRI F770W, W1−W2 > 3.5', '3 (option, not costed)',
                '~1.2 h', '~3.6 h'],
               ['<b>Total A+A\'+B+C+cont.</b>', '—', '21 + 7 + 3 + 1', '—',
                '<b>~91.9 h</b>'],
           ],
           [0.20, 0.30, 0.13, 0.20, 0.17],
           caption="Indicative time budget (pre-ETC), 17th revision: track A is "
                   "restored to all 21 motion-confirmed targets — the "
                   "15-target tightening of the 12th revision rested on a "
                   "stale 75 h Medium ceiling; the Cycle 6 GO size categories "
                   "(JDox, published by STScI on 2026-07-20, consulted "
                   "2026-12-16) place Medium at > 50 and <= 130 h, 12-month "
                   "exclusive access, 5 pages —, each spectroscopy target "
                   "receives an acquisition snapshot, track B gets four "
                   "parallax-phased epochs and one contingency revisit is "
                   "budgeted; the MIRI option (D) is not costed in the request.",
           aligns=['l', 'l', 'c', 'c', 'c'])
para(story,
     "Three structural safeguards. First, the track separation protects "
     "telescope time: the 21 motion-confirmed targets carry no "
     "astrometric-failure risk — their motion is already measured — and no "
     "NIRSpec hour is committed on track B until imaging has rejected "
     "contaminants; a failed track-B target costs only imaging visits "
     "(~2.4 h), and the budgeted contingency revisit absorbs residual "
     "placement failures. "
     "Second, the components are schedulable across the year: "
     "visibility windows span the whole GO period, which smooths the load "
     "and leaves replanning margin if an epoch is missed. Third, a Director's "
     "Discretionary Time pilot (~11 h, separate request) on the reddest trio "
     "— J194046.45+804155.2, J181011.19+654319.0 and "
     "J195303.00+770413.4, all motion-confirmed, 2027 windows of 217 to 365 "
     "days — would test the yield model that dimensions this request: "
     "under the recalibrated model 1 [0-3] Y are expected among the three; "
     "a Y0 confirmation supports the censored scenario and the 21-target "
     "track A, an all-T outcome supports descoping to the reddest — "
     "either way the spectra convert a color statistic into types before "
     "the Cycle 7 deadline (~late September 2027).")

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
    ['Fast-track alternative', 'refounded 2027 DDT pilot (~11 h): yield-model '
     'validation on the reddest trio (separate request)'],
], [0.34, 0.66],
   caption="Projected Cycle 7 timeline, transposed from the Cycle 6 calendar "
           "published by STScI; official dates will be set by the call.",
   aligns=['l', 'l'])

# ---------------------------------------------------------------- 7
chapter(story, '7. Risks, duplication, and requirements')
bullets(story, [
    "<b>Contamination (track B only).</b> 7 of the 28 candidates have a "
    "low-significance proper motion (< 3-sigma): quasars or red galaxies can "
    "still mimic a W2-only source. Mitigation: four-epoch imaging precedes "
    "any spectroscopy for them alone; a non-confirmed candidate consumes "
    "only ~2.4 h. The 21 motion-confirmed candidates (>= 3-sigma) are "
    "shielded from that risk — an extragalactic source is motionless, and "
    "our recalculation with the paper's quadratic formula confirms the "
    "catalog flag for all 21.",
    "<b>Duplication — MAST screen re-run (December 2026, proper-motion "
    "aware).</b> The archive screen was run through the MAST CAOM cone-"
    "search API: 36 queries (28 candidates + 7 metallicity-queue fields + "
    "the GO-2124 validation), with cone radii "
    "enlarged from 18 to 20–35 arcseconds: CatWISE2020 positions date from "
    "MJD 57170 (May 2015) and the measured proper motions (150–1,202 "
    "mas/yr) displace the targets by 2 to 17 arcseconds by 2029 — the "
    "initial 18-arcsecond cones could have missed a pointed observation at "
    "the propagated position. The method was validated on GO-2124 (20 "
    "NIRSpec/MIRI observations recovered). Result: <b>zero JWST "
    "observation</b> toward any of the 34 screened fields; one field "
    "(CWISE "
    "J065229.89−595729.9, Galactic plane) exceeded the API response time "
    "twice and must be checked in the MAST portal during Phase II. The "
    "review of Cycle 6 approved "
    "programs (announced March 2027) and the official portal screen remain "
    "before submission.",
    "<b>Target acquisition.</b> W2-only sources are invisible in the F110W/"
    "F140X acquisition filters and their predicted positions carry 0.6–1.8 "
    "arcsec uncertainty — the acquisition strategy (Section 5) resolves this "
    "with NIRCam F444W snapshots and referenced blind pointings (≥ 93% slit-"
    "capture probability, one contingency visit budgeted); the WATA-CLEAR "
    "option (WISE 0855 precedent) will be tested per target in the official "
    "ETC.",
    "<b>Astrometry and ephemerides.</b> CatWISE2020 positions refer to "
    "epoch MJD 57170 (May 2015); proper motions of 150 to 1,202 mas/yr "
    "displace the targets by 2 to 17 arcseconds by 2029 — a stake for a "
    "0.2-arcsecond slit. The APT target-import files delivered in the "
    "preparation dossier carry the proper motions at the catalog epoch and "
    "APT will propagate the positions; the F444W centroids (resolution ≈ "
    "0.14 arcsec), tied to Gaia DR4 by the TweakReg distortion solution, "
    "will serve as the absolute reference "
    "for track B and the acquisition snapshots.",
    "<b>Scheduling.</b> Track B requires four epochs per target in "
    "compatible windows; the parallax-factor optimization (Section 5) "
    "already verified that a valid 4-date combination exists for every "
    "target over the visibility grid. A missed epoch rolls over to the next "
    "window at a modest cost in parallax precision (a fifth epoch, optional, "
    "buys back ~10%).",
])

# ---------------------------------------------------------------- 8
chapter(story, '8. Data reduction and analysis plan')
para(story,
     "<b>NIRSpec spectroscopy.</b> Data are processed with the STScI "
     "pipeline (jwst, version pinned at Phase II): detector1 (dark, bias, "
     "linearity, jump detection), spec2 (flat-field, path-loss and "
     "bar-shadow corrections for a point source, flux calibration, optimal "
     "1-D extraction), spec3 (outlier rejection, resampling, combination of "
     "the nodded exposures). Being space-based, no telluric correction is "
     "needed; the 1/f noise noted in early fixed-slit reductions is handled "
     "by the pipeline and checked on the 2-D frames. Products: one "
     "flux-calibrated spectrum per target (2.9–5.1 µm, R ≈ 2,700), with "
     "systematic flux calibration at the ~5% level. Typing uses the "
     "H<sub>2</sub>O/CH<sub>4</sub>/CO band indices of the field sequence, "
     "cross-checked against the Sonora model grids (Marley et al. 2021); "
     "atmospheric characterization (effective temperature, surface gravity, "
     "metallicity, disequilibrium chemistry) proceeds by spectral "
     "retrieval with a standard framework (e.g. petitRADTRANS-class forward "
     "models), validated on mock spectra at the achieved signal-to-noise "
     "before application — the same chain recently applied to the coldest "
     "Y dwarfs.")
para(story,
     "<b>NIRCam astrometry and photometry.</b> calwebb_image2/image3 with the "
     "TweakReg astrometric solution tied to Gaia DR4 (every field has ≥ 10 "
     "reference stars, median 32 — verified by archive query); PSF photometry "
     "with WebbPSF models, aperture photometry as cross-check. The "
     "five-parameter fit (position, proper motion, parallax) over the four "
     "epochs plus the CatWISE 2015.40 anchor (σ ≈ 8 mas parallax) is "
     "performed with the released scripts; absolute magnitudes combine the "
     "parallaxes with the spectral types. <b>Deliverables and timeline.</b> "
     "Reduced spectra and the astrometric table enter MAST under the "
     "12-month exclusive-access rule, then public; the analysis scripts, "
     "intermediate products and the final catalog (types, distances, "
     "kinematics) are released with the data on the project repository, as "
     "for every product of this program since its first release. First "
     "spectra are expected within weeks of the earliest 2028B windows; the "
     "full program completes within the Cycle 7 year.")

# ---------------------------------------------------------------- 9
chapter(story, '9. Data, anonymity, and community')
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
     "call. Updated in the 12th revision tour (16 Dec 2026): acquisition "
     "strategy (NIRCam snapshots + referenced blind pointings), four "
     "parallax-phased track-B epochs, ETC anchor reconciled with the published "
     "benchmark, data-reduction plan added; the anonymization protocol "
     "(strip author names, repository and archive links from the submission "
     "version) is detailed in the preparation dossier. Updated in the 17th "
     "revision (16 Dec 2026): track A restored to all 21 motion-confirmed "
     "targets after re-sourcing the Cycle 6 GO size categories (JDox, "
     "published 2026-07-20: Medium > 50 and <= 130 h) — the former 75 h "
     "ceiling dated from cycles 1-3.")

# ---------------------------------------------------------------- 10
chapter(story, '10. Preparation status and next steps')
para(story,
     "The French working draft listed six preparation steps; three of them "
     "were executed in December 2026 and feed the present document. The table "
     "below tracks the state of play; the remaining steps are scheduled "
     "against the call calendar.")
data_table(story, ['Step', 'Status'], [
    ['English translation of the case', 'DONE — this document (submission draft)'],
    ['MAST duplicate screen (CAOM cone searches, method validated)',
     'RE-RUN Dec. 2026, proper-motion aware (36 queries, cones 20–35 arcsec): '
     '0 JWST duplicate on the 34 screened fields; J181011.19+654319.0 and '
     'J182341.71+631525.0 re-queried, no JWST match; 1 field pending in the '
     'portal only (J065229.89−595729.9, API timeout ×2); to be refreshed '
     'after the Cycle 6 results (March 2027)'],
    ['ETC parameter set + published noise budget (28 targets)',
     'DONE — companion dossier: F444W ≈ AB 19.0–20.3 (W2 + 3.34 ± 0.6, Jarrett '
     '2011; 17th revision: empirical per-type color term and 0.32 mag '
     'scatter measured on the 123 cross-matched SPHEREx spectra); '
     'spectroscopy S/N ≈ 103 per element '
     'at 2 h on source on the 4.0 µm continuum, ~7 min to S/N 25 there; in '
     'the 3.3 µm CH4 typing band the measured SPHEREx flux ratios give '
     'S/N ≈ 7-11 per element (combined depth detection ≈ 10-30σ per visit); '
     'per-target budget released '
     '(byw_bruit_par_cible.csv); the model reproduces the JDox benchmark '
     '(S/N = 10 at AB 24.5 in 10 ks — the tour-10 "2 mag below" anchor was a '
     'scaling error, corrected tour 12)'],
    ['APT target files (Target Importer format)',
     'DONE — cibles_apt_import.csv (28, proper motions filled in at the '
     'CatWISE2020 epoch MJD 57170) and byw_metallicite_7_apt.csv (7)'],
    ['Official ETC runs (STScI account) and APT visit skeleton (4-epoch '
     'parallax constraints, acquisition snapshots, WATA-CLEAR tests)',
     'PENDING — JDox entry sheet ready (byw_etc_jdox_saisie.csv, extended '
     'tour 12); to run when the call opens (~July 2027)'],
    ['UNWISE/NEOWISE multi-epoch stacking to reinforce the track-B proper '
     "motions before submission; Cycle 6 approved-program cross-check (March 2027); coordination with the "
     "Backyard Worlds team (email prepared, not yet sent; December 2026); refounded DDT pilot "
     "decision for the reddest trio",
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
    "Cepeda-Arroita, R. C., & Rebolo, R., 2026, “New cold brown dwarfs with "
    "SPHEREx” (452 new T/Y dwarfs, 296 confirmed, 3 among the 28 catalog "
    "candidates), arXiv:2611.37777.",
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
    "NASA, 2026, “NASA Volunteers Double Known Population of Brown Dwarfs” (press release; 200,000 volunteers, 16 years of WISE/NEOWISE data).",
    "Meisner, A. M., et al., 2024, “Cool Neighbors: Combining Artificial "
    "Intelligence and Citizen Science to Find Brown Dwarfs”, Citizen Science: Theory and Practice, DOI 10.5334/cstp.737.",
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
