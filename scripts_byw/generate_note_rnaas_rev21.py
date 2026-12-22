#!/usr/bin/env python3
"""Note RNAAS rev. 21 (v26) — générateur consolidé.

Reconstruit la note « Gaia DR4 Parallaxes Anchor the Backyard Worlds: Planet 9
Distance Scale — with SPHEREx color sequences (rev. 21) » depuis une source
unique : faits_canoniques_v26.json + croisement_complet.csv (Table 2
recalculée, bins entiers, médianes des valeurs définies, n.d. si < 3 mesures).

Corrections v26 appliquées :
  (2) abstract : 5,5× attaché aux 120 ancrages, 5,9× aux 130 ;
  (8) footer « 20th revision » → « 21st revision » (header de page) ;
  (8) phrases corrompues par les indices réparées (M_G, d_b, v_tan, G stray) ;
  LOOCV harmonisés sur les valeurs canoniques recalculées
  (79,1 % / 82,3 % / 84,2 % — n = 115/113/158) ;
  Table 2 entièrement recalculée depuis croisement_complet.csv.

Le compteur de mots est publié (la rev. 21 dépasse le format RNAAS strict —
documenté ; la scission Note I/Note II est le traitement, cf. v27).
Sortie : download/draft_note_rnaas_gaia_dr4_en_rev21.pdf
"""
import json
import os
import re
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
from reportlab.platypus import (HRFlowable, Image, KeepTogether, PageBreak,
                                Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/download/draft_note_rnaas_gaia_dr4_en_rev21.pdf'
FAITS = json.load(open(f'{ROOT}/download/faits_canoniques_v26.json',
                       encoding='utf-8'))
CR = f'{ROOT}/download/donnees/croisement_complet.csv'
FIG = f'{ROOT}/download/graphiques'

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

# ------------------------------------------------- table 2 recalculée
cr = pd.read_csv(CR)


def bin_int(t):
    m = re.match(r'^([LT])(\d+)(?:\.5)?$', t)
    return f'{m.group(1)}{m.group(2)}'


cr['classe'] = cr['type_spectral'].map(bin_int)
COLS = ['c_D1_D2', 'c_D2_D3', 'c_D3_D4', 'c_D4_D5', 'c_D5_D6', 'w2_w3']
ORDER = [f'L{i}' for i in range(10)] + [f'T{i}' for i in range(10)]
T2 = []
for c in ORDER:
    df = cr[cr['classe'] == c]
    if not len(df):
        continue
    row = [c, str(len(df))]
    for col in COLS:
        s = df[col].dropna()
        row.append(f'{s.median():.2f}' if len(s) >= 3 else 'n.d.')
    T2.append(row)
assert len(T2) == 17 and T2[0][0] == 'L0'
assert T2[0] == ['L0', '8', '0.91', '0.10', '-0.43', '-0.35', '-0.58', '1.95']
assert T2[-1][0] == 'T9' and T2[-1][7] == '3.80'

S = {}
S['body'] = ParagraphStyle('Body', fontName='FreeSerif', fontSize=10.5,
                           leading=15.5, alignment=TA_JUSTIFY,
                           textColor=TEXT_PRIMARY, spaceAfter=8)
S['title'] = ParagraphStyle('Title', fontName='FreeSerif', fontSize=16,
                            leading=21, alignment=TA_CENTER,
                            textColor=HEADER_FILL, spaceAfter=6)
S['author'] = ParagraphStyle('Author', fontName='FreeSerif', fontSize=11,
                             leading=15, alignment=TA_CENTER,
                             textColor=TEXT_PRIMARY, spaceAfter=2)
S['meta'] = ParagraphStyle('Meta', fontName='FreeSerif', fontSize=9,
                          leading=12.5, alignment=TA_CENTER,
                          textColor=TEXT_MUTED, spaceAfter=4)
S['abstract'] = ParagraphStyle('Abstract', fontName='FreeSerif', fontSize=9.5,
                               leading=13.5, alignment=TA_JUSTIFY,
                               textColor=TEXT_PRIMARY, leftIndent=20,
                               rightIndent=20, spaceAfter=10)
S['h1'] = ParagraphStyle('H1n', fontName='FreeSerif', fontSize=12.5,
                         leading=16, textColor=HEADER_FILL,
                         spaceBefore=10, spaceAfter=3)
S['caption'] = ParagraphStyle('Caption', fontName='FreeSerif', fontSize=8.5,
                              leading=11.5, alignment=TA_CENTER,
                              textColor=TEXT_MUTED)
S['th'] = ParagraphStyle('TH', fontName='FreeSerif', fontSize=8.5,
                         leading=11, alignment=TA_CENTER, textColor=colors.white)
S['td'] = ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.5,
                         leading=11, alignment=TA_CENTER,
                         textColor=TEXT_PRIMARY)
