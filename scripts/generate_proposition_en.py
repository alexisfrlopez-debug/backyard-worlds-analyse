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
n_mvt = int((jw['faible_mouvement'].astype(str).str.strip().str.lower()
             == 'oui').sum())
n_tot = len(jw)
print(f"Cycle 7: {n_tot} candidates; windows {tot_min}-{tot_max} d "
      f"(median {tot_med:.0f}); measured motion: {n_mvt}")

# ---------------------------------------------------------------- story
story = []

story.append(Paragraph('<b>At a glance</b>', S['h1']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=0, spaceAfter=12))
kpi_row(story, [
    ('28', 'new Y dwarf candidates (W2-only band)'),
    ('2', 'NIRCam F444W epochs per target'),
    ('≈ 70 h', 'requested time (pre-ETC estimate)'),
    (str(n_mvt) + '/28', 'candidates with a motion hint'),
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
     "NIRCam — F444W imaging, two epochs · NIRSpec — G395H/F290LP, "
     "R ≈ 2,700, fixed slit S1600A1 (2.87–5.14 µm)"],
    ['Targets', "28 new Y dwarf candidates, detected only in the W2 band "
                "(CatWISE2020)"],
    ['Requested time',
     "≈ 70 h total: ≈ 35 h imaging (56 epochs) + ≈ 35 h spectroscopy "
     "(14 confirmed candidates) — estimates to be confirmed with the ETC "
     "and APT"],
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
     "zero known objects. Yet only 7 of them show a faint proper-motion hint: "
     "the other 21 could equally well be quasars or red galaxies. We request "
     "≈ 70 hours in Cycle 7 to (i) acquire two epochs of NIRCam F444W imaging "
     "for each of the 28 candidates — measuring proper motion and parallax "
     "along the way while weeding out contaminants — and then (ii) observe "
     "with NIRSpec G395H/F290LP the candidates confirmed by their motion, to "
     "establish their spectral type, effective temperature and place in the Y "
     "dwarf sequence. If even a fraction of the candidates are confirmed, the "
     "census of confirmed Y dwarfs — a few dozen objects today — would grow "
     "significantly, with homogeneous distances and absolute magnitudes.")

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
     "looked where the automatic pipelines did not — and an "
     "astrometry-first strategy. The Gaia cross-match conducted in the "
     "catalog analysis is unambiguous on this point: for red, distant objects, "
     "photometric distances drift systematically (median ratio of 0.44 beyond "
     "120 pc), and the robust solution is to measure proper motion and "
     "parallax directly — which two well-spaced NIRCam epochs do within a "
     "single program component, with an astrometric precision out of reach "
     "from the ground for W2 ≈ 16–17 sources.")

# ---------------------------------------------------------------- 3
chapter(story, '3. Objectives')
bullets(story, [
    "<b>O1 — Identify unambiguously.</b> Separate genuine Y dwarf candidates "
    "from contaminants (quasars, red galaxies) through significant proper "
    "motion and measurable parallax over two F444W epochs.",
    "<b>O2 — Type and characterize.</b> Establish with NIRSpec G395H/F290LP "
    "(R ≈ 2,700; 2.87–5.14 µm) the spectral type of each confirmed candidate — "
    "H<sub>2</sub>O, CH<sub>4</sub>, CO bands — and constrain its effective "
    "temperature.",
    "<b>O3 — Anchor the sequence.</b> Combine parallaxes and photometry to "
    "place each confirmed dwarf in an absolute-magnitude/color diagram, "
    "extending the existing HST and JWST sequences with entirely new objects.",
])

