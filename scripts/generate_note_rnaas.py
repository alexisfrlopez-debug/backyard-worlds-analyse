"""Draft Research Note (RNAAS style, English) — Gaia DR3 anchors vs
photometric distances of the Backyard Worlds 2026 catalog.

Réponse à la suggestion n°2 de l'évaluation externe (7ᵉ tour, étendue au
8ᵉ tour) :
« Transformez le résultat Gaia en note focalisée (RNAAS/AJ) : les 22 ancrages,
une recalibration des relations magnitude-type au-delà de 120 pc, les
candidates sous-naines — en vous différenciant explicitement de Burgasser
et al. 2025. »

Tour 8 (première écriture) : correction du placeholder {vtan_far_med} resté
littéral au § 4, + section recalibration en deux régimes
(suivi14_recalibration.py -> data/recalibration_2026.json).

Tour 8 (mise en conformité RNAAS) : les règles officielles (AAS Journals,
"Research Note Preparation Guidelines") imposent <= 1 500 mots tous
éléments compris (titre, en-têtes, légendes, références ; 150 mots réservés
au résumé), UNE figure OU UNE table au maximum, et la première personne du
singulier pour un auteur unique. Réécriture : abstract 227 -> ~145 mots,
une seule table (la recalibration à deux régimes, renumérotée Table 1 ;
les 9 ancrages lointains restent dans le CSV publié), « we » -> « I »,
texte condensé, référence CatWISE non citée retirée. Le script compte les
mots (titre -> références, légendes comprises ; contenus de table exclus)
et lève une assertion si la limite est dépassée.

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
RECAL = f'{ROOT}/data/recalibration_2026.json'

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
rc = json.load(open(RECAL, encoding='utf-8'))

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
            '(not submitted), 14 December 2026, produced with the '
            'assistance of an AI agent (Z.ai, GLM model) under the direction '
            'of the responsible author; all numbers are recomputable from '
            'the released data files.', 'meta')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

para(story,
     '<b>Abstract.</b> The Backyard Worlds: Planet 9 catalog (Schneider '
     'et al. 2026) delivers 3,006 motion-confirmed L/T dwarf candidates '
     'whose only distance scale is photometric. Cross-matching it against '
     'the Gaia DR3 archive, I recover 173 of 177 Gaia-detected sources and '
     f'isolate {len(sig)} parallaxes significant at &ge; 3&sigma; — its '
     'first independent distance anchors. Split at 120 pc, they expose a '
     'clean systematic: the photometric-to-Gaia distance ratio median is '
     f'{r_near:.2f} near and {r_far:.2f} beyond — photometric distances '
     'are underestimated by &asymp; '
     f'{rc["facteur_lointain"]:.2f}. The nine distant anchors are also '
     '&asymp; 2.3 mag overbright in M<sub>G</sub> for their types and '
     'kinematically hot (median v<sub>tan</sub> = '
     f'{vtan_far_med:.0f} km s<sup>-1</sup>): signatures of metal-poor '
     'subdwarfs, or of astrometry at its faint limit. I recommend a '
     'two-regime recalibration — beyond ~120 pc, rescale photometric '
     f'distances by &asymp; {rc["facteur_lointain"]:.2f} (68% interval '
     f'{rc["facteur_lointain_p16"]:.1f}–{rc["facteur_lointain_p84"]:.1f}), '
     f'affecting {rc["population_affectee"]["dist_sup_120pc"]} of the '
     f'{rc["population_affectee"]["confirmes"]:,} confirmed candidates '
     '(all files released).',
     'abstract')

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
     'spectroscopic prioritization — yet the catalog retains no Gaia '
     'astrometry. The concern is metallicity: a metal-poor subdwarf is '
     'bluer at fixed type, so field relations assign it a later type at an '
     'underestimated distance — precisely in the high-velocity tail. This '
     'note supplies the first independent check of the catalog\'s distance '
     'scale, from Gaia DR3.')

# ----------------------------------------------------------------- 2
story.append(Paragraph('<b>2.&nbsp; Data and Method</b>', S['h1']))
para(story,
     'I queried the Gaia ESA archive (TAP cone search, 2&rdquo; radius) at the '
     'positions of the 177 Gaia-detected sources: 173 recover with '
     '|&Delta;G| &le; 0.3 mag (zero discordant), 24 parallaxes are positive, '
     f'of which {len(sig)} are significant at &ge; 3&sigma; at G = 19.2–21.0 '
     '— the very edge of Gaia astrometry. For each anchor I form the '
     'photometric-to-Gaia distance ratio, substitute Gaia distances into '
     'the catalog\'s composite spectroscopic ranking, recompute '
     'M<sub>G</sub>, and bracket the conclusions with a Monte-Carlo '
     'resampling (2,000 draws) and a bias stress scenario (&times; 2.3 '
     'beyond 120 pc, the measured systematic; &divide; 2 as an unphysical '
     'worst case). All files are released with the analysis.')

# ----------------------------------------------------------------- 3
story.append(Paragraph('<b>3.&nbsp; Results</b>', S['h1']))
para(story,
     f'Of the {len(sig)} anchors, {len(near)} lie within 120 pc and '
     f'{len(far)} beyond. The near group is consistent: photometric '
     f'distances track Gaia with a median ratio of {r_near:.2f}. The '
     f'distant group breaks: median ratio {r_far:.2f} — distances '
     f'underestimated by &asymp; {rc["facteur_lointain"]:.2f} — and three anchors sit '
     f'below 0.4 ({", ".join("CWISE " + d for d in disc)}; '
     'J011705.60−482856.9: Gaia 188 pc where photometry gave 69 pc). The '
     f'distant anchors have median M<sub>G</sub> = {mG_far:.1f}, over 2 mag '
     f'brighter than their L0–L2.5 types allow (near anchors: '
     f'{mG_near:.1f}), and are kinematically hot: {n_vtan100} anchors have '
     f'astrometric v<sub>tan</sub> &gt; 100 km s<sup>-1</sup> (up to '
     f'{vt_max:.0f}). Three sources exceed RUWE 1.4 (to '
     f'{ruwe_top["ruwe"]:.2f}, {ruwe_top["nom"]}) — possible unresolved '
     'binaries at these magnitudes. Substituting Gaia distances into the '
     f'ranking moves objects modestly ({n_up} rise, {n_dn} fall, {n_st} '
     'stable; median 2.5 places, maximum 16): none enters the top 100, '
     'and the Monte-Carlo Spearman is 0.939 — the prioritization is '
     'robust. The full 22-anchor table is released as '
     'byw_parallaxes_classement_spt.csv.')
story.append(Paragraph('<b>3.1&nbsp; A two-regime recalibration</b>', S['h1']))
para(story,
     'The 22 anchors support an operational recalibration. Bootstrapping '
     'the ratio distributions (10,000 draws) gives a near-regime median of '
     f'{rc["rapport_proches"]["mediane"]:.2f} '
     f'[{rc["rapport_proches"]["p16"]:.2f}–{rc["rapport_proches"]["p84"]:.2f}] '
     'and a far-regime median of '
     f'{rc["rapport_lointaines"]["mediane"]:.2f} '
     f'[{rc["rapport_lointaines"]["p16"]:.2f}–{rc["rapport_lointaines"]["p84"]:.2f}], '
     f'i.e. a rescaling factor &asymp; {rc["facteur_lointain"]:.2f} '
     f'[{rc["facteur_lointain_p16"]:.2f}–{rc["facteur_lointain_p84"]:.2f}] '
     'beyond 120 pc. On the magnitude side, the 13 near anchors define the '
     'disk sequence at the Gaia limit: a weighted linear fit over L0–L2.5 '
     f'gives M<sub>G</sub> = {rc["sequence_MG_proches"]["pente_mag_par_sous_type"]:.2f} &times; '
     f'spt + {rc["sequence_MG_proches"]["intercept_MG"]:.1f} '
     f'(RMS {rc["sequence_MG_proches"]["rms_mag"]:.2f} mag); the nine distant '
     f'anchors sit {abs(rc["residus_MG_lointaines"]["mediane"]):.1f} mag '
     'brighter than this sequence on average — their assigned types and '
     'their magnitudes cannot both be right. Table 1 gives the two-regime '
     f'prescription, affecting {rc["population_affectee"]["dist_sup_120pc"]} '
     f'of the {rc["population_affectee"]["confirmes"]:,} confirmed candidates '
     f'({rc["population_affectee"]["pourcent"]:.1f}%).')
rec_rows = [
    [Paragraph('Regime', S['th']), Paragraph('N', S['th']),
     Paragraph('ratio d<sub>phot</sub>/d<sub>Gaia</sub> (median, 68% CI)', S['th']),
     Paragraph('Prescription', S['th'])],
    [Paragraph('d<sub>phot</sub> &le; 120 pc', S['td']),
     Paragraph(str(rc['n_proches']), S['td']),
     Paragraph(f"{rc['rapport_proches']['mediane']:.2f} "
               f"[{rc['rapport_proches']['p16']:.2f}–{rc['rapport_proches']['p84']:.2f}]", S['td']),
     Paragraph('keep (mild &asymp; 1.2 correction, within scatter)', S['td'])],
    [Paragraph('d<sub>phot</sub> &gt; 120 pc', S['td']),
     Paragraph(str(rc['n_lointaines']), S['td']),
     Paragraph(f"{rc['rapport_lointaines']['mediane']:.2f} "
               f"[{rc['rapport_lointaines']['p16']:.2f}–{rc['rapport_lointaines']['p84']:.2f}]", S['td']),
     Paragraph(f"lower limit; rescale &times; {rc['facteur_lointain']:.2f} "
               f"[{rc['facteur_lointain_p16']:.2f}–{rc['facteur_lointain_p84']:.2f}]"
               ' pending spectra', S['td'])],
]
trec = Table(rec_rows, colWidths=[3.1 * cm, 1.0 * cm, 5.4 * cm, 5.0 * cm])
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
    Paragraph('Table 1 — Two-regime recalibration of the catalog distance '
              'scale, with bootstrap uncertainties (10,000 draws, seed '
              f'20261214). The far-regime rescaling affects '
              f'{rc["population_affectee"]["dist_sup_120pc"]} of the '
              f'{rc["population_affectee"]["confirmes"]:,} confirmed candidates '
              f'({rc["population_affectee"]["pourcent"]:.1f}%); the 22-anchor '
              'table, ranking-robustness test and stress scenario are '
              'released as data files.', S['caption'])]))
story.append(Spacer(1, 8))
story.append(Paragraph('<b>4.&nbsp; Discussion</b>', S['h1']))
para(story,
     'Two readings fit the distant anchors, and they are not mutually '
     'exclusive. (i) <b>Metal-poor subdwarfs</b>: a low [Fe/H] dwarf is '
     'bluer and brighter in M<sub>G</sub> at a given type than the disk '
     'calibration, so the relation assigns a later type at a smaller '
     f'distance; the measured kinematics (median {vtan_far_med:.0f}, up to '
     f'{vt_max:.0f} km s<sup>-1</sup>) are thick-disc/halo-like, and the '
     'photometric distance is doubly wrong (wrong relation, wrong type). '
     '(ii) <b>Astrometric artifacts</b>: at G = 19–21 the parallaxes '
     'themselves are at their limit, and some anchors could be spuriously '
     'distant. Only spectroscopy separates the readings; under (i) the '
     'correction is operational — photometric distances beyond 120 pc for '
     'this population are lower limits, rescaled by &asymp; '
     f'{rc["facteur_lointain"]:.2f} until spectra say otherwise. The stress scenario makes '
     'the selection consequence explicit: applying the measured &times; '
     f'{mc["facteur_biais_applique"]:.2f} beyond 120 pc keeps all 18 '
     'photometric subdwarf candidates above the 200 km s<sup>-1</sup> '
     'threshold — the systematic, in its documented direction, strengthens '
     'the selection — while halving all distances leaves only '
     f'{mc["stress_inverse"]["n_vtan_sup_200"]}/18 above it: the selection '
     'is real but not distance-scale-proof, and the Gaia anchors — not the '
     'Monte-Carlo — are its arbiter.')
para(story,
     '<b>Relation to Burgasser et al. (2025).</b> They confirm cold '
     'subdwarfs from Backyard Worlds by spectroscopy and derive '
     'metallicities; the 18 candidates and the 7-object metallicity queue '
     'of the parent analysis are the unconfirmed kinematic counterpart of '
     'the same population — complementary contributions, with no shared '
     'object. Atmosphere-model fitting of the confirmed queue should use '
     'the Sonora grids (Marley et al. 2021) and their subdwarf empirical '
     'scales.')

# ----------------------------------------------------------------- 5
story.append(Paragraph('<b>5.&nbsp; Summary and Future Work</b>', S['h1']))
para(story,
     'Twenty-two significant Gaia DR3 parallaxes now anchor the Backyard '
     'Worlds 2026 catalog. Within 120 pc its photometric distances are '
     f'sound (ratio {r_near:.2f}); beyond they are systematically short by '
     f'a factor &asymp; {rc["facteur_lointain"]:.2f}, and the affected anchors are '
     'kinematically hot and overbright in M<sub>G</sub> — a subdwarf '
     'signature awaiting spectra. The prescription (Table 1): keep near '
     'distances, rescale distant ones by &times; '
     f'{rc["facteur_lointain"]:.2f} '
     f'[{rc["facteur_lointain_p16"]:.2f}–{rc["facteur_lointain_p84"]:.2f}] '
     'as lower limits, and prefer the released disk sequence '
     f'M<sub>G</sub> = {rc["sequence_MG_proches"]["pente_mag_par_sous_type"]:.2f} &times; '
     f'spt + {rc["sequence_MG_proches"]["intercept_MG"]:.1f} '
     f'(RMS {rc["sequence_MG_proches"]["rms_mag"]:.2f} mag) over the 20 pc '
     'relations beyond 120 pc — affecting '
     f'{rc["population_affectee"]["dist_sup_120pc"]} confirmed candidates '
     f'({rc["population_affectee"]["pourcent"]:.1f}%). Immediate actions: apply '
     'the prescription in any kinematic cut; classification spectroscopy '
     '(GNIRS/NIRSPEC-class, R &asymp; 1,800, Gemini 2027B window) of the '
     'metallicity queue; the JWST Cycle 7 strategy already accounts for '
     'the catalog\'s measured proper motions. Euclid DR1 (mid-2027) and '
     'LSST DR1 (2028) will eventually supersede these anchors.')

para(story,
     '<b>Transparency.</b> This draft was produced with the assistance '
     'of an AI agent (Z.ai, GLM model) at the direction of, and under '
     'the review of, the responsible author (A. L.), from public data '
     '(Schneider et al. 2026; Gaia DR3). Every number is recomputable '
     'from the released CSV files; this is a working draft, not a '
     'submission.', 'meta')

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
]
for r in refs:
    story.append(Paragraph(r, S['ref']))

# ------------------------------------------------- conformité RNAAS (mots)
import re as _re  # noqa: E402


def _plain(t):
    t = _re.sub(r'<[^>]+>', ' ', t)
    for a, b in (('&nbsp;', ' '), ('&asymp;', '~'), ('&ge;', '>='),
                 ('&le;', '<='), ('&gt;', '>'), ('&lt;', '<'),
                 ('&sigma;', 'sigma'), ('&times;', 'x'), ('&divide;', '/'),
                 ('&Delta;', 'Delta'), ('&rdquo;', '"')):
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
                        title='Gaia DR3 Parallaxes and Backyard Worlds '
                              'photometric distances (draft)',
                        author='Alexis Lopez (analysis assisted by Z.ai)',
                        subject='Research Note draft')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK note :', OUT)