S['ref'] = ParagraphStyle('Ref', fontName='FreeSerif', fontSize=9,
                         leading=12, firstLineIndent=-16, leftIndent=16,
                         textColor=TEXT_PRIMARY, spaceAfter=2, alignment=TA_LEFT)

# v26 : en-tête estampillé à la révision courante (21), date de production réelle
HEADER_TEXT = ('Draft Research Note — Gaia DR4 anchors vs the Backyard Worlds '
               '2026 photometric distances — 21 Dec 2026, 21st revision')
FOOTER_TEXT = ('Working draft, not submitted. Numbers recomputable from the '
               'released CSV files. AI-assisted draft (Z.ai/GLM) under the '
               'responsibility of the author.')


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


def figure(story, png, caption, max_h=250):
    from PIL import Image as PILImage
    im = PILImage.open(os.path.join(FIG, png))
    ow, oh = im.size
    ow_pt, oh_pt = ow * 72.0 / 200.0, oh * 72.0 / 200.0
    avail_w = PAGE_W - 2 * MARGIN
    ratio = min(avail_w / ow_pt, max_h / oh_pt, 1.0)
    img = Image(os.path.join(FIG, png), width=ow_pt * ratio,
                height=oh_pt * ratio)
    story.append(Spacer(1, 10))
    story.append(KeepTogether([img, Spacer(1, 5),
                               Paragraph(caption, S['caption'])]))
    story.append(Spacer(1, 10))


story = []

# ----------------------------------------------------------------- title
para(story, 'Gaia DR4 Parallaxes Anchor the Backyard Worlds: Planet 9 '
            'Distance Scale: a ×1.12–1.28 Nearby Offset and a '
            'Selection-driven Break beyond a Fitted 112 Parsecs — with '
            'SPHEREx color sequences (rev. 21)', 'title')
para(story, 'Alexis Lopez', 'author')
para(story, 'Independent analysis of public data — working manuscript '
            '(not submitted), 21 December 2026, produced with the '
            'assistance of an AI agent (Z.ai, GLM) under the direction of '
            'the responsible author; all numbers are recomputable from the '
            'released files.', 'meta')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

# résumé — correction (2) : 5,5× aux 120 ancrages, 5,9× aux 130
para(story,
     '<b>Abstract.</b> The Backyard Worlds: Planet 9 catalog (Schneider '
     'et al. 2026) delivers 3,006 L/T dwarf candidates whose only distance '
     'scale is photometric. Cross-matching with Gaia DR4 recovers 171 of '
     '177 Gaia-detected sources and isolates 120 parallaxes at ≥ 3σ — '
     '<b>5.5 times the DR3 yield</b> (120/22 = 5.45); the full-catalog '
     'sweep extends them to <b>130 anchors, 5.9 times the DR3 yield</b> '
     '(130/22 = 5.91). A hierarchical Bayesian model (parallax errors '
     'propagated, break fitted rather than assumed) gives a near-regime '
     'underestimate of ×1.25 [1.19–1.31]; across estimators (full sample '
     '×1.12, Lutz–Kelker ×1.28) the published interval is ×1.12–1.28. The '
     'break is fitted at 112 pc [100–124] (a selection-free refit on all '
     '171 matches moves it to 107 pc [96–118], near offset ×1.20). Beyond '
     'the break, Gaia&rsquo;s G ≤ 21 selection alone reproduces the '
     'apparent factor-2 shortfall (Malmquist). The 18 distant anchors are '
     'overbright in M<sub>G</sub> by 1.6 mag and kinematically hot; '
     'submission of this note is explicitly conditional on a test '
     'spectrum. All files are released.', 'abstract')

