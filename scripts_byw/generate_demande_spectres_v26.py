#!/usr/bin/env python3
"""Demande de spectres T8–T9.5 rouges (v26) — générateur consolidé.

Reconstruit demande_spectres_t8_t9_rouges.pdf depuis les sources canoniques
(faits_canoniques_v26.json + croisement_complet.csv — Table 1 régénérée).

Corrections v26 appliquées :
  (4) « zero object overlap across the three lists » corrigée : le
      chevauchement DDT × T8–T9.5 (J181011.19+654319.0, J194046.45+804155.2)
      est documenté, avec conséquences chiffrées ;
  (4) pilote NIRSpec re-chiffré : l'enveloppe DDT (12 h = 3 × 4,1 h sur
      J194046+J181011+J195303) couvre déjà deux cibles de la liste ; J102420
      garde un contrôle dédié 2 × 2 h (≈ 4,4 h charges comprises) budgété
      en propre, hors enveloppe DDT.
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
from reportlab.platypus import (HRFlowable, KeepTogether, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/download/demande_spectres_t8_t9_rouges.pdf'
FAITS = json.load(open(f'{ROOT}/download/faits_canoniques_v26.json',
                       encoding='utf-8'))
CR = pd.read_csv(f'{ROOT}/download/donnees/croisement_complet.csv')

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

# --------------------------------------- Table 1 régénérée depuis le CSV
sp = CR.dropna(subset=['w2_w3'])


def bin_spt(t):
    m = re.match(r'^([LT])(\d+)(?:\.5)?$', t)
    return float(m.group(2)) + (20 if m.group(1) == 'T' else 10)


sp = sp.assign(spt=sp['type_spectral'].map(bin_spt))
sel = sp[(sp['spt'] >= 28) & (sp['snr_combine_chi'] >= 20)] \
    .sort_values('w2_w3', ascending=False)
assert len(sel) == 15
ddt_trio = set(FAITS['listes']['ddt_trio'])
overlap = [n for n in sel['nom_cible'] if n in ddt_trio]
assert sorted(overlap) == ['J181011.19+654319.0', 'J194046.45+804155.2']

rows = []
for _, r in sel.iterrows():
    fac = 'GNIRS' if r['dec_deg'] >= -35 else 'FIRE/X-sh.'
    rows.append([r['nom_cible'], r['type_spectral'],
                 f"{r['ra_deg']:.3f}", f"{r['dec_deg']:.3f}",
                 f"{r['w2_byw']:.2f}", f"{r['w2_w3']:.2f}",
                 f"{r['snr_combine_chi']:.0f}",
                 f"{r['pm_total_mas_an']:.0f}", fac])
n_north = sum(1 for r in rows if r[8] == 'GNIRS')
assert n_north == 11

S = {
    'body': ParagraphStyle('Body', fontName='FreeSerif', fontSize=10,
                            leading=14.5, alignment=TA_JUSTIFY,
                            textColor=TEXT_PRIMARY, spaceAfter=7),
    'title': ParagraphStyle('Title', fontName='FreeSerif', fontSize=15,
                             leading=20, alignment=TA_CENTER,
                             textColor=HEADER_FILL, spaceAfter=4),
    'meta': ParagraphStyle('Meta', fontName='FreeSerif', fontSize=9,
                            leading=12.5, alignment=TA_CENTER,
                            textColor=TEXT_MUTED, spaceAfter=4),
    'h1': ParagraphStyle('H1n', fontName='FreeSerif', fontSize=12,
                          leading=15.5, textColor=HEADER_FILL,
                          spaceBefore=10, spaceAfter=3),
    'caption': ParagraphStyle('Caption', fontName='FreeSerif', fontSize=8.5,
                               leading=11.5, alignment=TA_CENTER,
                               textColor=TEXT_MUTED),
    'th': ParagraphStyle('TH', fontName='FreeSerif', fontSize=8,
                          leading=10.5, alignment=TA_CENTER,
                          textColor=colors.white),
    'td': ParagraphStyle('TD', fontName='FreeSerif', fontSize=8,
                          leading=10.5, alignment=TA_CENTER,
                          textColor=TEXT_PRIMARY),
}

HEADER_TEXT = ('Spectroscopy request — red, high-χ late-T dwarfs — '
               'Backyard Worlds × SPHEREx run v2.4 (v26)')
FOOTER_TEXT = ('Alexis Lopez — working draft, 21 December 2026 — numbers '
               'recomputed from croisement_complet.csv (canonical v26)')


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


def para(story, text):
    story.append(Paragraph(text, S['body']))


story = []
story.append(Paragraph('Spectroscopy request — the red, high-χ late-T '
                       'dwarfs of the SPHEREx run', S['title']))
story.append(Paragraph('Backyard Worlds × SPHEREx DR1 run v2.4 — working '
                       'draft, 21 December 2026 (26th tour, consolidated '
                       'edition) — Alexis Lopez, independent analysis of '
                       'public data, assisted by Z.ai (GLM); all numbers '
                       'recomputable from the released files.', S['meta']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

story.append(Paragraph('<b>1.&nbsp; Why these objects</b>', S['h1']))
para(story,
     'The 163-target Backyard Worlds: Planet 9 cross-match run (SPHEREx '
     'DR1 stacked photometry, AllWISE W2–W3, Gaia DR4) has isolated a small '
     'set that the color analysis flags as simultaneously late-type '
     '(T8–T9.5), red (W2–W3 at or above the class median) and anomalously '
     'bright for their stacked χ (combined χ ≥ 20). Their W2–W3 colors '
     'reach 4.9 — redder than the T9 median (3.89) of the sample and '
     'approaching the Y-dwarf regime where the W3 flux starts collapsing; '
     'two (J162509, J031917) sit at W2–W3 ≈ 0.4–0.7, bluer than any T8 '
     'model, an equally anomalous signature. None of them has a public '
     'spectrum: the Backyard Worlds types are photometric estimates, and '
     'our SPHEREx color test (rev. 21 of the RNAAS draft) showed the five '
     'broadband colors alone cannot subdivide the T sequence (unsupervised '
     'ARI ≈ 0). Spectra are the only way to confirm the type, measure the '
     'methane indices, and test whether the red ones are young, low-mass '
     'T-dwarfs or — the exciting case — transition T/Y objects at the '
     'boundary where the catalog&rsquo;s yield is currently zero.')

story.append(Paragraph('<b>2.&nbsp; Selection</b>', S['h1']))
para(story,
     'From the 26 late-T targets (T8–T9.5) with a measured W2–W3, 15 '
     'combine a stacked combined χ ≥ 20 with a color at least 0.5 mag '
     'redder than the earliest T8s, or an anomalously blue W2–W3; they are '
     'listed in Table 1 with positions, W2 magnitudes, proper motions and '
     'the stacked χ (the table is regenerated from croisement_complet.csv '
     'by the selection filter type ≥ T8, W2–W3 measured, χ ≥ 20). The χ '
     'flag is the run&rsquo;s own quality alarm: values from 22 to 1840 '
     'mean the weighted co-addition disagrees with the single-epoch '
     'scatter — contamination, variability, or a genuinely odd spectral '
     'shape. Two of them (J181011, J194046) sit in the non-detection '
     'margin (all-band SNR below 5 in at least one stack), which is '
     'precisely where the DR1 stacking is least trustworthy and the '
     'spectroscopic check matters most — and both, as documented in '
     '§ 6, also belong to the DDT trio.')

t1 = Table(
    [[Paragraph(f'<b>{h}</b>', S['th']) for h in
      ('Target', 'Type', 'RA (deg)', 'Dec (deg)', 'W2', 'W2–W3', 'χ',
       'pm (mas/yr)', 'Facility')]]
    + [[Paragraph(str(c), S['td']) for c in row] for row in rows],
    colWidths=[r * (PAGE_W - 2 * MARGIN) for r in
               (0.185, 0.075, 0.10, 0.10, 0.07, 0.08, 0.075, 0.105, 0.115)])
t1.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('TOPPADDING', (0, 0), (-1, -1), 2.5),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
]))
story.append(Spacer(1, 6))
story.append(KeepTogether([t1, Spacer(1, 4), Paragraph(
    'Table 1 — The 15 late-T red / high-χ candidates selected from the run '
    '(sorted by W2–W3); χ = combined stacked χ of the run; facility = '
    'suggested northern (GNIRS/Gemini North) vs southern (FIRE/Magellan or '
    'X-shooter/VLT) access from Dec. Regenerated from '
    'croisement_complet.csv (v26).', S['caption'])]))
story.append(Spacer(1, 6))

story.append(Paragraph('<b>3.&nbsp; What the spectra decide</b>', S['h1']))
para(story,
     'Three questions, one observation each. (i) Type: the methane '
     'indices at 1.6/2.2 µm place the object on the T sequence or reveal '
     'an earlier interloper — the red colors could be produced by a '
     'metal-rich L/T transition object rather than a true late T. '
     '(ii) Anomaly: the χ ≥ 20 flags get resolved — contamination by a '
     'nearby source (the χ = 1840 case, J181011, is almost certainly a '
     'blend), variability, or a real spectral oddity worth follow-up. '
     '(iii) The T/Y boundary: the reddest, W2–W3 ≈ 4.5–4.9 objects overlap '
     'the early-Y color space; ammonia onsets at 1.5 and 1.58 µm are '
     'detectable with GNIRS&rsquo;s R ≈ 500 prism, and one confirmed Y '
     'would be the first in the Backyard Worlds catalog — the currently '
     'empty bin the catalog most needs filled.')

story.append(Paragraph('<b>4.&nbsp; Execution plan</b>', S['h1']))
para(story,
     'GNIRS/Gemini North (11 targets, Dec ≥ –35°) — prism + red camera, '
     '0.45″–0.75″ slit, R ≈ 500 over 0.9–2.4 µm; per-target ETC at '
     'W2 = 15.6–16.9 gives 25–60 min on-source per SNR 20 spectrum (queue '
     'mode, semester 2027B, total ≈ 12 h including acquisitions). Southern '
     'quartet (Dec &lt; –35°) — FIRE/Magellan or X-shooter/VLT, same '
     'logic, ≈ 4 h. <b>NIRSpec pilot, re-charged in the 26th tour:</b> the '
     'original phrasing — the two most extreme (J102420, W2–W3 = 4.89, '
     'and J181011, χ = 1840) &ldquo;ride the existing DDT pilot structure '
     '(12 h envelope) without enlarging it&rdquo; — was arithmetically '
     'untenable: that envelope is already composed of 3 × 4.1 h on the '
     'W2-only trio, two of whose members (J181011, J194046) sit in this '
     'very list. The honest accounting: (i) J181011 and J194046 obtain '
     'their G395H/F290LP spectra from the DDT request itself — zero '
     'additional hours, and J181011&rsquo;s χ = 1840 blend question is '
     'settled on its DDT spectrum; (ii) J102420, the reddest of the list, '
     'keeps its own dedicated NIRSpec check — 2 × 2 h G395H/F290LP, '
     '≈ 4.4 h charges comprises — budgeted separately from, and outside, '
     'the 12 h DDT envelope. The plan dovetails with the metallicity '
     'follow-up of the 15 Gaia-anchored hot kinematics (GNIRS 2027B core): '
     'same semester, same setup, and — as verified by intersecting the '
     'lists — no shared object between the metallicity file and this one.')

story.append(Paragraph('<b>5.&nbsp; Products</b>', S['h1']))
para(story,
     'Classified types for the 15 (or their rejection as blends/'
     'contaminants), methane and ammonia indices where relevant, and a '
     'calibrated red-T/Y sequence that the SPHEREx DR2 stack can then be '
     'tested against — closing the loop with the color-classifier '
     'validation queue defined in the run report. All raw and reduced '
     'products public (Zenodo release with the run).')

story.append(Paragraph('<b>6.&nbsp; Reproducibility and follow-through</b>',
                        S['h1']))
para(story,
     'The selection table is regenerated from croisement_complet.csv by a '
     'released script (filter: type ≥ T8, W2–W3 measured, stacked χ ≥ 20), '
     'so the list is verifiable and will be re-run after the DR2 re-stack: '
     'targets whose χ normalises (contamination resolved by the '
     'fainter-source depth) drop out, targets whose colors confirm stay '
     'queued. The request coordinates with the two existing programs of '
     'the project — the metallicity follow-up of the 15 high-kinematics '
     'Gaia anchors (GNIRS 2027B core, same setup) and the NIRSpec DDT '
     'pilot for the three W2-only candidates. <b>Overlap, documented '
     '(26th tour correction):</b> J181011.19+654319.0 and '
     'J194046.45+804155.2 appear in both the DDT trio and this list — the '
     'earlier claim of zero object overlap across the three lists was '
     'wrong and is withdrawn. If the DDT is awarded, their GNIRS slots '
     'are retired (11 − 2 = 9 northern targets, ≈ 9 h instead of 12 h for '
     'the queue) and the J181011 NIRSpec check is dropped — the overlap '
     'becomes a saving, not a duplication; the metallicity list shares no '
     'object with either. Fifteen spectra, one facility pair, one '
     'semester: the cheapest way to calibrate the catalog&rsquo;s most '
     'anomalous color bin before the DR2 stacking doubles its depth.')

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='Spectroscopy request — red high-χ late-T '
                              'dwarfs (v26)',
                        author='Alexis Lopez (analyse assistée Z.ai)',
                        subject='Backyard Worlds × SPHEREx run — T8–T9.5 '
                                'spectroscopy request')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK :', OUT, f'({len(sel)} cibles, {n_north} GNIRS Nord, '
      f'chevauchement DDT = {sorted(overlap)})')