# ---------------------------------------------------------------- 4
chapter(story, '4. Targets and selection')
para(story,
     f"The 28 candidates come exclusively from the Backyard Worlds 2026 "
     f"catalog (W2-only table); they are ranked by the composite score of the "
     f"observing plan (W2 brightness, color limit, motion hint, telescope "
     f"accessibility). {n_mvt} candidates carry a proper-motion hint — all of "
     f"low significance, requiring confirmation — and {n_tot - n_mvt} have no "
     f"measured motion at all: two-epoch imaging is therefore a mandatory "
     f"precursor to any spectroscopy. None is known to the UltraCoolSheet or "
     f"SIMBAD (8-arcsecond cones): the duplication risk with existing programs "
     f"is minimal, and the official MAST screen was executed in December 2026 "
     f"(Section 7). Table 2 details the eight highest-ranked candidates; the "
     f"complete list of 28, with visibility windows, is provided in "
     f"<i>byw_y_jwst_cycle7_plan.csv</i>.")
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
        'yes' if str(r['faible_mouvement']).strip().lower() == 'oui' else 'no',
        f"{int(r['jours_go_cycle7'])} d",
        prem,
    ])
data_table(story,
           ['No.', 'CatWISE designation', 'W2', 'W1−W2', 'Motion hint',
            'C7 days', 'First GO window'],
           c_rows, [0.05, 0.235, 0.085, 0.115, 0.095, 0.085, 0.335],
           caption="Eight highest-ranked candidates and their first "
                   "visibility window within the Cycle 7 GO period (solar "
                   "elongation 85°–135°).",
           aligns=['c', 'l', 'c', 'c', 'c', 'c', 'c'])

# ---------------------------------------------------------------- 5
chapter(story, '5. Observation plan and time budget')
para(story,
     "The program runs as two sequential components. The imaging component "
     "covers all 28 candidates: each target receives two NIRCam epochs in "
     "F444W, separated by at least 90 days — ideally 6 to 12 months — so that "
     "proper motion and parallax separate cleanly along the ecliptic; the "
     "exposure itself is short (W2 ≈ 16–17 sources yield a very high "
     "signal-to-noise ratio in minutes at 4.4 µm), the bulk of each visit "
     "being guide-star acquisition and pointing. The spectroscopic component "
     "follows the results: every candidate confirmed by its motion receives "
     "one NIRSpec G395H/F290LP spectrum in the S1600A1 fixed slit, the setting "
     "already proven on the coldest Y dwarfs. All figures below are working "
     "estimates, to be consolidated with the Exposure Time Calculator and APT "
     "during preparation.")
data_table(story,
           ['Component', 'Configuration', 'Targets', 'Unit time', 'Total'],
           [
               ['A — Astrometric imaging',
                'NIRCam F444W, 2 epochs ≥ 90 d apart', '28',
                '≈ 0.6 h per epoch', '≈ 34 h'],
               ['B — Spectroscopy',
                'NIRSpec G395H/F290LP, S1600A1 slit', '≤ 14 confirmed',
                '≈ 2.5 h (2 h on source)', '≈ 35 h'],
               ['<b>Total</b>', '—', '28 + confirmed', '—', '<b>≈ 70 h</b>'],
           ],
           [0.20, 0.30, 0.13, 0.20, 0.17],
           caption="Indicative time budget (pre-ETC). The working hypothesis — "
                   "one confirmation for two candidates — will be adjusted "
                   "after component A; unused time is returned to the "
                   "observatory.",
           aligns=['l', 'l', 'c', 'c', 'c'])
para(story,
     "Two structural safeguards. First, the astrometry-then-spectroscopy "
     "ordering protects telescope time: no NIRSpec hour is committed before "
     "proper motion has weeded out contaminants — a failed target costs only "
     "two imaging visits. Second, component A is schedulable across the year: "
     "visibility windows span the whole GO period, which smooths the load and "
     "leaves replanning margin if an epoch is missed. For the three "
     "highest-ranked candidates, which carry a motion hint, a Director's "
     "Discretionary Time request (DDT, at most about fifteen hours) on the "
     "2027 windows could get ahead of Cycle 7 — the corresponding plan is "
     "included in the same spreadsheet.")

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
    ['Fast-track alternative', '2027 DDT (≤ ~15 h, any time) for the top-3 targets'],
], [0.34, 0.66],
   caption="Projected Cycle 7 timeline, transposed from the Cycle 6 calendar "
           "published by STScI; official dates will be set by the call.",
   aligns=['l', 'l'])