# ----------------------------------------------------------------- 1
story.append(Paragraph('<b>1.&nbsp; Introduction</b>', S['h1']))
para(story,
     'Backyard Worlds: Planet 9 enlists volunteers to search WISE/NEOWISE '
     'images for nearby brown dwarfs; its 2026 release (Schneider et al. '
     '2026) more than doubles the known census with 3,006 motion-confirmed '
     'L/T candidates. Each source carries a photometric distance built from '
     'apparent magnitudes and magnitude–type relations calibrated on the '
     '20 pc census (Kirkpatrick et al. 2021). These distances drive every '
     'downstream use — tangential velocities, subdwarf selection, '
     'prioritization — yet the catalog retains no Gaia astrometry. The '
     'concern is metallicity: a metal-poor subdwarf is bluer at fixed type, '
     'so field relations assign it a later type at an underestimated '
     'distance. This note checks the catalog distance scale against Gaia '
     'DR4 (66-month solution, released 2 December 2026).')

# ----------------------------------------------------------------- 2
story.append(Paragraph('<b>2.&nbsp; Data and Method</b>', S['h1']))
para(story,
     'I queried the Gaia ESA archive (TAP, 2″ cones, epoch 2016.0) for the '
     '177 Gaia-detected sources. 171 recover with |ΔG| ≤ 0.2 mag (median '
     'separation 0.29″), and the DR4 and CatWISE proper motions agree '
     '(median residual 6 mas yr<sup>-1</sup>; 118/120 within 30). DR4 '
     'improves the median parallax signal-to-noise by 1.49 and yields 120 '
     'anchors at ≥ 3σ at G = 19.2–21.2; the sweep of the remaining 2,915 '
     'candidates adds 10 more (all L0–L4.5 within 120 pc, flagged at the '
     'G ≈ 21 limit), for 130 anchors. For each anchor I form the '
     'photometric-to-Gaia distance ratio, substitute Gaia distances into '
     'the composite spectroscopic ranking, and recompute '
     'M<sub>G</sub>. Systematics are propagated by a hierarchical Bayesian '
     'model: each anchor&rsquo;s parallax enters the likelihood with its '
     'DR4 error through a latent true distance, the population ratio is '
     'lognormal per regime with a fitted break d ∼ U(60, 200) pc, and '
     'flagged anchors carry a fitted offset — subsuming the Lutz–Kelker '
     'Monte-Carlo and ± 0.02 mas zero point.')

