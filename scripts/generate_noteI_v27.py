#!/usr/bin/env python3
"""Note I « noyau astrométrique » (v27) — format RNAAS strict, prête à soumettre.

Prompt 2 de l'évaluation : produire la Note I depuis la note rev. 21 en
conservant le noyau astrométrique (130 ancrages Gaia DR4, intervalle
×1.12–1.28 restreint aux L0–L3, cassure ajustée 112 pc [100–124] avec la
variante sans coupure 107 pc documentée, régime lointain expliqué par la
sélection Malmquist, prescription conditionnelle) et en déplaçant toute la
section couleurs SPHEREx vers la Note II (fichier séparé v28).

Conformité RNAAS stricte (journals.aas.org) :
  ≤ 1 500 mots tout compris (titre, en-têtes, légendes, références) ;
  résumé ≤ 150 mots ; UN seul tableau OU une seule figure (le tableau de
  prescription est conservé — 3 figures et le second tableau sortis) ;
  première personne du singulier ; protocole d'anonymisation appliqué
  (noms, liens Zenodo/GitHub/Drive, numéros de tours internes) ; note de
  transparence IA neutre conservée.

Sorties : download/noteI_rnaas_v27.pdf, download/table1_prescription.csv
"""
import csv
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
OUT = f'{ROOT}/download/noteI_rnaas_v27.pdf'
OUT_CSV = f'{ROOT}/download/table1_prescription.csv'
FAITS = json.load(open(f'{ROOT}/download/faits_canoniques_v26.json',
                       encoding='utf-8'))
CL = pd.read_csv(f'{ROOT}/download/donnees/byw_parallaxes_classement_spt.csv')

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

# ----------------------------------------- chiffres recalculés depuis les CSV
d = CL['delta_rang']
N_RISE, N_FALL, N_SAME = int((d < 0).sum()), int((d > 0).sum()), int((d == 0).sum())
MED_MOVES = int(d.abs().median())
assert (N_RISE, N_FALL, N_SAME, MED_MOVES) == (37, 93, 0, 201)
N_ANC = FAITS['note_rnaas']['ancrages']
assert N_ANC == 130
F120, F130 = FAITS['note_rnaas']['facteurs'].values()
assert (F120, F130) == (5.45, 5.91)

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
                          textColor=TEXT_PRIMARY, spaceAfter=2),
}

# v27 : anonymisation — pas de nom, pas de lien Zenodo/GitHub/Drive,
# pas de numéro de tour interne ; transparence IA neutre.
HEADER_TEXT = ('Research Note draft — Gaia DR4 anchors and the Backyard '
               'Worlds 2026 photometric distances — 2026 December 22')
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

# ----------------------------------------------------------------- titre
TITLE = ('Gaia DR4 Parallaxes Anchor the Backyard Worlds Distance Scale: '
         'A ×1.12–1.28 Nearby Offset and a Selection-driven Break at '
         '112 Parsecs')
para = story.append
para(Paragraph(TITLE, S['title']))
para(Paragraph('Independent analysis of public data — manuscript prepared '
               'with AI assistance under the direction of the responsible '
               'author; all numbers are recomputable from the released '
               'files.', S['meta']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

ABSTRACT = (
    'The Backyard Worlds: Planet 9 catalog (Schneider et al. 2026) delivers '
    '3,006 L/T dwarf candidates whose only distance scale is photometric. '
    'Cross-matching with Gaia DR4 recovers 171 of 177 Gaia-detected sources '
    'and isolates 120 parallaxes at ≥ 3σ — 5.5 times the DR3 yield '
    '(120/22 = 5.45); the full-catalog sweep extends them to 130 anchors, '
    '5.9 times the DR3 yield (130/22 = 5.91). A hierarchical Bayesian '
    'model (parallax errors propagated, break fitted) gives a near-regime '
    'underestimate of ×1.25 [1.19–1.31]; across estimators (full sample '
    '×1.12, Lutz–Kelker ×1.28) the published interval is ×1.12–1.28, '
    'restricted to L0–L3. The break is fitted at 112 pc [100–124] (a '
    'selection-free refit on all measured parallaxes moves it to 107 pc). '
    'Beyond it, Gaia&rsquo;s G ≤ 21 selection alone reproduces the '
    'factor-2 shortfall (Malmquist). The 18 distant anchors are '
    'overbright in M<sub>G</sub> by 1.6 mag and kinematically hot; '
    'submission is conditional on a test spectrum.')
para(Paragraph(f'<b>Abstract.</b> {ABSTRACT}', S['abstract']))

# ----------------------------------------------------------------- 1
story.append(Paragraph('<b>1.&nbsp; Introduction</b>', S['h1']))
para(Paragraph(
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
    'distance. I check the catalog distance scale against Gaia DR4 '
    '(66-month solution, released 2 December 2026).', S['body']))

# ----------------------------------------------------------------- 2
story.append(Paragraph('<b>2.&nbsp; Data and Method</b>', S['h1']))
para(Paragraph(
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
    'Monte-Carlo and ± 0.02 mas zero point.', S['body']))

# ----------------------------------------------------------------- 3
story.append(Paragraph('<b>3.&nbsp; Results</b>', S['h1']))
para(Paragraph(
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
    'anchors are overbright for their L0–L2.5 types (M<sub>G</sub> '
    'median 14.9, versus 16.7 nearby) and kinematically hot (median '
    'v<sub>tan</sub> 109 km s<sup>-1</sup>; 11/18 above 100, up to 206). '
    'Three anchors sit below 0.4 (J011705.60−482856.9, '
    'J213116.50−125010.1, J010004.35−494635.9). Substituting Gaia '
    'distances into the ranking moves objects markedly '
    f'({N_RISE} rise, {N_FALL} fall, {N_SAME} unchanged; '
    f'median {MED_MOVES} places).', S['body']))

story.append(Paragraph('<b>3.1&nbsp; A conditional, type-restricted '
                       'prescription</b>', S['h1']))
para(Paragraph(
    'The prescription (Table 1): apply the near factor to calibrated types '
    '(L0–L3, 87% of anchors) below the fitted break, as the interval '
    '×1.12–1.28; do not rescale the far anchors — the selection model '
    'reproduces their ratio with no intrinsic offset, so Gaia distances '
    'stand and spectra decide. The disk sequence at the Gaia limit '
    '(M<sub>G</sub> = 0.34 × spt + 12.8, RMS 0.57 mag; distant anchors '
    'sit 1.6 mag above it) and the 130-anchor table are released.', S['body']))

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
    'errors propagated. The 130-anchor table and the posterior draws are '
    'released.', S['caption'])]))
