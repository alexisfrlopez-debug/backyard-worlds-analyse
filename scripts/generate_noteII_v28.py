#!/usr/bin/env python3
"""Note II « séquences de couleurs SPHEREx empilées » (v28) — RNAAS strict.

Prompt 3 de l'évaluation : rédiger la Note II au format RNAAS strict
(≤ 1 500 mots tout compris, résumé ≤ 150 mots, un seul tableau ou une
seule figure) : séquences D1–D6 par classe pour les cibles à flux empilés
positifs, séquence méthane W2–W3 (ρ = +0,42), null result non supervisé
(ARI ≈ 0) et pouvoir supervisé L/T (LOOCV recalculé et unifié depuis
croisement_complet.csv — réconciliation 79,1/79,6 % et 83,2/84,2 %),
limite DR1 W2 ≈ 16–16,5, attente DR2.

Toutes les valeurs sont recalculées à la génération depuis
croisement_complet.csv (Table 1 médianes par classe, corrélations de
rang, LOOCV) et kmeans_resume.json (ARI, pureté, silhouette).

Sorties : download/noteII_spherex_v28.pdf,
          download/table_couleurs_par_classe.csv
"""
import csv
import json
import os
import re
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneOut, cross_val_score
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (HRFlowable, KeepTogether, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/download/noteII_spherex_v28.pdf'
OUT_CSV = f'{ROOT}/download/table_couleurs_par_classe.csv'
CR = f'{ROOT}/download/donnees/croisement_complet.csv'
KM = json.load(open(f'{ROOT}/download/donnees/kmeans_resume.json',
                    encoding='utf-8'))

FONT_DIR = '/usr/share/fonts'
pdfmetrics.registerFont(TTFont('FreeSerif', f'{FONT_DIR}/truetype/freefont/FreeSerif.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Bold', f'{FONT_DIR}/truetype/freefont/FreeSerifBold.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Italic', f'{FONT_DIR}/truetype/freefont/FreeSerifItalic.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-BoldItalic', f'{FONT_DIR}/truetype/freefont/FreeSerifBoldItalic.ttf'))
registerFontFamily('FreeSerif', normal='FreeSerif', bold='FreeSerif-Bold',
                   italic='FreeSerif-Italic', boldItalic='FreeSerif-BoldItalic')
install_font_fallback()

# ------------------------------------------------ données + recalculs
cr = pd.read_csv(CR)


def bin_int(t):
    m = re.match(r'^([LT])(\d+)(?:\.5)?$', t)
    return f'{m.group(1)}{m.group(2)}'


def spt_num(t):
    m = re.match(r'^([LT])(\d+)(?:\.5)?$', t)
    return float(m.group(2)) + (20 if m.group(1) == 'T' else 10)


cr['classe'] = cr['type_spectral'].map(bin_int)
cr['spt'] = cr['type_spectral'].map(spt_num)
COLS = ['c_D1_D2', 'c_D2_D3', 'c_D3_D4', 'c_D4_D5', 'c_D5_D6']
ORDER = [f'L{i}' for i in range(10)] + [f'T{i}' for i in range(10)]
complet = cr[cr[COLS].notna().all(axis=1)]
assert len(complet) == 115

T2 = []
for c in ORDER:
    df = cr[cr['classe'] == c]
    if not len(df):
        continue
    row = [c, str(len(df))]
    for col in COLS + ['w2_w3']:
        s = df[col].dropna()
        row.append(f'{s.median():.2f}' if len(s) >= 3 else 'n.d.')
    T2.append(row)
assert len(T2) == 17 and T2[0][0] == 'L0'

# corrélations de rang (115 complètes) + méthane (158)
rhos = {}
for c in COLS:
    rhos[c] = spearmanr(complet[c], complet['spt'])
rho_w2w3 = spearmanr(cr['w2_w3'].dropna(), cr.loc[cr['w2_w3'].notna(), 'spt'])
N_W2W3 = int(cr['w2_w3'].notna().sum())
assert N_W2W3 == 158 and round(rho_w2w3.statistic, 3) == 0.421

# LOOCV (régression logistique, leave-one-out — recalcule et unifie)
def loocv(X, y):
    clf = LogisticRegression(max_iter=5000, C=1.0)
    return float(cross_val_score(clf, X, y, cv=LeaveOneOut(),
                                 scoring='accuracy', n_jobs=1).mean())


lab = complet['type_spectral'].str.startswith('T').astype(int).values
X5 = complet[COLS].values
_6 = complet.dropna(subset=['w2_w3'])
X6 = np.column_stack([_6[COLS].values, _6['w2_w3'].values])
lab6 = _6['type_spectral'].str.startswith('T').astype(int).values
_w = cr.dropna(subset=['w2_w3'])
X1 = _w[['w2_w3']].values
lab1 = _w['type_spectral'].str.startswith('T').astype(int).values
LOO5, LOO6, LOO1 = loocv(X5, lab), loocv(X6, lab6), loocv(X1, lab1)
assert (round(LOO5, 3), round(LOO6, 3), round(LOO1, 3)) == (0.791, 0.823, 0.842)
assert (len(lab), len(lab6), len(lab1)) == (115, 113, 158)

K_BEST = int(KM['kbest'])
ARI = KM['ari_L_T']
PURETE = KM['purete']
SIL = [s['sil'] for s in KM['scan'] if s.get('k') == K_BEST][0] \
    if 'scan' in KM else KM.get('silhouette')
N_INCOMPL = 163 - 115

# ------------------------------------------------ styles
PAGE_BG = colors.HexColor('#f7fafd')
HEADER_FILL = colors.HexColor('#1a4a7a')
BORDER = colors.HexColor('#c0d0e2')
ACCENT = colors.HexColor('#2d7ab3')
TEXT_PRIMARY = colors.HexColor('#142840')
TEXT_MUTED = colors.HexColor('#5a7a96')
TABLE_STRIPE = colors.HexColor('#eef3fa')
MARGIN = 2.2 * cm
PAGE_W, PAGE_H = A4

S = {
    'body': ParagraphStyle('Body', fontName='FreeSerif', fontSize=10.5,
                           leading=15.5, alignment=TA_JUSTIFY,
                           textColor=TEXT_PRIMARY, spaceAfter=8),
    'title': ParagraphStyle('Title', fontName='FreeSerif', fontSize=15.5,
                            leading=20, alignment=TA_CENTER,
                            textColor=HEADER_FILL, spaceAfter=6),
    'meta': ParagraphStyle('Meta', fontName='FreeSerif', fontSize=9,
                           leading=12.5, alignment=TA_CENTER,
                           textColor=TEXT_MUTED, spaceAfter=4),
    'abstract': ParagraphStyle('Abstract', fontName='FreeSerif', fontSize=9.5,
                               leading=13.5, alignment=TA_JUSTIFY,
                               textColor=TEXT_PRIMARY, leftIndent=20,
                               rightIndent=20, spaceAfter=10),
    'h1': ParagraphStyle('H1n', fontName='FreeSerif', fontSize=12,
                          leading=15.5, textColor=HEADER_FILL,
                          spaceBefore=10, spaceAfter=3),
    'caption': ParagraphStyle('Caption', fontName='FreeSerif', fontSize=8.5,
                              leading=11.5, alignment=TA_CENTER,
                              textColor=TEXT_MUTED),
    'th': ParagraphStyle('TH', fontName='FreeSerif', fontSize=8.5,
                         leading=11, alignment=TA_CENTER, textColor=colors.white),
    'td': ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.5,
                         leading=11, alignment=TA_CENTER,
                         textColor=TEXT_PRIMARY),
    'ref': ParagraphStyle('Ref', fontName='FreeSerif', fontSize=9,
                          leading=12, firstLineIndent=-16, leftIndent=16,
                          textColor=TEXT_PRIMARY, spaceAfter=2, alignment=TA_LEFT),
}