# ----------------------------------------------------------------- 3
story.append(Paragraph('<b>3.&nbsp; Results</b>', S['h1']))
para(story,
     'Of the 130 anchors, the fitted break assigns 112 to the near and 18 '
     'to the far regime. The near-regime ratio is 0.89 on the full sample, '
     'but flagged parallaxes pull it toward agreement: the hierarchical '
     'model quantifies the flag offset at ×1.18 [1.12–1.24] — flagged '
     'parallaxes behave as if biased high, as the DR4 flag warns. On the '
     'clean population the underestimate is ×1.25 [1.19–1.31] (95%: '
     '1.12–1.37); across estimators (full sample ×1.12, clean ×1.27, '
     'Lutz–Kelker ×1.28, selection-free refit on all 133 measured '
     'parallaxes ×1.20 [1.14–1.25]) the defensible interval is '
     '×1.12–1.28: the amplitude is an interval, only its sign is settled. '
     'The break itself is fitted at 112 pc [100–124] (95%: 90–134): the '
     'fixed 120 pc of earlier revisions was an a posteriori defensible '
     'choice, now justified rather than assumed. Beyond the break the '
     'ratio falls to 0.50, but a simulated disk population with no '
     'intrinsic offset reproduces it (0.44–0.60 for luminosity scatter '
     '0.5–1.2 mag) — the far regime is dominated by Gaia&rsquo;s G ≤ 21 '
     'selection (Malmquist), so their Gaia distances stand. The 18 distant '
     'anchors are overbright for their L0–L2.5 types (M<sub>G</sub> median '
     '14.9, versus 16.7 nearby) and kinematically hot (median '
     'v<sub>tan</sub> 109 km s<sup>-1</sup>; 11/18 above 100, up to 206). '
     'Three anchors sit below 0.4 (J011705.60−482856.9, '
     'J213116.50−125010.1, J010004.35−494635.9). Substituting Gaia '
     'distances into the ranking moves objects markedly (37 rise, 93 fall; '
     'median 201 places).')

story.append(Paragraph('<b>3.1&nbsp; A conditional, type-restricted '
                        'prescription</b>', S['h1']))
para(story,
     'The prescription (Table 1): apply the near factor to calibrated types '
     '(L0–L3, 87% of anchors) below the fitted break, as the interval '
     '×1.12–1.28; do not rescale the far anchors — the selection model '
     'reproduces their ratio with no intrinsic offset, so Gaia distances '
     'stand and spectra decide. The disk sequence at the Gaia limit '
     '(M<sub>G</sub> = 0.34 × spt + 12.8, RMS 0.57 mag; distant anchors '
     'sit 1.6 mag above it) and the 120-anchor table are released.')

t1 = Table(
    [[Paragraph('<b>Regime</b>', S['th']),
      Paragraph('<b>N</b>', S['th']),
      Paragraph('<b>d<sub>phot</sub>/d<sub>Gaia</sub> '
                '(hierarchical, 68% CI)</b>', S['th']),
      Paragraph('<b>Prescription</b>', S['th'])],
     [Paragraph('d &lt; d<sub>b</sub> = 112 pc', S['td']),
      Paragraph('112', S['td']),
      Paragraph('1/1.25 [0.76–0.84] — clean population (published '
                'interval); flagged anchors (fitted) excluded from the '
                'calibration', S['td']),
      Paragraph('rescale L0–L3 distances by ×1.12–1.28', S['td'])],
     [Paragraph('d ≥ d<sub>b</sub> (fitted)', S['td']),
      Paragraph('18', S['td']),
      Paragraph('0.50 — selection-dominated', S['td']),
      Paragraph('no rescaling — Gaia distances stand; spectra decide',
                S['td'])]],
    colWidths=[0.24 * (PAGE_W - 2 * MARGIN),
               0.06 * (PAGE_W - 2 * MARGIN),
               0.38 * (PAGE_W - 2 * MARGIN),
               0.32 * (PAGE_W - 2 * MARGIN)])
t1.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('LEFTPADDING', (0, 0), (-1, -1), 5),
    ('RIGHTPADDING', (0, 0), (-1, -1), 5),
    ('TOPPADDING', (0, 0), (-1, -1), 4),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
]))
story.append(Spacer(1, 6))
story.append(KeepTogether([t1, Spacer(1, 4), Paragraph(
    'Table 1 — Hierarchical two-regime prescription: regimes split at the '
    'FITTED break d<sub>b</sub> = 112 pc [100–124]; near-regime amplitude '
    'published as the interval ×1.12–1.28 across estimators; parallax '
    'errors propagated (seed 20261216). The 120-anchor table and the '
    'posterior draws are released.', S['caption'])]))
story.append(Spacer(1, 6))

story.append(Paragraph('<b>3.2&nbsp; SPHEREx color sequences and their '
                        'discriminative power</b>', S['h1']))