# ---------------------------------------------------------------- 7
chapter(story, '7. Risks, duplication, and requirements')
bullets(story, [
    "<b>Contamination (main risk).</b> 21 of the 28 candidates have no "
    "measured proper motion: quasars or red galaxies can mimic a W2-only "
    "source. Mitigation: two-epoch imaging precedes any spectroscopy; a "
    "non-confirmed candidate consumes only ≈ 1.2 h.",
    "<b>Duplication — MAST screen executed (December 2026).</b> The official "
    "archive screen was run through the MAST CAOM cone-search API: 35 "
    "position queries covering the 28 program targets (18-arcsecond cones on "
    "catalog positions, proper motions negligible or unmeasured), the 7 "
    "metallicity-queue targets of the companion ground-based program (94-"
    "arcsecond cones centered on their 2026.5 predicted positions, covering "
    "the full 2016-2029 track for proper motions up to 0.26 arcsec/year), and "
    "one control target. The method was "
    "validated on GO-2124, whose NIRSpec G395H/S200A1 observations — the exact "
    "configuration of our component B — are correctly recovered. Result: "
    "<b>zero JWST observation</b> toward any screened candidate "
    "(unrelated HST fields exist within 18 arcsec of five candidates; no "
    "pointed Spitzer products). One program field (CWISE J065229.89−595729.9, "
    "in the Galactic plane) exceeded the API response time and must be "
    "re-checked in the MAST portal during Phase II. Two updates remain "
    "before submission: the review of Cycle 6 approved programs (announced "
    "March 2027) and the official portal screen; note that the cone search "
    "only indexes fixed targets, which is our case.",
    "<b>Fine astrometry.</b> The W2-only sources have no optical counterpart: "
    "F444W centroids (resolution ≈ 0.14 arcsec) will serve as the absolute "
    "reference; visits require precise time-stamping but no exotic "
    "instrumental requirement.",
    "<b>Scheduling.</b> Two epochs per target constrain scheduling: each "
    "target needs two windows (or one long window); every open configuration "
    "of the GO year allows it. A missed epoch rolls over to the next window "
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
     'DONE — Dec. 2026: 0 JWST duplicate on the screened candidates; 1 field '
     'pending (J065229.89−595729.9); to be refreshed after the Cycle 6 '
     'results (March 2027)'],
    ['ETC parameter set + pre-ETC photon estimates (28 targets)',
     'DONE — companion dossier: F444W ≈ AB 18.6–19.9 (W2 + 3.0 ± 0.6); '
     'imaging overhead-dominated; spectroscopy S/N ≈ 120 per element at 2 h '
     'on source, ~5 min to S/N 25 — the ≈ 2.5 h per target budget is robust'],
    ['APT target files (Target Importer format)',
     'DONE — cibles_apt_import.csv (28) and byw_metallicite_7_apt.csv (7)'],
    ['Official ETC runs (STScI account) and APT visit skeleton (2-epoch '
     'constraints, NIRSpec target acquisition)',
     'PENDING — to run when the call opens (~July 2027)'],
    ['UNWISE/NEOWISE multi-epoch stacking for proper motions before '
     'submission; Cycle 6 approved-program cross-check (March 2027); DDT '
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
    '/Author': 'Z.ai',
    '/Creator': 'Z.ai',
    '/Subject': "NIRCam/NIRSpec astrometry and spectroscopy of the 28 Y "
                "dwarf candidates of the Backyard Worlds 2026 catalog",
})
with open(OUT, 'wb') as f:
    writer.write(f)
r = PdfReader(OUT)
print('OK:', OUT, '|', len(r.pages), 'pages')