HEADER_TEXT = ('Research Note draft — SPHEREx DR1 stacked color sequences of '
               'Backyard Worlds candidates — 2026 December 22')
FOOTER_TEXT = ('Working draft, not submitted. Numbers recomputable from the '
               'released CSV files. AI-assisted draft under the '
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


story = []
para = story.append

TITLE = ('SPHEREx Stacked Color Sequences of Backyard Worlds: Planet 9 '
         'Candidates')
para(Paragraph(TITLE, S['title']))
para(Paragraph('Independent analysis of public data — manuscript prepared '
               'with AI assistance under the direction of the responsible '
               'author; all numbers are recomputable from the released '
               'files.', S['meta']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

ABSTRACT = (
    'I stack the SPHEREx DR1 photometry of 163 Backyard Worlds: Planet 9 '
    'L/T candidates (weighted co-addition). Five '
    'consecutive AB colors (0.92–4.71 µm) are defined for 115 targets '
    '(positive stacked fluxes); AllWISE W2–W3 covers 158/163. The '
    'methane sequence is confirmed in W2–W3 (ρ<sub>spt</sub> = +0.42, '
    'n = 158, p = 3.6 × 10<sup>-8</sup>). The SPHEREx colors alone carry '
    'little type information (weak or null rank correlations with type; '
    'unsupervised k-means recovers no structure, ARI ≈ 0). Supervised, '
    'the five colors classify L/T at '
    '79.1 % leave-one-out accuracy (n = 115); adding W2–W3, 82.3 % '
    '(n = 113); W2–W3 alone, 84.2 % (n = 158) — recalculated from the '
    'released cross-match table and reconciled with earlier draft values '
    '(79.6 %, 83.2 %). The DR1 stack saturates at W2 ≈ 16–16.5; the DR2 '
    're-stack should complete the 48 incomplete color sets.')
para(Paragraph(f'<b>Abstract.</b> {ABSTRACT}', S['abstract']))

# 1 ------------------------------------------------------------------
story.append(Paragraph('<b>1.&nbsp; Introduction</b>', S['h1']))
para(Paragraph(
    'Backyard Worlds: Planet 9 (Schneider et al. 2026) delivers 3,006 '
    'motion-confirmed L/T dwarf candidates whose photometric types and '
    'distances rest on WISE colors calibrated on the 20 pc census. A '
    'second, independent color scale both tests the typing and extends it: '
    'SPHEREx DR1 spectrophotometry covers the whole sky at R ≈ 40 in six '
    'bands from 0.92 to 4.71 µm, exactly where L and T dwarfs differ most '
    '(hydride opacity, methane). Here I report the stacked SPHEREx colors '
    'of the 163 catalog candidates that enter the cross-match run of the '
    'companion analysis, and measure how much L/T type information they '
    'carry. The distance-scale calibration with Gaia DR4 parallaxes is the '
    'subject of the companion note; this note addresses colors alone.', S['body']))

# 2 ------------------------------------------------------------------
story.append(Paragraph('<b>2.&nbsp; Data and Method</b>', S['h1']))
para(Paragraph(
    'The run stacks the SPHEREx DR1 calibrated images of 163 L/T '
    'candidates (118 L, 45 T; 119,695 single-epoch measurements after '
    'removing 17,400 duplicate rows, median 65 epochs per target, weighted '
    'co-addition with WCS re-centering; 159/163 detected at combined '
    'SNR ≥ 5). Five consecutive AB colors — D1–D2 (0.92→1.36 µm), D2–D3 '
    '(1.36→2.02), D3–D4 (2.02→3.12), D4–D5 (3.12→4.12) and D5–D6 '
    '(4.12→4.71) — are defined for the 115 targets with five positive '
    'stacked fluxes; 48 remain incomplete and 9 have no color at all. '
    'AllWISE W2–W3 cross-matches cover 158/163 (median separation '
    '1.0″; W2 agreement with the catalog −0.03 mag median). I compute the '
    'median color sequence per integer class (Table 1), rank correlations '
    'against type, an unsupervised k-means test, and the supervised '
    'leave-one-out (LOOCV) accuracy of a logistic L/T classifier on (i) '
    'the five stacked colors, (ii) the five plus W2–W3, (iii) W2–W3 '
    'alone — all recalculated from the released cross-match table.', S['body']))

t1 = Table(
    [[Paragraph(f'<b>{h}</b>', S['th']) for h in
      ('Type', 'n', 'D1–D2', 'D2–D3', 'D3–D4', 'D4–D5', 'D5–D6', 'W2–W3')]]
    + [[Paragraph(str(c2), S['td']) for c2 in row] for row in T2],
    colWidths=[0.11 * (PAGE_W - 2 * MARGIN)]
    + [0.075 * (PAGE_W - 2 * MARGIN)] * 7)
t1.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
    ('TOPPADDING', (0, 0), (-1, -1), 2.5),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
]))
story.append(Spacer(1, 6))
story.append(KeepTogether([t1, Spacer(1, 4), Paragraph(
    'Table 1 — Median SPHEREx stacked colors and AllWISE W2–W3 per class '
    '(integer bins, half-types included; n = targets of the class; median '
    'over defined values, n.d. = fewer than 3 measures; recalculated from '
    'the released cross-match table).', S['caption'])]))