para(story,
     'A second, independent color scale now exists for the same sample: '
     'the SPHEREx DR1 stacked photometry of this run (163 Backyard Worlds '
     'L/T candidates, 65 epochs median, weighted co-addition). Five '
     'consecutive AB colors — D1–D2 (0.92→1.36 µm), D2–D3 (1.36→2.02), '
     'D3–D4 (2.02→3.12), D4–D5 (3.12→4.12) and D5–D6 (4.12→4.71) — are '
     'defined for 115 of the 163 targets (positive stacked fluxes), and '
     'AllWISE W2–W3 cross-matches cover 158/163 (median separation '
     '1.0″; the W2 agreement with the catalog is −0.03 mag median). '
     'Table 2 gives the median sequences per class; Fig. 1 and 2 show the '
     'colors against type.')

figure(story, 'fig_couleurs_type.png',
       'Figure 1 — Five consecutive SPHEREx colors vs spectral type '
       '(115 targets with complete stacked colors).')
figure(story, 'fig_w2w3_type.png',
       'Figure 2 — AllWISE W2–W3 vs type; medians per class rise from '
       '1.5–1.9 (L) to 3.8 (T9).')

para(story,
     'The monotonic methane sequence is confirmed in W2–W3 '
     '(ρ<sub>spt</sub> = +0.42, n=158, Spearman). The SPHEREx colors tell '
     'a different, more sobering story: D1–D2 and D2–D3 carry a weak '
     'negative rank correlation with type (ρ = −0.24, −0.31), D3–D4, '
     'D4–D5 and D5–D6 essentially none (|ρ| ≤ 0.05) once the per-class '
     'scatter (IQR 0.6–1.9 mag) is accounted for; only the L/T ensemble '
     'means of D5–D6 invert sign (−0.77 L vs −0.40 T median). An '
     'unsupervised k-means test (k=2–10, 50 bootstrap draws, k=3 '
     'selected: silhouette 0.29, stability 0.91) recovers no type '
     'structure: ARI against the BYW classes is 0.00 (L/T) with purity '
     '0.46, and every cluster&rsquo;s median type lands at spt ≈ 16 — '
     'the partition tracks photometric scatter, not temperature.')

figure(story, 'fig_kmeans_confusion.png',
       'Figure 3 — k-means (k=3) confusion matrix against BYW classes '
       'L0–4/L5–9/T: no cluster is type-pure.', max_h=230)

para(story,
     'The honest measure of SPHEREx&rsquo;s discriminative power is '
     'therefore supervised, not unsupervised: a leave-one-out logistic '
     'regression on the five stacked colors classifies L/T at '
     '<b>79.1 % accuracy (115 targets)</b>; adding W2–W3 changes it to '
     '<b>82.3 %</b> (113 targets with both defined; <b>W2–W3 alone: '
     '84.2 %</b>, 158 targets) — values recalculated from '
     'croisement_complet.csv (canonical v26). The five SPHEREx colors are '
     'a viable coarse L/T separator, comparable to the single WISE color, '
     'but they do not by themselves subdivide the sequence: the type '
     'information at R ≈ 40 resolving power needs the spectral slopes '
     'plus external anchors, which is exactly what the Gaia parallaxes '
     'and the prescription above provide. A caution carried over from the '
     'stacking report: 40 targets (mostly T9, χ median 26) lack at least '
     'one positive stacked flux, and their colors are not defined — '
     'the DR2 epoch gain will complete them.')

# ---- Table 2 (recalculée depuis croisement_complet.csv, bins entiers)
t2_header = [Paragraph(f'<b>{h}</b>', S['th'])
             for h in ('Type', 'n', 'D1–D2', 'D2–D3', 'D3–D4', 'D4–D5',
                       'D5–D6', 'W2–W3')]
t2_rows = [[Paragraph(str(c), S['td']) for c in row] for row in T2]
t2 = Table([t2_header] + t2_rows,
           colWidths=[0.11 * (PAGE_W - 2 * MARGIN)]
           + [0.075 * (PAGE_W - 2 * MARGIN)] * 7)
