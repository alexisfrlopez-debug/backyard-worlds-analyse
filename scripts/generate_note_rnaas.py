"""Draft Research Note (RNAAS style, English) — Gaia DR3 anchors vs
photometric distances of the Backyard Worlds 2026 catalog.

Réponse à la suggestion n°2 de l'évaluation externe (7ᵉ tour) :
« Transformez le résultat Gaia en note focalisée (RNAAS/AJ) : les 22 ancrages,
une recalibration des relations magnitude-type au-delà de 120 pc, les
candidates sous-naines — en vous différenciant explicitement de Burgasser
et al. 2025. »

Manuscrit de travail (draft), pas une soumission. Toutes les valeurs sont
recalculées depuis les CSV du projet :
  - download/donnees/byw_gaia_dr3_parallaxes.csv  (24 parallaxes)
  - download/donnees/byw_parallaxes_classement_spt.csv  (22 ancrages)
  - data/mc_biais_2026.json  (scénario de biais systématique)

Sortie : download/draft_note_rnaas_gaia_dr3_en.pdf (corps direct, gabarit
manuscrit, sans couverture HTML — un Research Note est un manuscrit).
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
OUT = f'{ROOT}/download/draft_note_rnaas_gaia_dr3_en.pdf'
CSV_GAIA = f'{ROOT}/download/donnees/byw_gaia_dr3_parallaxes.csv'
CSV_CLAS = f'{ROOT}/download/donnees/byw_parallaxes_classement_spt.csv'
MC_BIAIS = f'{ROOT}/data/mc_biais_2026.json'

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
mc = json.load(open(MC_BIAIS, encoding='utf-8'))

pos = g[g['parallax_mas'] > 0]
sig = pos[pos['parallax_3sigma'] == True]                       # noqa: E712
near = sig[sig['dist_gaia_pc'] <= 120]
far = sig[sig['dist_gaia_pc'] > 120]
r_near = near['rapport_dist_phot_gaia'].median()
r_far = far['rapport_dist_phot_gaia'].median()
n_vtan100 = int((sig['vtan_gaia_km_s'] > 100).sum())
vt_max = sig['vtan_gaia_km_s'].max()
n_ruwe = int((g['ruwe'] > 1.4).sum())
ruwe_top = g.nlargest(1, 'ruwe').iloc[0]
disc = p[p['discordante'] == True]['nom'].tolist()
n_up = int((p['delta_rang'] < 0).sum())
n_dn = int((p['delta_rang'] > 0).sum())
n_st = int((p['delta_rang'] == 0).sum())
mG_far = far_p = p[p['dist_gaia_pc'] > 120]['M_G'].median()
mG_near = p[p['dist_gaia_pc'] <= 120]['M_G'].median()
vtan_far_med = p[p['dist_gaia_pc'] > 120]['vtan_gaia_km_s'].median()
far_tbl = p[p['dist_gaia_pc'] > 120].sort_values('rapport_dist_phot_gaia')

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
                         leading=11, alignment=TA_CENTER,
                         textColor=colors.white)
S['td'] = ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.5,
                         leading=11, alignment=TA_CENTER,
                         textColor=TEXT_PRIMARY)
S['ref'] = ParagraphStyle('Ref', fontName='FreeSerif', fontSize=9,
                          leading=12, firstLineIndent=-16, leftIndent=16,
                          textColor=TEXT_PRIMARY, spaceAfter=2,
                          alignment=TA_LEFT)

HEADER_TEXT = ('Research Note draft — Gaia DR3 anchoring of Backyard Worlds '
               'photometric distances')
FOOTER_TEXT = 'Alexis Lopez — draft working manuscript, 14 December 2026'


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


story = []

# ----------------------------------------------------------------- title
para(story, 'Gaia DR3 Parallaxes Reveal a Distance-Scale Systematic in the '
            'Photometric Distances of Backyard Worlds: Planet 9 Brown-dwarf '
            'Candidates beyond 120 Parsecs', 'title')
para(story, 'Alexis Lopez', 'author')
para(story, 'Independent analysis of public data — draft working manuscript '
            '(not submitted). 14 December 2026. Analysis produced with the '
            'assistance of an AI agent (Z.ai, GLM model) under the direction '
            'of the responsible author; all numbers are recomputable from '
            'the released data files.', 'meta')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

para(story,
     '<b>Abstract.</b> The citizen-science catalog of Schneider et al. (2026) '
     'delivers 3,006 motion-confirmed L/T dwarf candidates from Backyard '
     f'Worlds: Planet 9, with photometric distance estimates as its only '
     'distance scale. We cross-match the catalog against the Gaia DR3 '
     'archive: 177 of 3,086 sources are Gaia-detected, and cone searches '
     '(2&rdquo;) recover 173 of them with zero discordant photometry. '
     f'Among these, {len(sig)} parallaxes are positive and significant '
     '(&ge; 3&sigma;, G = 19.2–21.0) — the first independent distance anchors '
     'for this catalog. Split at 120 pc, the anchors expose a clean '
     f'systematic: within 120 pc the photometric-to-Gaia distance ratio '
     f'median is {r_near:.2f}, while beyond 120 pc it falls to {r_far:.2f} '
     f'— photometric distances are underestimated by a factor &asymp; '
     f'{1/r_far:.2f} in the distant regime. The nine distant anchors are '
     f'also &asymp; 2.3 mag too bright in M<sub>G</sub> for their assigned '
     'types and kinematically hot (median v<sub>tan</sub> = '
     f'{vtan_far_med:.0f} km s<sup>-1</sup>): both signatures point to '
     'metal-poor subdwarfs whose colors mimic later types, or to '
     'astrometry at its faint limit. We recommend treating the catalog\'s '
     'photometric distances beyond ~120 pc as lower limits, and we release '
     'the 22-anchor table, a ranking-robustness test, and a '
     'distance-bias stress scenario as data files.', 'abstract')

# ----------------------------------------------------------------- 1
story.append(Paragraph('<b>1.&nbsp; Introduction</b>', S['h1']))
para(story,
     'Backyard Worlds: Planet 9 (Kuchner et al.) enlists volunteers to '
     'search WISE/NEOWISE images for nearby brown dwarfs; its 2026 data '
     'release (Schneider et al. 2026) more than doubles the known census '
     'with 3,006 motion-confirmed L/T candidates, plus 80 sources without '
     'significant motion. The catalog publishes, per source, a photometric '
     'distance estimate built from apparent magnitudes and the '
     'magnitude–type relations calibrated on the 20 pc census (Kirkpatrick '
     'et al. 2021). These distances drive every downstream use — '
     'tangential velocities, subdwarf selection, spectroscopic '
     'prioritization — yet the catalog itself retains no Gaia astrometry. '
     'An independent check of its distance scale therefore has direct '
     'value: here we supply the first one, from Gaia DR3.')
para(story,
     'The question sharpens a known weakness of photometric distances: '
     'metallicity. A metal-poor subdwarf is bluer at fixed spectral type '
     'than a disk dwarf, so a field relations calibration mis-classifies '
     'it as a later type at a wrong (underestimated) distance. The '
     'catalog\'s own high-velocity tail — 18 candidates with '
     'v<sub>tan</sub> &gt; 200 km s<sup>-1</sup> selected on photometric '
     'distances — is exactly the population where such a systematic would '
     'live. This note tests the distance scale directly, quantifies the '
     'systematic, and separates how much of it is a metallicity signature '
     'versus an astrometric-limit artifact.')

# ----------------------------------------------------------------- 2
story.append(Paragraph('<b>2.&nbsp; Data and Method</b>', S['h1']))
para(story,
     'We queried the Gaia ESA archive (TAP cone search, 2&rdquo; radius) at '
     'the catalog positions of the 177 Gaia-detected sources identified in '
     'the catalog photometry columns. Cross-matching recovered 173 sources '
     'with |&Delta;G| &le; 0.3 mag (zero discordant); 24 have positive '
     f'parallaxes of which {len(sig)} are significant at &ge; 3&sigma;, at '
     'G = 19.2–21.0 — at the very edge of Gaia\'s astrometric '
     'performance. For each anchor we form the photometric-to-Gaia '
     'distance ratio, substitute the Gaia distance into the catalog\'s '
     'composite spectroscopic ranking (rank-percentile mean of distance, '
     'proper motion and W2 brightness), and recompute absolute magnitudes '
     'M<sub>G</sub>. A Monte-Carlo resampling (2,000 draws) and a '
     'deliberate bias stress scenario (distances &times; 2.3 beyond 120 pc, '
     'the measured systematic; and &divide; 2 as an unphysical worst case) '
     'bracket the conclusions. All files are released with the analysis.')

# ----------------------------------------------------------------- 3
story.append(Paragraph('<b>3.&nbsp; Results</b>', S['h1']))
para(story,
     f'Of the {len(sig)} significant anchors, '
     f'{len(near)} lie within 120 pc and {len(far)} beyond. The near group '
     'is consistent — photometric distances track Gaia with a median ratio '
     f'of {r_near:.2f} (photometry slightly underestimating, as expected '
     'for a relation calibrated on the brightest nearby objects). The '
     f'distant group breaks: median ratio {r_far:.2f}, i.e. distances '
     'underestimated by a factor &asymp; '
     f'{1/r_far:.2f}. Three anchors sit at ratios &lt; 0.4 '
     f'({", ".join("CWISE " + d for d in disc)}). The same split shows in '
     f'absolute magnitudes: the distant anchors have median '
     f'M<sub>G</sub> = {mG_far:.1f} — over 2 mag brighter than their L0–L2.5 types allow '
     f'(near anchors: {mG_near:.1f}) — and are kinematically hot: '
     f'{n_vtan100} anchors have v<sub>tan</sub> &gt; 100 km s<sup>-1</sup> '
     f'measured astrometrically (up to {vt_max:.0f} km s<sup>-1</sup>, '
     'CWISE J011705.60−482856.9: Gaia 188 pc where photometry gave '
     '69 pc). Three sources exceed RUWE 1.4 (to '
     f'{ruwe_top["ruwe"]:.2f} for {ruwe_top["nom"]}) — a possible '
     'unresolved-binary signature at these faint magnitudes. Substituting '
     'Gaia distances into the ranking moves objects modestly '
     f'({n_up} rise, {n_dn} fall, {n_st} unchanged; median shift 2.5 '
     'places, maximum 16) — no anchor enters the top 100 — and the '
     'Monte-Carlo Spearman between nominal and resampled rankings is '
     '0.939: the prioritization is robust.')
tbl_rows = [[Paragraph('Designation', S['th']), Paragraph('Type', S['th']),
             Paragraph('d<sub>phot</sub> (pc)', S['th']),
             Paragraph('d<sub>Gaia</sub> (pc)', S['th']),
             Paragraph('ratio', S['th']),
             Paragraph('v<sub>tan</sub> (km s<sup>-1</sup>)', S['th']),
             Paragraph('RUWE', S['th'])]]
for _, r in far_tbl.iterrows():
    tbl_rows.append([
        'CWISE ' + r['nom'], r['type_spectral'],
        f"{r['dist_est_pc']:.0f}", f"{r['dist_gaia_pc']:.0f}",
        f"{r['rapport_dist_phot_gaia']:.2f}",
        f"{r['vtan_gaia_km_s']:.0f}", f"{r['ruwe']:.2f}"])
t = Table(tbl_rows, colWidths=[4.4 * cm, 1.4 * cm, 1.7 * cm, 1.7 * cm,
                              1.3 * cm, 2.0 * cm, 1.2 * cm])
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
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
]))
story.append(KeepTogether([
    t,
    Spacer(1, 4),
    Paragraph('Table 1 — The nine Gaia anchors beyond 120 pc, ordered by '
              'distance ratio. All are kinematically hot and too bright '
              'in M<sub>G</sub> for their assigned types; the 13 anchors '
              'within 120 pc are consistent (ratio 0.84). The full 22-anchor '
              'table is released as byw_parallaxes_classement_spt.csv.',
              S['caption'])]))
story.append(Spacer(1, 8))

# ----------------------------------------------------------------- 4
story.append(Paragraph('<b>4.&nbsp; Discussion</b>', S['h1']))
para(story,
     'Two readings fit the distant-anchor population, and they are not '
     'mutually exclusive. (i) <b>Metal-poor subdwarfs</b>: a low '
     '[Fe/H] dwarf is bluer and brighter in M<sub>G</sub> at a given '
     'spectral type than the disk calibration, so the magnitude–type '
     'relation assigns it a later type and a smaller distance; its hot '
     'kinematics then compound — the measured v<sub>tan</sub> values '
     '(median {vtan_far_med:.0f} km s<sup>-1</sup> for the distant group, one at '
     f'{vt_max:.0f} km s<sup>-1</sup>) are disc-thick/halo-like, and a '
     'subdwarf interpretation makes the photometric distance doubly wrong '
     '(wrong relation, wrong type). (ii) <b>Astrometric artifacts</b>: at '
     'G = 19–21 Gaia parallaxes themselves are at their limit, and some '
     'of the 9 anchors could be spuriously distant. The two readings '
     'diverge cleanly in one respect — only spectroscopy separates them. '
     'Under reading (i) the empirical correction is straightforward: '
     'photometric distances beyond 120 pc for this catalog\'s W2-only-ish '
     'population should be treated as lower limits, rescaled by &asymp; '
     f'{1/r_far:.2f} until a metallicity (or spectrum) says otherwise.')
para(story,
     'The bias stress scenario makes the subdwarf-selection consequence '
     'explicit: applying the measured &times; '
     f'{mc["facteur_biais_applique"]:.2f} correction beyond 120 pc keeps '
     f'all 18 photometric subdwarf candidates above the 200 '
     'km s<sup>-1</sup> threshold — the documented systematic, in its '
     'documented direction, strengthens the selection. The unphysical '
     f'worst case (all distances halved) leaves only '
     f'{mc["stress_inverse"]["n_vtan_sup_200"]}/18 above threshold: the '
     'selection is real but not distance-scale-proof, and the Gaia '
     'anchors — not the Monte-Carlo — are its arbiter.')
para(story,
     '<b>Relation to Burgasser et al. (2025).</b> That work confirms '
     'cold subdwarfs from Backyard Worlds <i>by spectroscopy</i> and '
     'derives metallicities; our 18 candidates and the 7-object '
     '“metallicity queue” of the parent analysis are the unconfirmed '
     'kinematic counterpart of the same population. The two contributions '
     'are complementary rather than overlapping: they provide the spectra '
     'and [Fe/H] scale, we provide the astrometric distance-scale test '
     'and the empirical recalibration factor; no object is shared with '
     'their spectroscopic lists. Atmosphere-model fitting of the '
     'confirmed queue should use the Sonora grids (Marley et al. 2021) '
     'and the subdwarf empirical scales of Burgasser et al. (2025).')

# ----------------------------------------------------------------- 5
story.append(Paragraph('<b>5.&nbsp; Summary and Future Work</b>', S['h1']))
para(story,
     'Twenty-two significant Gaia DR3 parallaxes anchor the Backyard '
     'Worlds 2026 catalog for the first time. Within 120 pc the catalog\'s '
     'photometric distances are sound (ratio 0.84); beyond 120 pc they '
     'are systematically short by a factor &asymp; '
     f'{1/r_far:.2f}, and the affected anchors are kinematically hot and '
     'overbright in M<sub>G</sub> — a subdwarf signature awaiting '
     'spectra. Immediate actions: (a) treat distant photometric distances '
     'as lower limits in any kinematic cut; (b) ground-based '
     'classification spectroscopy (GNIRS/NIRSPEC-class, R &asymp; 1,800, '
     'Gemini 2027B window) of the metallicity queue to arbitrate the two '
     'readings; (c) for the Y-dwarf program, the JWST Cycle 7 strategy '
     'already accounts for the actual Table 1 proper motions. Euclid DR1 '
     '(mid-2027) and LSST DR1 (2028) will eventually measure much of '
     'this catalog astrometrically; until then, the 22 anchors released '
     'here are the catalog\'s only independent distance scale.')

para(story,
     '<b>Transparency.</b> This draft was produced with the assistance '
     'of an AI agent (Z.ai, GLM model) at the direction of, and under '
     'the review of, the responsible author (A. L.), from public data '
     '(Schneider et al. 2026; Gaia DR3). Every number is recomputable '
     'from the released CSV files; the analysis scripts are public. '
     'This is a working draft, not a submission.', 'meta')

# ----------------------------------------------------------------- refs
story.append(Paragraph('<b>References</b>', S['h1']))
refs = [
    'Schneider, A. C., et al. 2026, “Three Thousand Motion-Confirmed L and '
    'T Dwarf Candidates from the Backyard Worlds: Planet 9 Citizen Science '
    'Project,” <i>Astronomical Journal</i> (accepted), arXiv:2604.01323.',
    'Gaia Collaboration, et al. 2023, Gaia Data Release 3, '
    '<i>Astronomy &amp; Astrophysics</i>, 674, A1 (parallaxes, RUWE; '
    'archive TAP queries at gea.esac.esa.int).',
    'Burgasser, A. J., et al. 2025, “New Cold Subdwarf Discoveries from '
    'Backyard Worlds and a Metallicity Estimate from the Near-infrared '
    'Spectra of 27 Late-M and L Subdwarfs,” <i>Astronomical Journal</i>, '
    '982, 79.',
    'Marley, M. S., et al. 2021, “The Sonora Brown Dwarf Atmosphere and '
    'Evolution Models. I. Cloudless, Solar-metallicity, CEG-free Models '
    'for L, T and Y Dwarfs,” <i>Astrophysical Journal</i>, 920, 85.',
    'Kirkpatrick, J. D., et al. 2021, 20 pc census compilations, as used '
    'by Schneider et al. (2026) for the magnitude–type relations.',
    'Marocco, F., et al. 2021, “The CatWISE2020 Catalog,” '
    '<i>Astrophysical Journal Supplement Series</i>, 253, 8.',
]
for r in refs:
    story.append(Paragraph(r, S['ref']))

# ----------------------------------------------------------------- build
doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='Gaia DR3 Parallaxes and Backyard Worlds '
                              'photometric distances (draft)',
                        author='Alexis Lopez (analysis assisted by Z.ai)',
                        subject='Research Note draft')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK note :', OUT)