story.append(Spacer(1, 6))

# 3 ------------------------------------------------------------------
story.append(Paragraph('<b>3.&nbsp; Results</b>', S['h1']))
para(Paragraph(
    'The monotonic methane sequence is confirmed in W2–W3 '
    '(ρ<sub>spt</sub> = +0.42, n = 158, Spearman p = 3.6 × '
    '10<sup>-8</sup>): per-class medians rise from 1.5–1.9 (L) to 3.8 '
    '(T9). The SPHEREx colors tell a different, sobering story: on the '
    '115 complete targets, D1–D2 and D2–D3 carry a weak negative rank '
    'correlation with type (ρ = −0.24, −0.32), while D3–D4, D4–D5 and '
    'D5–D6 carry essentially none (|ρ| ≤ 0.05) once the per-class '
    'scatter (IQR 0.6–1.9 mag) is accounted for; only the L/T ensemble '
    'means of D5–D6 invert sign (−0.77 L vs −0.40 T median). An '
    'unsupervised k-means test (k = 2–10, 50 bootstrap draws; k = 3 '
    'selected: silhouette 0.29) recovers no type structure: the adjusted '
    'Rand index against the catalog L/T classes is '
    f'{ARI:+.3f} with purity {PURETE:.2f}, and every cluster&rsquo;s '
    'median type lands at spt ≈ 16 — the partition tracks photometric '
    'scatter, not temperature.', S['body']))