t2.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
    ('TOPPADDING', (0, 0), (-1, -1), 2.5),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
]))
story.append(Spacer(1, 6))
story.append(KeepTogether([t2, Spacer(1, 4), Paragraph(
    'Table 2 — Median SPHEREx stacked colors and AllWISE W2–W3 per class '
    '(integer bins, half-types included; n = targets of the class; median '
    'over defined values, n.d. = fewer than 3 measures; recalculated from '
    'croisement_complet.csv, v26).', S['caption'])]))
story.append(Spacer(1, 6))

# ----------------------------------------------------------------- 4
story.append(Paragraph('<b>4.&nbsp; Discussion</b>', S['h1']))
para(story,
     'Two readings fit the distant anchors. (i) Metal-poor subdwarfs: a '
     'low [Fe/H] dwarf is bluer and brighter in M<sub>G</sub> at a given '
     'type than the disk calibration, so the relation assigns a later type '
     'at a smaller distance; the kinematics (median 109, up to 206 km '
     's<sup>-1</sup>) are thick disc/halo-like. (ii) Astrometric artifacts: '
     'at G = 19–21 the parallaxes are at their limit, and DR4 flags 76% of '
     'the 130 anchors as astrometrically unreliable (mostly G &gt; 20.5); '
     'J192402.12+181726.0 moves from 16.94 ± 3.36 to 2.50 ± 2.72 mas '
     'between DR3 and DR4. The one spectroscopically typed catalog match '
     'points the same way: CWISE J110428.22+651320.0, phototyped L6, is L3 '
     'at spectrum (Honaker et al. 2026b) — suggestive at n = 1. DR4 '
     'confirms the regimes and the kinematics; only spectra settle the '
     'interpretation. Submission is split (rev. 20 onwards): the '
     'astrometric core — the 130 anchors, the ×1.12–1.28 near-regime '
     'offset, the fitted break, the selection-driven distant regime — '
     'rests on DR4 alone and is ready to submit now as Note I; the '
     'subdwarf interpretation stays conditional on a test spectrum and '
     'moves to a companion Note II — GNIRS classification of '
     'J011705.60−482856.9 or J213116.50−125010.1, or Backyard Worlds team '
     'archival spectra (coordination email drafted, not yet sent — the '
     '17th revision said &ldquo;initiated&rdquo;, corrected here). One '
     'caveat bounds the scope: the anchors are optically bright early-L '
     'dwarfs (G = 19.2–21.2; 87% L0–L3 against 33% of the catalog) — this '
     'check covers the bright, near end of the census, not its T/Y tail. '
     '<b>Relation to Burgasser et al. (2025).</b> They confirm 31 cold T '
     'subdwarfs from Backyard Worlds by spectroscopy and build a '
     'metallicity classification system for T subdwarfs (ApJ 982, 79); the '
     '18 candidates and the parent analysis&rsquo;s 15-object metallicity '
     'queue are the unconfirmed kinematic counterpart — complementary, no '
     'shared object; model fitting should use the Sonora grids (Marley '
     'et al. 2021) and their subdwarf scales.')

# ----------------------------------------------------------------- 5
story.append(Paragraph('<b>5.&nbsp; Summary and Future Work</b>', S['h1']))
para(story,
     '130 Gaia DR4 parallaxes now anchor the catalog: within the fitted '
     'break (112 pc) its photometric distances are short by ×1.12–1.28 '
     '(hierarchical ×1.25 [1.19–1.31]); beyond, the apparent factor-2 '
     'shortfall is reproduced by Gaia&rsquo;s G ≤ 21 selection alone, '
     'leaving kinematically hot, overbright anchors — a subdwarf '
     'signature awaiting spectra. The prescription (Table 1) is '
     'conditional and type-restricted, the amplitude an interval. '
     'Immediate actions: submit Note I (this astrometric core) without '
     'waiting; seek the test spectrum — GNIRS classification (Gemini '
     '2027B) of J011705 and J213116 first — for Note II; send the '
     'coordination email to the Backyard Worlds team; Euclid DR1 and LSST '
     'DR1 will supersede.')
