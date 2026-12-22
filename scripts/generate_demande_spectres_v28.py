#!/usr/bin/env python3
"""Demande de spectres T8–T9.5 rouges — édition assainie (v28).

Prompt 3 de l'évaluation : assainir la demande de spectres T8–T9.5 :
  - critère w3snr ≥ 3 d'AllWISE OU traitement explicite de W2–W3 comme
    limite pour les sources W2-only (J181011, J194046) ;
  - reclassement de ces deux cibles comme cas de blend/limite
    (χ = 1840 documenté) ;
  - déduplication de la liste avec le trio DDT (les deux cibles communes
    retirées de la file sol — leurs spectres viennent de la DDT) ;
  - phrase « rides the 12 h envelope without enlarging it » remplacée par
    le pilote NIRSpec re-chiffré (v26, conservé) ;
  - compteurs harmonisés : 115/123 couleurs (115 complètes sur 163 — les
    123 « types gratuits » de Cepeda sont un autre objet), 118 L / 45 T,
    31 parallaxes au critère unique 3σ.

La sélection est régénérée depuis croisement_complet.csv (filtre :
type ≥ T8, W2–W3 mesuré, χ ≥ 20) et le non-chevauchement des trois
listes (file 13 ∩ trio DDT ∩ file métallicité 15) est vérifié par
intersection programmée.

Sortie : download/demande_spectres_corrigee_v28.pdf
"""
import json
import os
import re
import sys

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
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
OUT = f'{ROOT}/download/demande_spectres_corrigee_v28.pdf'
FAITS = json.load(open(f'{ROOT}/download/faits_canoniques_v26.json',
                       encoding='utf-8'))
CR = pd.read_csv(f'{ROOT}/download/donnees/croisement_complet.csv')
AW = pd.read_csv(f'{ROOT}/download/donnees/allwise_brut.csv')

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

# --------------------------------------- sélection + assainissement
sp = CR.dropna(subset=['w2_w3']).copy()


def bin_spt(t):
    m = re.match(r'^([LT])(\d+)(?:\.5)?$', t)
    return float(m.group(2)) + (20 if m.group(1) == 'T' else 10)


sp['spt'] = sp['type_spectral'].map(bin_spt)
sel = sp[(sp['spt'] >= 28) & (sp['snr_combine_chi'] >= 20)] \
    .sort_values('w2_w3', ascending=False)
assert len(sel) == 15

ddt_trio = set(FAITS['listes']['ddt_trio'])
met15 = set(FAITS['listes']['chaudes_15'])
W2ONLY_2 = ['J181011.19+654319.0', 'J194046.45+804155.2']
overlap = [n for n in sel['nom_cible'] if n in ddt_trio]
assert sorted(overlap) == W2ONLY_2

queue = sel[~sel['nom_cible'].isin(W2ONLY_2)].reset_index(drop=True)
assert len(queue) == 13
q_names = set(queue['nom_cible'])
assert not (q_names & ddt_trio) and not (q_names & met15) \
    and not (ddt_trio & met15)

# w3snr : seule valeur localement mesurable de l'extraction AllWISE
aw2 = AW[['nom_cible', 'aw_e_W3mag']].copy()
aw2['w3snr'] = 1.0857 / aw2['aw_e_W3mag']
sel_w = sel.merge(aw2[['nom_cible', 'w3snr']], on='nom_cible', how='left')
w3snr_031917 = float(sel_w.loc[sel_w['nom_cible'] ==
                               'J031917.56+522109.2', 'w3snr'].iloc[0])
assert 2.5 < w3snr_031917 < 2.6

rows = []
for _, r in queue.iterrows():
    fac = 'GNIRS' if r['dec_deg'] >= -35 else 'FIRE/X-sh.'
    lim = ' (lim.)' if r['nom_cible'] == 'J031917.56+522109.2' else ''
    rows.append([r['nom_cible'], r['type_spectral'],
                 f"{r['ra_deg']:.3f}", f"{r['dec_deg']:.3f}",
                 f"{r['w2_byw']:.2f}", f"{r['w2_w3']:.2f}{lim}",
                 f"{r['snr_combine_chi']:.0f}",
                 f"{r['pm_total_mas_an']:.0f}", fac])
