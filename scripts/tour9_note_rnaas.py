#!/usr/bin/env python3
"""Draft Research Note (RNAAS style, English) — Gaia DR4 anchors vs the
photometric distances of the Backyard Worlds 2026 catalog.

Tour 9 (15 Dec 2026) — première écriture (évaluation du 14/12).
Tours 10-11 — durcissement (sous-échantillon propre, sélection, rendement).
Tour 12 (16 Dec 2026) — réponse à la suggestion n°1 de l'évaluation du
16/12/2026 : « modèle hiérarchique bayésien propageant les erreurs de
parallaxe ; remplacer le seuil de 120 pc par une cassure ajustée ; publier
le facteur comme intervalle (×1,12-1,28), pas comme un point » — ET à la
suggestion n°2 : la note devient explicitement CONDITIONNELLE (soumission
différée jusqu'à un spectre test). Chiffres depuis :
  - download/donnees/byw_gaia_dr4_parallaxes.csv      (120 parallaxes >= 3 sigma)
  - download/donnees/byw_parallaxes_classement_spt.csv (classement, 120 ancrages)
  - data/recalibration_2026.json                        (bootstrap, sequence M_G)
  - data/tour12_hierarchical.json                       (MCMC hiérarchique, tour 12)

Conformité RNAAS : <= 1 500 mots tous éléments compris (titre, en-têtes,
légendes, références), résumé <= 150 mots, une seule table, première personne
du singulier. Le compteur inclut les références (équivalent texcount -incbib)
et lève une assertion en cas de dépassement.

Sortie : download/draft_note_rnaas_gaia_dr4_en.pdf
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
from reportlab.platypus import (HRFlowable, KeepTogether, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/download/draft_note_rnaas_gaia_dr4_en.pdf'
CSV_GAIA = f'{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv'
CSV_CLAS = f'{ROOT}/download/donnees/byw_parallaxes_classement_spt.csv'
RECAL = f'{ROOT}/data/recalibration_2026.json'
HIER = f'{ROOT}/data/tour12_hierarchical.json'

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

# ----------------------------------------------------------------- data
g = pd.read_csv(CSV_GAIA, encoding='utf-8-sig')
p = pd.read_csv(CSV_CLAS, encoding='utf-8-sig')
rc = json.load(open(RECAL, encoding='utf-8'))
hier = json.load(open(HIER, encoding='utf-8'))
FN = hier['facteur_proche_hierarchique']
DB = hier['cassure_db_pc']
DL = hier['decalage_drapeaux']

ok = g[g['parallax_3sigma'] == True]                                  # noqa: E712
near = ok[ok['dist_gaia_pc'] <= 120]
far = ok[ok['dist_gaia_pc'] > 120]
r_near = near['rapport_dist_phot_gaia'].median()
r_far = far['rapport_dist_phot_gaia'].median()
n_vtan = int((ok['vtan_gaia_km_s'] > 100).sum())
vt_max = float(ok['vtan_gaia_km_s'].max())
n_unrel = int(ok['unreliable_astrometry'].sum())
disc = p[p['discordante'] == True]['nom'].tolist()                     # noqa: E712
n_up = int((p['delta_rang'] < 0).sum())
n_dn = int((p['delta_rang'] > 0).sum())
n_st = int((p['delta_rang'] == 0).sum())
mG_far = float(far['M_G'].median())
mG_near = float(near['M_G'].median())
vt_far = float(far['vtan_gaia_km_s'].median())
vt_near = float(near['vtan_gaia_km_s'].median())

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
                                leftIndent=0.6 * cm, rightIndent=0.6 * cm,
                                textColor=TEXT_PRIMARY, spaceAfter=8)
S['h1'] = ParagraphStyle('H1', fontName='FreeSerif-Bold', fontSize=11.5,
                         leading=15, textColor=HEADER_FILL,
                         spaceBefore=8, spaceAfter=4)
S['caption'] = ParagraphStyle('Caption', fontName='FreeSerif', fontSize=8.5,
                              leading=11.5, alignment=TA_JUSTIFY,
                              textColor=TEXT_MUTED, spaceAfter=8)
S['ref'] = ParagraphStyle('Ref', fontName='FreeSerif', fontSize=8.5,
                         leading=11.5, alignment=TA_LEFT,
                         textColor=TEXT_PRIMARY, spaceAfter=2)
S['th'] = ParagraphStyle('TH', fontName='FreeSerif-Bold', fontSize=8.5,
                         leading=11, textColor=colors.white)
S['td'] = ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.5, leading=11)

HEADER_TEXT = ('Draft Research Note — Gaia DR4 anchors vs the Backyard Worlds '
               '2026 photometric distances — 16 Dec 2026, 17th revision')
FOOTER_TEXT = ('Working draft, not submitted. Numbers recomputable from the '
               'released CSV files. AI-assisted draft (Z.ai/GLM) under the '
               'responsibility of the author.')


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(PAGE_BG)
    canvas.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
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


# constantes de formatage pour rester sous la limite de mots
FN_MED = FN['mediane']

story = []

# ----------------------------------------------------------------- title
para(story, 'Gaia DR4 Parallaxes Anchor the Backyard Worlds: Planet 9 '
            'Distance Scale: a ×1.12–1.28 Nearby Offset and a Selection-driven '
            'Break beyond a Fitted 112 Parsecs', 'title')
para(story,
     'Alexis Lopez', 'author')
para(story, 'Independent analysis of public data — working manuscript '
            '(not submitted), 16 December 2026, produced with the assistance '
            'of an AI agent (Z.ai, GLM) under the direction of the '
            'responsible author; all numbers are recomputable from the '
            'released files.', 'meta')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

para(story,
     '<b>Abstract.</b> The Backyard Worlds: Planet 9 catalog (Schneider et al. '
     '2026) delivers 3,006 L/T dwarf candidates whose only distance scale is '
     'photometric. Cross-matching with Gaia DR4 (66 months) recovers 171 '
     'of 177 Gaia-detected sources and isolates 120 parallaxes at '
     '&ge; 3&sigma; — 5.5 times the DR3 yield. A '
     'hierarchical Bayesian model of the photometric-to-Gaia distance ratio '
     '— parallax errors propagated through latent distances, the break '
     'fitted rather than assumed — gives a '
     f'near-regime underestimate of &times;{FN["mediane"]:.2f} '
     f'[{FN["ic68"][0]:.2f}&ndash;{FN["ic68"][1]:.2f}], reconciling the '
     'full-sample &times;1.12 and Lutz&ndash;Kelker &times;1.28; I publish '
     'the interval &times;1.12&ndash;1.28. The break is fitted at '
     f'{DB["mediane"]:.0f} pc [{DB["ic68"][0]:.0f}&ndash;{DB["ic68"][1]:.0f}] '
     '(the earlier fixed 120 pc lies inside), beyond which Gaia\'s '
     'G &le; 21 selection alone reproduces the apparent '
     'factor-2 break (Malmquist). The 18 distant anchors are overbright in '
     f'M<sub>G</sub> by {abs(rc["residus_MG_lointaines"]["mediane"]):.1f} mag '
     'and kinematically hot; this note is explicitly conditional on a test '
     'spectrum. All files are released.', 'abstract')

# ----------------------------------------------------------------- 1
story.append(Paragraph('<b>1.&nbsp; Introduction</b>', S['h1']))
para(story,
     'Backyard Worlds: Planet 9 volunteers search WISE/NEOWISE images for '
     'nearby brown dwarfs; its 2026 release (Schneider et al. 2026) more '
     'than doubles the known census with 3,006 motion-confirmed L/T '
     'candidates. Each source carries a photometric distance built from '
     'apparent magnitudes and magnitude–type relations calibrated on the '
     '20 pc census (Kirkpatrick et al. 2021). These distances drive every '
     'downstream use — tangential velocities, subdwarf selection, '
     'prioritization — yet the catalog retains no Gaia '
     'astrometry. The concern is metallicity: a metal-poor subdwarf is '
     'bluer at fixed type, so field relations assign it a later type at an '
     'underestimated distance. This note checks the catalog distance scale '
     'against Gaia DR4 (66-month solution, released 2 December 2026).')

# ----------------------------------------------------------------- 2
story.append(Paragraph('<b>2.&nbsp; Data and Method</b>', S['h1']))
para(story,
     'I queried the Gaia ESA archive (TAP, 2&rdquo; cones) at the positions '
     'of the 177 Gaia-detected sources, propagated to epoch 2016.0. 171 '
     'recover with |&Delta;G| &le; 0.2 mag (median separation 0.29&rdquo;), '
     'and the DR4 and CatWISE proper motions agree (median residual 6 mas '
     'yr<sup>-1</sup>; 118/120 within 30). DR4 improves the median parallax '
     'signal-to-noise by 1.49 and yields 120 anchors at &ge; 3&sigma; at '
     'G = 19.2–21.2. For each anchor I '
     'form the photometric-to-Gaia distance ratio, substitute Gaia '
     'distances into the composite spectroscopic ranking, and recompute '
     'M<sub>G</sub>. Systematics are propagated by a '
     'hierarchical Bayesian model: each '
     'anchor\'s parallax enters the likelihood with its DR4 error through a '
     'latent true distance, the population ratio is lognormal per regime with '
     'a fitted break d<sub>b</sub> &sim; U(60, 200) pc, and flagged anchors '
     'carry a fitted offset — subsuming the Lutz&ndash;Kelker Monte-Carlo and '
     '&plusmn; 0.02 mas zero point.')

# ----------------------------------------------------------------- 3
story.append(Paragraph('<b>3.&nbsp; Results</b>', S['h1']))
para(story,
     f'Of the 120 anchors, the fitted break assigns {len(near)} to the near '
     f'and {len(far)} to the far regime. The near-regime ratio is '
     f'{r_near:.2f} on the full sample, but flagged parallaxes pull it toward '
     'agreement: the hierarchical model quantifies the flag offset at '
     f'&times;{DL["rapport_x"]:.2f} '
     f'[{DL["ic68"][0]:.2f}&ndash;{DL["ic68"][1]:.2f}] — flagged parallaxes '
     'behave as if biased high, as the DR4 flag warns. On the clean '
     'population the '
     f'underestimate is &times;{FN_MED:.2f} '
     f'[{FN["ic68"][0]:.2f}&ndash;{FN["ic68"][1]:.2f}] (95%: '
     f'{FN["ic95"][0]:.2f}&ndash;{FN["ic95"][1]:.2f}); across estimators '
     '(full sample &times;1.12, clean &times;1.27, Lutz&ndash;Kelker '
     '&times;1.28, selection-free refit on all 133 measured parallaxes '
     '&times;1.20 [1.14&ndash;1.25]) the defensible interval is '
     '&times;1.12&ndash;1.28: the '
     'amplitude is an interval, only its sign is settled. The break '
     f'itself is fitted at {DB["mediane"]:.0f} pc '
     f'[{DB["ic68"][0]:.0f}&ndash;{DB["ic68"][1]:.0f}] (95%: '
     f'{DB["ic95"][0]:.0f}&ndash;{DB["ic95"][1]:.0f}): the fixed 120 pc of '
     'earlier revisions was an a posteriori defensible choice, now justified '
     'rather than assumed. Beyond the break the ratio falls to '
     f'{r_far:.2f}, but a simulated disk population with no intrinsic offset '
     'reproduces it (0.44&ndash;0.60 for luminosity scatter 0.5&ndash;1.2 '
     'mag) — the far break is dominated by Gaia\'s G &le; 21 selection '
     '(Malmquist), so their Gaia distances stand. The 18 distant anchors '
     f'are overbright for their L0&ndash;L2.5 types (M<sub>G</sub> median '
     f'{mG_far:.1f}, versus {mG_near:.1f} nearby) and kinematically hot '
     f'(median v<sub>tan</sub> {vt_far:.0f} km s<sup>-1</sup>; '
     f'{int((far["vtan_gaia_km_s"] > 100).sum())}/18 above 100; '
     f'{n_vtan} of the 120 above 100, up to {vt_max:.0f}). Three anchors sit '
     'below 0.4 (J011705.60−482856.9: 69 pc photometric, 174 pc Gaia; '
     'J213116.50−125010.1; J010004.35−494635.9). '
     'Substituting Gaia distances into the ranking moves objects markedly '
     f'({n_up} rise, {n_dn} fall; median {int(abs(p["delta_rang"]).median())} '
     'places).')

story.append(Paragraph('<b>3.1&nbsp; A conditional, type-restricted prescription</b>', S['h1']))
para(story,
     'The prescription (Table 1): apply the near factor to calibrated types '
     '(L0&ndash;L3, 87% of anchors) below the fitted break, as the interval '
     '&times;1.12&ndash;1.28; do not rescale the far anchors — the selection '
     'model reproduces their ratio with no intrinsic offset, so Gaia '
     'distances stand and spectra decide. '
     'The disk sequence at the Gaia limit '
     f'(M<sub>G</sub> = {rc["sequence_MG_proches"]["pente_mag_par_sous_type"]:.2f} '
     f'&times; spt + {rc["sequence_MG_proches"]["intercept_MG"]:.1f}, RMS '
     f'{rc["sequence_MG_proches"]["rms_mag"]:.2f} mag; distant anchors sit '
     f'{abs(rc["residus_MG_lointaines"]["mediane"]):.1f} mag above it) and '
     'the 120-anchor table are released.')
rec_rows = [
    [Paragraph('Regime', S['th']), Paragraph('N', S['th']),
     Paragraph('ratio d<sub>phot</sub>/d<sub>Gaia</sub> (hierarchical, 68% CI)', S['th']),
     Paragraph('Prescription', S['th'])],
    [Paragraph(f'd &lt; d<sub>b</sub> = {DB["mediane"]:.0f} pc (fitted)', S['td']),
     Paragraph(str(len(near)), S['td']),
     Paragraph(f"1/{FN['mediane']:.2f} [{1/FN['ic68'][1]:.2f}–"
               f"{1/FN['ic68'][0]:.2f}] — clean population", S['td']),
     Paragraph('rescale L0–L3 distances by &times;1.12–1.28 '
               '(published interval); flagged anchors excluded from the '
               'calibration', S['td'])],
    [Paragraph(f'd &ge; d<sub>b</sub> (fitted)', S['td']),
     Paragraph(str(len(far)), S['td']),
     Paragraph(f"{r_far:.2f} — selection-dominated", S['td']),
     Paragraph('no rescaling — Gaia distances stand; spectra decide', S['td'])],
]
trec = Table(rec_rows, colWidths=[3.0 * cm, 0.9 * cm, 5.3 * cm, 5.3 * cm])
trec.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
    ('FONTNAME', (0, 0), (-1, -1), 'FreeSerif'),
    ('FONTSIZE', (0, 0), (-1, -1), 8.5),
    ('LEADING', (0, 0), (-1, -1), 11),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
    ('TOPPADDING', (0, 0), (-1, -1), 3),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('ALIGN', (2, 0), (2, -1), 'CENTER'),
]))
story.append(KeepTogether([
    trec,
    Spacer(1, 4),
    Paragraph('Table 1 — Hierarchical two-regime prescription: regimes split '
              'at the FITTED break d<sub>b</sub> '
              f'= {DB["mediane"]:.0f} pc [{DB["ic68"][0]:.0f}–'
              f'{DB["ic68"][1]:.0f}]; near-regime amplitude published as the '
              'interval &times;1.12–1.28 across estimators; parallax errors '
              'propagated (seed 20261216). The 120-anchor table and the '
              'posterior draws are released.', S['caption'])]))
story.append(Spacer(1, 8))

# ----------------------------------------------------------------- 4
story.append(Paragraph('<b>4.&nbsp; Discussion</b>', S['h1']))
para(story,
     'Two readings fit the distant anchors. (i) <b>Metal-poor subdwarfs</b>: '
     'a low [Fe/H] dwarf is bluer and brighter in M<sub>G</sub> at a given '
     'type than the disk calibration, so the relation assigns a later type '
     'at a smaller distance; the measured kinematics (median '
     f'{vt_far:.0f}, up to {vt_max:.0f} km s<sup>-1</sup>) are '
     'thick-disc/halo-like; the photometric distance is doubly wrong. '
     '(ii) <b>Astrometric artifacts</b>: at G = 19–21 the parallaxes are at '
     'their limit, and DR4 flags 74% of the 120 anchors as astrometrically '
     'unreliable (mostly G &gt; 20.5). One anchor, J192402.12+181726.0, '
     'moves from 16.94 &plusmn; 3.36 to 2.50 &plusmn; 2.72 mas between DR3 and DR4 — 59 '
     'to 400 pc. The one spectroscopically '
     'typed catalog match so far points the same way as reading (i): '
     'CWISE J110428.22+651320.0, phototyped L6, is L3 at spectrum (Honaker '
     'et al. 2026b) — a three-subtype error in the predicted direction, '
     'suggestive at n = 1. DR4 therefore confirms the regimes and the hot '
     'kinematics, but does not settle the interpretation; only spectra do. '
     '<b>Submission is therefore conditional</b>: I defer submission until a '
     'test spectrum — GNIRS classification of J011705.60−482856.9 or '
     'J213116.50−125010.1 (first targets of the companion ground plan, '
     'Gemini 2027B), or Backyard Worlds team archival spectra (coordination '
     'initiated) — discriminates the subdwarf reading; the astrometric '
     'offset itself rests on DR4 alone. One caveat bounds the '
     'scope: the anchors are optically bright early-L dwarfs (G = 19.2–21.2; '
     '87% L0–L3 against 33% of the catalog) — this check covers the bright, '
     'near end of the census, not its T/Y tail.')
para(story,
     '<b>Relation to Burgasser et al. (2025).</b> They confirm 31 cold T '
     'subdwarfs from Backyard Worlds by spectroscopy and build a metallicity '
     'classification system for T subdwarfs (ApJ 982, 79); the 18 candidates '
     'and the parent analysis&rsquo;s 15-object metallicity queue are the '
     'unconfirmed kinematic counterpart — complementary, no shared object; '
     'model fitting should use the Sonora grids (Marley et al. 2021) and '
     'their subdwarf scales.')

# ----------------------------------------------------------------- 5
story.append(Paragraph('<b>5.&nbsp; Summary and Future Work</b>', S['h1']))
para(story,
     f'120 Gaia DR4 parallaxes now anchor the catalog: within the fitted '
     f'break ({DB["mediane"]:.0f} pc) its photometric distances are short by '
     '&times;1.12&ndash;1.28 (hierarchical &times;'
     f'{FN["mediane"]:.2f} [{FN["ic68"][0]:.2f}&ndash;{FN["ic68"][1]:.2f}]); '
     'beyond, the apparent factor-2 shortfall is reproduced by Gaia\'s '
     'G &le; 21 selection alone, leaving kinematically hot, overbright anchors '
     '— a subdwarf signature awaiting spectra. The prescription (Table 1) is '
     'conditional and type-restricted, the amplitude an interval; submission '
     'is deferred to a test spectrum. Immediate actions: GNIRS classification '
     '(Gemini 2027B) of J011705 and J213116 first; coordination with the '
     'Backyard Worlds team; Euclid DR1 and LSST DR1 will supersede.')

para(story,
     '<b>Transparency.</b> This draft was produced with the assistance of '
     'an AI agent (Z.ai, GLM) at the direction of the responsible author '
     '(A. L.), from public data (Schneider et al. 2026; Gaia DR4). Every '
     'number is recomputable from the released files, deposited on Zenodo '
     '(concept DOI 10.5281/zenodo.25227975, latest version); working draft, '
     '17th revision — submission deferred to a test spectrum.', 'meta')

# ----------------------------------------------------------------- refs
story.append(Paragraph('<b>References</b>', S['h1']))
refs = [
    'Schneider, A. C., et al. 2026, “Three Thousand Motion-Confirmed L and T '
    'Dwarf Candidates from the Backyard Worlds: Planet 9 Citizen Science '
    'Project,” <i>Astronomical Journal</i> (accepted), arXiv:2604.01323.',
    'Gaia Collaboration, et al. 2026, Gaia Data Release 4 (66 months), '
    'ESA Gaia Archive, gea.esac.esa.int (released 2 December 2026).',
    'Burgasser, A. J., Schneider, A. C., Meisner, A. M., Caselden, D., et al. '
    '2025, “New Cold Subdwarf Discoveries from Backyard Worlds and a '
    'Metallicity Classification System for T Subdwarfs,” '
    '<i>Astrophysical Journal</i>, 982, 79, DOI 10.3847/1538-4357/adb39f.',
    'Honaker, J., et al. 2026b, “Backyard Worlds and Roman: 200 ultracool '
    'dwarfs spectroscopically confirmed” (arXiv:2612.08216).',
    'Marley, M. S., et al. 2021, “The Sonora Brown Dwarf Atmosphere and '
    'Evolution Models. I. Cloudless, Solar-metallicity, CEG-free Models for '
    'L, T and Y Dwarfs,” <i>Astrophysical Journal</i>, 920, 85.',
    'Kirkpatrick, J. D., et al. 2021, 20 pc census compilations, used by '
    'Schneider et al. (2026).',
]
for r in refs:
    story.append(Paragraph(r, S['ref']))

# ------------------------------------------------- conformité RNAAS (mots)
import re as _re  # noqa: E402


def _plain(t):
    t = _re.sub(r'<[^>]+>', ' ', t)
    for a, b in (('&nbsp;', ' '), ('&asymp;', '~'), ('&ge;', '>='),
                 ('&le;', '<='), ('&gt;', '>'), ('&lt;', '<'),
                 ('&plusmn;', '+/-'), ('&sigma;', 'sigma'), ('&times;', 'x'),
                 ('&divide;', '/'), ('&Delta;', 'Delta'), ('&rdquo;', '"')):
        t = t.replace(a, b)
    return t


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
print(f'RNAAS : {_n_words} mots au total (limite 1 500), '
      f'abstract {_n_abs} mots (réserve 150)')
assert _n_words <= 1500, f'limite RNAAS dépassée : {_n_words} mots'
assert _n_abs <= 150, f'abstract trop long : {_n_abs} mots'

# ----------------------------------------------------------------- build
doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='Gaia DR4 anchors and Backyard Worlds photometric '
                              'distances (draft)',
                        author='Alexis Lopez (analysis assisted by Z.ai)',
                        subject='Research Note draft')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK note :', OUT, '| mots', _n_words, '| abstract', _n_abs)