para(story,
     '<i>Rev. 21 addition: the SPHEREx stacked colors of this run now form '
     'the catalog&rsquo;s measured color column (Table 2); their '
     'supervised L/T power (79.1 % LOOCV, 82.3 % with W2–W3) sets the '
     'expectation for the DR2 re-stack — the epoch gain should push both '
     'the coverage (115/163 complete) and the per-class scatter '
     'down.</i>')

# ----------------------------------------------------------------- refs
story.append(Paragraph('<b>References</b>', S['h1']))
refs = [
    'Schneider, A. C., et al. 2026, AJ (accepted), arXiv:2604.01323 — '
    'catalog source.',
    'Gaia Collaboration 2026, Gaia DR4 (66 months), ESA Gaia Archive — '
    'parallaxes and flags.',
    'Kirkpatrick, J. D., et al. 2021, 2024 — 20 pc census and '
    'magnitude–type relations.',
    'Burgasser, A. J., et al. 2025, ApJ, 982, 79 — cold T subdwarfs and '
    'the metallicity classification system.',
    'Marley, M. S., et al. 2021 — Sonora model grids.',
    'Honaker, E. J., et al. 2026b, arXiv:2612.08216 — spectroscopic '
    'follow-up of Backyard Worlds discoveries.',
    'Cepeda-Arroita &amp; Rebolo 2026 ; Rustamkulov et al. 2026 — SPHEREx '
    'cold-dwarf spectrophotometry (validation context).',
]
for r in refs:
    story.append(Paragraph(r, S['ref']))

# ------------------------------------------------- compteur de mots (publié)
def _plain(t):
    return re.sub(r'<[^>]+>', ' ', t)


def _para_text(el):
    if isinstance(el, Paragraph):
        t = getattr(el, 'text', None)
        if t:
            return _plain(t)
        if getattr(el, 'frags', None):
            return _plain(' '.join(f.text for f in el.frags
                                   if hasattr(f, 'text')))
        return ''
    if isinstance(el, KeepTogether):
        return ' '.join(_para_text(c) for c in getattr(el, '_content', []))
    return ''


_n_words = 0
_n_abs = 0
for _el in story:
    _w = len(_para_text(_el).split())
    _n_words += _w
    if isinstance(_el, Paragraph) and _el.style is S['abstract']:
        _n_abs = _w
print(f'Note rev. 21 (v26) : {_n_words} mots au total, '
      f'abstract {_n_abs} mots — dépassement du format RNAAS strict '
      f'(≤ 1 500 / ≤ 150) documenté ; scission Note I/Note II en vue (v27).')

# renvoi des compteurs dans les faits canoniques (consommés par §10.8)
faits = json.load(open(f'{ROOT}/download/faits_canoniques_v26.json',
                       encoding='utf-8'))
faits['note_rnaas']['mots_total'] = _n_words
faits['note_rnaas']['mots_resume'] = _n_abs
faits['note_rnaas']['loocv'] = [FAITS['classif']['loocv_5couleurs'],
                                FAITS['classif']['loocv_6var'],
                                FAITS['classif']['loocv_w2w3']]
with open(f'{ROOT}/download/faits_canoniques_v26.json', 'w',
          encoding='utf-8') as fh:
    json.dump(faits, fh, ensure_ascii=False, indent=1)

# ----------------------------------------------------------------- build
doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='Gaia DR4 Parallaxes Anchor the Backyard '
                              'Worlds Distance Scale (rev. 21, v26)',
                        author='Alexis Lopez (analyse assistée Z.ai)',
                        subject='Research Note draft — Gaia DR4 anchors and '
                                'SPHEREx color sequences')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK :', OUT)