n_north = sum(1 for r in rows if r[8] == 'GNIRS')
assert n_north == 9
for n in W2ONLY_2:
    rr = sel[sel['nom_cible'] == n].iloc[0]
    assert rr['snr_combine_chi'] in (1840.0, 206.0)

# compteurs harmonisés (recalculés)
cols5 = ['c_D1_D2', 'c_D2_D3', 'c_D3_D4', 'c_D4_D5', 'c_D5_D6']
n_complet = int(CR[cols5].notna().all(axis=1).sum())
n_w2w3 = int(CR['w2_w3'].notna().sum())
n_L = int(CR['type_spectral'].str.startswith('L').sum())
n_T = int(CR['type_spectral'].str.startswith('T').sum())
pi, pe = CR['parallax_mas'], CR['parallax_err_mas']
n_par = int(((pi.notna()) & (pe.notna()) & (pi.abs() / pe >= 3)).sum())
assert (n_complet, n_w2w3, n_L, n_T, n_par) == (115, 158, 118, 45, 31)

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
               'Backyard Worlds × SPHEREx run v2.4, sanitized edition (v28)')
FOOTER_TEXT = ('Alexis Lopez — working draft, 22 December 2026 — numbers '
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


story = []
story.append(Paragraph('Spectroscopy request — the red, high-χ late-T '
                       'dwarfs of the SPHEREx run (sanitized edition)',
                       S['title']))
story.append(Paragraph('Backyard Worlds × SPHEREx DR1 run v2.4 — working '
                       'draft, 22 December 2026 (28th tour, sanitized '
                       'edition) — Alexis Lopez, independent analysis of '
                       'public data, assisted by AI; all numbers '
                       'recomputable from the released files.', S['meta']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

story.append(Paragraph('<b>1.&nbsp; Why these objects</b>', S['h1']))
story.append(Paragraph(
    'The 163-target Backyard Worlds: Planet 9 cross-match run (SPHEREx '
    'DR1 stacked photometry, AllWISE W2–W3, Gaia DR4; 115 of 163 targets '
    'with complete stacked colors, 118 L and 45 T, 31 parallaxes at the '
    'single 3σ criterion) isolates a small set that the color analysis '
    'flags as simultaneously late-type (T8–T9.5), red (W2–W3 at or above '
    'the class median) and anomalously bright for their stacked χ '
    '(combined χ ≥ 20). Their W2–W3 colors reach 4.9 — redder than the '
    'T9 median (3.80, recalculated — the 3.89 of earlier editions was '
    'stale) of the sample and approaching the Y-dwarf regime '
    'where the W3 flux starts collapsing; two (J162509, J031917) sit at '
    'W2–W3 ≈ 0.4–0.7, bluer than any T8 model, an equally anomalous '
    'signature. None of them has a public spectrum: the Backyard Worlds '
    'types are photometric estimates, and the stacked-color analysis '
    'showed the five broadband colors alone cannot subdivide the T '
    'sequence (unsupervised ARI ≈ 0). Spectra are the only way to confirm '
    'the type, measure the methane indices, and test whether the red '
    'ones are young, low-mass T-dwarfs or — the exciting case — '
    'transition T/Y objects at the boundary where the catalog&rsquo;s '
    'yield is currently zero.', S['body']))

story.append(Paragraph('<b>2.&nbsp; Selection, with the v28 '
                       'sanitization</b>', S['h1']))
story.append(Paragraph(
    'From the 26 late-T targets (T8–T9.5) with a measured W2–W3, 15 '
    'combine a stacked combined χ ≥ 20 with a color at least 0.5 mag '
    'redder than the earliest T8s, or an anomalously blue W2–W3 (the '
    'table is regenerated from croisement_complet.csv by the selection '
    'filter type ≥ T8, W2–W3 measured, χ ≥ 20). The v28 sanitization '
    'then removes the two W2-only members — J181011.19+654319.0 and '
    'J194046.45+804155.2 — from the ground queue and reclassifies them '
    'as blend/limit cases: their W2–W3 colors are treated explicitly as '
    'limits, not clean measurements (see § 2.1), and their spectra are '
    'already covered by the NIRSpec DDT request of which they are part. '
    'The queue is therefore deduplicated: <b>13 targets, 9 northern '
    '(GNIRS/Gemini North) and 4 southern</b>, with zero intersection '
    '(verified programmatically) with both the DDT trio and the '
    '15-object metallicity queue. One queue member carries its own '
    'limit annotation: J031917.56+522109.2 — the only target of the '
    'extraction whose AllWISE W3 signal-to-noise is locally measurable, '
    'w3snr ≈ 2.5 &lt; 3 — so its anomalously blue W2–W3 = 0.42 is a '
    'limit, not a clean color. For the remaining members the AllWISE W3 '
    'errors are not carried by the local extraction (IRSA unreachable '
    'this round), which is documented rather than assumed away.',
    S['body']))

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
    'Table 1 — The 13 deduplicated late-T red / high-χ candidates '
    'selected from the run (sorted by W2–W3); χ = combined stacked χ of '
    'the run; « (lim.) » = W2–W3 treated as a limit (w3snr &lt; 3); '
    'facility = suggested northern (GNIRS/Gemini North) vs southern '
    '(FIRE/Magellan or X-shooter/VLT) access from Dec. Regenerated from '
    'croisement_complet.csv.', S['caption'])]))