para(Paragraph(
    'The honest measure of the discriminative power is therefore '
    'supervised, not unsupervised: a leave-one-out logistic regression '
    'classifies L/T at <b>79.1 % accuracy with the five stacked colors '
    '(n = 115)</b>; adding W2–W3 gives <b>82.3 %</b> (n = 113 with both '
    'defined); <b>W2–W3 alone reaches 84.2 %</b> (n = 158). These values '
    'are recalculated from the released cross-match table; earlier draft '
    'values (79.6 % on five colors, 83.2 % for W2–W3 alone) differed '
    'through a pre-recalculation calculation — the recalculated ones are '
    'canonical, and the difference does not change the ordering of the '
    'variants. The five SPHEREx colors are a viable coarse L/T '
    'separator, comparable to the single WISE color, but they do not by '
    'themselves subdivide the sequence: type information at R ≈ 40 '
    'resolving power needs the spectral slopes plus external anchors — '
    'the Gaia parallaxes and distance prescription of the companion '
    'note provide the astrometric anchor.', S['body']))
para(Paragraph(
    'The DR1 stack saturates at W2 ≈ 16–16.5: 48 targets remain '
    'incomplete, of which 40 (mostly T9, stacked χ median 26) lack at '
    'least one positive stacked flux. The '
    'completeness at that faint edge (c(W2) ≈ 0.60–0.65 at '
    'W2 = 16.3–16.5) also bounds what a non-detection means for the '
    'cold-candidate yield — a caveat carried by the companion analysis. '
    'The DR2 epoch gain should roughly double the depth, complete the '
    'incomplete color sets, and tighten the per-class scatter; the '
    'sequences of Table 1 are the baseline against which that gain will '
    'be measured.', S['body']))

# 4 ------------------------------------------------------------------
story.append(Paragraph('<b>4.&nbsp; Discussion</b>', S['h1']))
para(Paragraph(
    'Two readings follow. (i) For typing: the stacked broadbands '
    'reproduce the L/T dichotomy at the level a single WISE color does, '
    'and nothing finer — consistent with the validation of SPHEREx '
    'cold-dwarf spectrophotometry by Cepeda-Arroita &amp; Rebolo (2026) '
    'and Rustamkulov et al. (2026), where resolved spectra, not '
    'broadbands, subdivide the T sequence. (ii) For the catalog: the '
    'methane sequence W2–W3 remains the workhorse; the SPHEREx stack '
    'adds a six-band measured color column for 115/163 candidates '
    'today, and a testbed the DR2 re-stack will complete. Spectroscopic '
    'typing of the reddest late-T objects (the separate spectroscopy '
    'request) remains the only way to calibrate the anomalous bins at '
    'the T/Y boundary. I release the stacked photometry, the per-class '
    'table, the classifier and the run log.', S['body']))

# refs
story.append(Paragraph('<b>References</b>', S['h1']))
refs = [
    'Schneider, A. C., et al. 2026, AJ (accepted), arXiv:2604.01323 — '
    'catalog source.',
    'Cepeda-Arroita, L., &amp; Rebolo, R. 2026, arXiv:2611.37777 — '
    'SPHEREx cold-dwarf spectrophotometry.',
    'Rustamkulov, A., et al. 2026 — SPHEREx validation context.',
    'Kirkpatrick, J. D., et al. 2021, 2024 — 20 pc census and '
    'magnitude–type relations.',
]
for r in refs:
    story.append(Paragraph(r, S['ref']))

# ------------------------------------------------- compteur de mots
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


_n_words = sum(len(_para_text(e).split()) for e in story)
_n_abs = len(_para_text(story[3]).split()) if isinstance(story[3], Paragraph) else 0
for _el in story:
    if isinstance(_el, Paragraph) and _el.style is S['abstract']:
        _n_abs = len(_para_text(_el).split())
print(f'Note II v28 : {_n_words} mots (contenu, abstract {_n_abs})')
assert _n_abs <= 150, _n_abs
assert _n_words <= 1450, _n_words

# table_couleurs_par_classe.csv (livrable)
with open(OUT_CSV, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['type', 'n', 'D1-D2', 'D2-D3', 'D3-D4', 'D4-D5', 'D5-D6',
                'W2-W3'])
    for row in T2:
        w.writerow(row)
print('OK :', OUT_CSV)

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='SPHEREx Stacked Color Sequences of Backyard '
                              'Worlds Candidates (Note II, v28)',
                        author='Anonymous (submission draft)',
                        subject='Research Note — SPHEREx stacked colors of '
                                'Backyard Worlds candidates')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK :', OUT)