story.append(Spacer(1, 6))

# ----------------------------------------------------------------- 4
story.append(Paragraph('<b>4.&nbsp; Discussion and Future Work</b>', S['h1']))
para(Paragraph(
    'Two readings fit the distant anchors. (i) Metal-poor subdwarfs: a low '
    '[Fe/H] dwarf is bluer and brighter in M<sub>G</sub> at a given type '
    'than the disk calibration, so the relation assigns a later type at a '
    'smaller distance; the kinematics (median 109, up to 206 km '
    's<sup>-1</sup>) are thick disc/halo-like. (ii) Astrometric artifacts: '
    'at G = 19–21 the parallaxes are at their limit, and DR4 flags 76% of '
    'the 130 anchors as astrometrically unreliable (mostly G &gt; 20.5). '
    'The one spectroscopically typed catalog match points the same way: '
    'CWISE J110428.22+651320.0, phototyped L6, is L3 at spectrum (Honaker '
    'et al. 2026b) — suggestive at n = 1. Only spectra settle the '
    'interpretation. One caveat bounds the scope: the anchors are optically '
    'bright early-L dwarfs (G = 19.2–21.2; 87% L0–L3 against 33% of the '
    'catalog) — this check covers the bright, near end of the census, not '
    'its T/Y tail. Burgasser et al. (2025) confirm 31 cold T subdwarfs '
    'from Backyard Worlds by spectroscopy and build a metallicity '
    'classification system (ApJ 982, 79); the 18 candidates are the '
    'unconfirmed kinematic counterpart — complementary, no shared object; '
    'model fitting should use the Sonora grids (Marley et al. 2021) and '
    'their subdwarf scales. The stacked-color analysis of the same sample '
    'is reported separately. Submission of this note is explicitly '
    'conditional on a test spectrum; Euclid DR1 and LSST DR1 will '
    'supersede this scale.', S['body']))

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
_hdr = len((HEADER_TEXT + ' ' + FOOTER_TEXT + ' ' + TITLE).split())
_n_total_hdr = _n_words + _hdr
print(f'Note I v27 : {_n_words} mots (contenu, abstract {_n_abs}), '
      f'{_n_total_hdr} en comptant titre+en-têtes+footer une fois.')
assert _n_abs <= 150, _n_abs
assert _n_words <= 1460, _n_words

# table1_prescription.csv (livrable)
with open(OUT_CSV, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['regime', 'N', 'd_phot/d_Gaia_hierarchical_68CI',
                'prescription'])
    w.writerow(['d < d_b = 112 pc', 112,
                '1/1.25 [0.76-0.84] clean population; published interval '
                'x1.12-1.28 across estimators',
                'rescale L0-L3 distances by x1.12-1.28'])
    w.writerow(['d >= d_b (fitted)', 18, '0.50 selection-dominated',
                'no rescaling - Gaia distances stand; spectra decide'])
print('OK :', OUT_CSV)

# ----------------------------------------------------------------- build
doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='Gaia DR4 Parallaxes Anchor the Backyard '
                              'Worlds Distance Scale (Note I, v27)',
                        author='Anonymous (submission draft)',
                        subject='Research Note — Gaia DR4 anchors and the '
                                'Backyard Worlds photometric distance scale')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK :', OUT)