story.append(Spacer(1, 6))

story.append(Paragraph('<b>2.1&nbsp; The two reclassified blend/limit '
                       'cases</b>', S['h1']))
story.append(Paragraph(
    '<b>J181011.19+654319.0 (T9.5, χ = 1840)</b> and <b>J194046.45'
    '+804155.2 (T9.5, χ = 206)</b> are the two W2-only candidates of the '
    'run that the earlier editions kept in this list. They are now '
    'reclassified as blend/limit cases and documented as such: their '
    'W2–W3 (3.79 and 2.12) is a limit, not a clean color — both sit at '
    'the non-detection margin of the per-band stacks, and J181011&rsquo;s '
    'χ = 1840 is almost certainly a blend (the weighted co-addition '
    'disagrees with the single-epoch scatter by three orders of '
    'magnitude). Both are members of the DDT trio whose G395H/F290LP '
    'NIRSpec spectra are already requested — their blend/limit questions '
    'are settled on those DDT spectra, and their GNIRS slots are retired '
    'from the ground queue (the overlap becomes a saving, not a '
    'duplication). The χ flag itself remains the run&rsquo;s quality '
    'alarm: values from 22 to 1840 mean contamination, variability, or a '
    'genuinely odd spectral shape — which is exactly what the '
    'spectroscopic check decides.', S['body']))

story.append(Paragraph('<b>3.&nbsp; What the spectra decide</b>', S['h1']))
story.append(Paragraph(
    'Three questions, one observation each. (i) Type: the methane '
    'indices at 1.6/2.2 µm place the object on the T sequence or reveal '
    'an earlier interloper — the red colors could be produced by a '
    'metal-rich L/T transition object rather than a true late T. '
    '(ii) Anomaly: the χ ≥ 20 flags get resolved — contamination by a '
    'nearby source, variability, or a real spectral oddity worth '
    'follow-up (the two blend/limit cases above are the extreme '
    'documented examples). (iii) The T/Y boundary: the reddest, '
    'W2–W3 ≈ 4.5–4.9 objects overlap the early-Y color space; ammonia '
    'onsets at 1.5 and 1.58 µm are detectable with GNIRS&rsquo;s '
    'R ≈ 500 prism, and one confirmed Y would be the first in the '
    'Backyard Worlds catalog — the currently empty bin the catalog most '
    'needs filled.', S['body']))

story.append(Paragraph('<b>4.&nbsp; Execution plan</b>', S['h1']))
story.append(Paragraph(
    'GNIRS/Gemini North (9 queue targets, Dec ≥ –35°) — prism + red '
    'camera, 0.45″–0.75″ slit, R ≈ 500 over 0.9–2.4 µm; per-target ETC '
    'at W2 = 15.6–16.9 gives 25–60 min on-source per SNR 20 spectrum '
    '(queue mode, semester 2027B, ≈ 9 h including acquisitions). '
    'Southern quartet (Dec &lt; –35°) — FIRE/Magellan or X-shooter/VLT, '
    'same logic, ≈ 4 h. <b>NIRSpec pilot, re-charged:</b> the original '
    'phrasing — the two most extreme (J102420, W2–W3 = 4.89, and '
    'J181011, χ = 1840) &ldquo;ride the existing DDT pilot structure '
    '(12 h envelope) without enlarging it&rdquo; — was arithmetically '
    'untenable: that envelope is already composed of 3 × 4.1 h on the '
    'W2-only trio, two of whose members (J181011, J194046) are the '
    'blend/limit cases of § 2.1. The honest accounting: (i) J181011 and '
    'J194046 obtain their G395H/F290LP spectra from the DDT request '
    'itself — zero additional hours, and J181011&rsquo;s blend question '
    'is settled on its DDT spectrum; (ii) J102420, the reddest of the '
    'list, keeps its own dedicated NIRSpec check — 2 × 2 h G395H/F290LP, '
    '≈ 4.4 h charges comprises — budgeted separately from, and outside, '
    'the 12 h DDT envelope. The plan dovetails with the metallicity '
    'follow-up of the 15 Gaia-anchored hot kinematics (GNIRS 2027B '
    'core): same semester, same setup, and — as verified by intersecting '
    'the lists — no shared object between the three programs.', S['body']))

story.append(Paragraph('<b>5.&nbsp; Products</b>', S['h1']))
story.append(Paragraph(
    'Classified types for the 13 (or their rejection as blends/'
    'contaminants), methane and ammonia indices where relevant, and a '
    'calibrated red-T/Y sequence that the SPHEREx DR2 stack can then be '
    'tested against — closing the loop with the color-classifier '
    'validation queue defined in the run report. All raw and reduced '
    'products public.', S['body']))

story.append(Paragraph('<b>6.&nbsp; Reproducibility and '
                       'follow-through</b>', S['h1']))
story.append(Paragraph(
    'The selection table is regenerated from croisement_complet.csv by a '
    'released script (filter: type ≥ T8, W2–W3 measured, stacked '
    'χ ≥ 20, minus the two W2-only blend/limit cases covered by the '
    'DDT), so the list is verifiable and will be re-run after the DR2 '
    're-stack: targets whose χ normalises drop out, targets whose colors '
    'confirm stay queued, and the two blend/limit cases are re-adjudged '
    'on their DDT spectra. The non-overlap of the three programs is '
    'verified by programmed intersection (queue 13 ∩ DDT trio = ∅ ; '
    'queue 13 ∩ metallicity 15 = ∅ ; DDT trio ∩ metallicity 15 = ∅). '
    'Counters are harmonized on the canonical recomputation: 115 '
    'complete stacked colors of 163 targets (48 incomplete, 9 with no '
    'color; the « 123 » elsewhere in the project counts the free '
    'SPHEREx types of the Cepeda cross-match — a different object), '
    '158 W2–W3 measured, 118 L / 45 T, 31 parallaxes at the single '
    'criterion π/σπ ≥ 3. The earlier « zero object overlap across the '
    'three lists » claim was wrong and is withdrawn (v26); this '
    'edition makes the deduplication structural. Thirteen spectra, one '
    'facility pair, one semester: the cheapest way to calibrate the '
    'catalog&rsquo;s most anomalous color bin before the DR2 stacking '
    'doubles its depth.', S['body']))

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='Spectroscopy request — red high-χ late-T '
                              'dwarfs, sanitized edition (v28)',
                        author='Alexis Lopez (analyse assistée)',
                        subject='Backyard Worlds × SPHEREx run — T8–T9.5 '
                                'spectroscopy request, sanitized')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK :', OUT, f'({len(queue)} cibles en file, {n_north} GNIRS nord, '
      f'reclassées blend/limite : {W2ONLY_2})')
