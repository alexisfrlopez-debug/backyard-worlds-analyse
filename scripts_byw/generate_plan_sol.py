"""Plan de suivi au sol — file « métallicité » (7 candidates) — ReportLab.

Corps + fusion couverture (même gabler que la proposition Cycle 7) :
GNIRS/Gemini North pour les 5 candidates accessibles depuis Mauna Kea,
FIRE/Magellan ou X-shooter/VLT pour les 2 australes, NIRSPEC/Keck et
IRCS/Subaru en alternatives ; éphémérides 2026.5-2028.5 ; budget photonique ;
semestres 2027B-2028A. Sortie : download/plan_suivi_sol_metallicite_gnirs.pdf
"""
import json
import math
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

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

DATA = '/home/z/my-project/data'
FAITS = json.load(open('/home/z/my-project/download/faits_canoniques_v26.json', encoding='utf-8'))
assert FAITS['airmass_sol']['J011705.60-482856.9']['Paranal'] == [66.1, 1.09]
assert FAITS['airmass_sol']['J192528.66-444042.6']['Las Campanas'] == [30.3, 1.98]
OUT_BODY = os.path.join(DATA, 'plan_sol_body.pdf')
COVER = os.path.join(DATA, 'cover_plan_sol.pdf')
OUT = '/home/z/my-project/download/plan_suivi_sol_metallicite_gnirs.pdf'
CSV_MET = '/home/z/my-project/download/donnees/byw_metallicite_7_candidates.csv'
CSV_MAST = '/home/z/my-project/download/donnees/byw_mast_ecran.csv'

FONT_DIR = '/usr/share/fonts'
pdfmetrics.registerFont(TTFont('FreeSerif', f'{FONT_DIR}/truetype/freefont/FreeSerif.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Bold', f'{FONT_DIR}/truetype/freefont/FreeSerifBold.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Italic', f'{FONT_DIR}/truetype/freefont/FreeSerifItalic.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-BoldItalic', f'{FONT_DIR}/truetype/freefont/FreeSerifBoldItalic.ttf'))
registerFontFamily('FreeSerif', normal='FreeSerif', bold='FreeSerif-Bold',
                   italic='FreeSerif-Italic', boldItalic='FreeSerif-BoldItalic')
install_font_fallback()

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

HEADER_TEXT = ("Suivi au sol · File « métallicité » — spectroscopie des "
               "15 candidates cinématiquement chaudes DR4 (noyau 7 + extension 8)")
FOOTER_TEXT = "Alexis Lopez — Plan de suivi au sol (complément JWST)"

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
        cap = Paragraph(f'Tableau {TAB_NO["count"]} — {caption}', S['caption'])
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


def fr(x, dec=2):
    s = f'{x:.{dec}f}'
    return s.replace('.', ',')


# ---------------------------------------------------------------- data
met = pd.read_csv(CSV_MET, encoding='utf-8-sig')
met = met.sort_values('vtan_gaia_km_s', ascending=False)
# Tour 10 : valeurs DR4 pour le noyau + extension complète
met_dr4 = pd.read_csv('/home/z/my-project/download/donnees/byw_metallicite_file_dr4.csv',
                      encoding='utf-8-sig')
noyau_dr4 = met_dr4[met_dr4['file'].str.startswith('noyau')].copy()
ext_dr4 = met_dr4[met_dr4['file'].str.startswith('extension')].copy()
_no4 = noyau_dr4.set_index('nom')
for _c in ('dist_gaia_pc', 'vtan_gaia_km_s', 'ruwe', 'rapport_dist_phot_gaia'):
    met[_c] = met['nom'].map(_no4[_c])
n = len(met)
j_med = met['J'].median()
vt_min = met_dr4['vtan_gaia_km_s'].min()
vt_max = met_dr4['vtan_gaia_km_s'].max()
d_min, d_max = met_dr4['dist_gaia_pc'].min(), met_dr4['dist_gaia_pc'].max()
pm_max = met_dr4['pm_total_mas_an'].max()
nord = met[met['dec_deg'] >= -20]
sud = met[met['dec_deg'] < -40]
ext_nord = ext_dr4[ext_dr4['dec_deg'] >= -20]
ext_sud = ext_dr4[ext_dr4['dec_deg'] < -40]
mast = pd.read_csv(CSV_MAST, encoding='utf-8-sig')
m_met = mast[mast['cible'].isin(met['nom'])]
jwst_met = m_met[m_met['obs_collection'] == 'JWST']
print(f"Métallicité : noyau {n} + extension {len(ext_dr4)} ; J médian {j_med:.1f} ; "
      f"v_tan DR4 {vt_min:.0f}-{vt_max:.0f} km/s ; d {d_min:.0f}-{d_max:.0f} pc ; "
      f"PM max {pm_max:.0f} mas/an ; ext nord {len(ext_nord)} / sud profond {len(ext_sud)}")

# ---------------------------------------------------------------- story
story = []

story.append(Paragraph('<b>En bref</b>', S['h1']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=0, spaceAfter=12))
kpi_row(story, [
    ('7 + 8', 'noyau 2027B + extension DR4 2028A'),
    (f'{vt_min:.0f}–{vt_max:.0f} km/s', 'vitesses tangentielles Gaia DR4'),
    (f'{fr(j_med, 1)}', 'magnitude J médiane (noyau)'),
    ('≈ 15-25 h', 'temps sol 2027B (+ extension 2028A)'),
])
para(story,
     "Le programme JWST Cycle 7 en préparation vise les 28 candidates naines Y "
     "détectées en bande W2 seule. Le complément logique au sol est une autre "
     "file du même catalogue : les candidates à parallaxe Gaia significative "
     "(≥ 3σ) dont la vitesse tangentielle <i>mesurée</i> — et non extrapolée — "
     "dépasse 100 km/s. Le croisement DR3 du tour précédent en livrait 7 ; "
     "<b>Gaia DR4 (66 mois, publié le 2 décembre 2026 — rapport § 10.4-10.5) "
     "en livre 15</b>, de 102 à 206 km/s. Ce plan retient un <b>noyau de "
     "7 candidates pour l'appel Gemini 2027B</b> — chaudes à la fois en DR3 et "
     "en DR4, RUWE sain, J ≤ 17,2 : double confirmation astrométrique — et "
     "réserve les <b>8 nouvelles chaudes DR4 à l'extension 2028A</b> (dont "
     "5 portent le drapeau « unreliable astrometry » et 2 sont australes "
     "profondes). Il décrit leur spectroscopie depuis le sol, "
     "l'instrument à affecter à chacune selon sa position, les éphémérides "
     "de pointage (mouvements propres Gaia jusqu'à "
     f"{fr(pm_max, 0)} mas/an, soit ~0,26\"/an pour la plus rapide) et le budget "
     "de temps correspondant. L'écran d'archives MAST exécuté en décembre 2026 "
     "confirme qu'aucune observation JWST ni HST pointée n'existe sur ces "
     "positions : il n'y a pas de raccourci archivale, la spectroscopie "
     "doit être obtenue. "
     "<i>Divulgation.</i> Plan mis à jour le 16 décembre 2026 (12ᵉ tour : la "
     "note RNAAS est désormais CONDITIONNELLE à un spectre test — J011705 et "
     "J213116, cibles n° 1 de ce plan, sont le chemin le plus court vers ce "
     "spectre ; 11ᵉ tour : "
     "calendrier ESO corrigé, cibles n° 1 explicitées, sélection G ≤ 21 "
     "modélisée — rapport § 10.4) avec l'assistance "
     "d'un agent d'intelligence artificielle (Z.ai, modèle GLM) sous la "
     "direction de l'auteur responsable, Alexis Lopez ; chaînage "
     "reproductible (scripts diffusés avec le plan).")

# ---------------------------------------------------------------- 1
chapter(story, '1. Pourquoi ces quinze candidates (noyau 7 + extension DR4)')
para(story,
     "Le croisement Gaia DR3 mené sur le catalogue Backyard Worlds 2026 avait "
     "livré 22 parallaxes significatives, toutes aux magnitudes G 19 à 21 — "
     "la limite astrométrique de Gaia. <b>Gaia DR4 (66 mois, publié le "
     "2 décembre 2026) multiplie ce rendement par 5,5</b> : 120 parallaxes "
     "≥ 3σ (102 ≥ 5σ), dont <b>15 candidates à vitesse tangentielle mesurée "
     "supérieure à 100 km/s</b> (102 à 206 km/s), signature de populations du "
     "disque épais ou du halo. Sept de ces ancrages étaient déjà chauds en "
     "DR3 : ils forment le <b>noyau 2027B</b>, doublement confirmé (chaudes "
     "dans les deux solutions, RUWE ≤ 1,17, J ≤ 17,2) ; les 8 autres sont "
     "chaudes en DR4 seulement (dont 5 drapeautées) et forment "
     "l'<b>extension 2028A</b>. Leurs distances photométriques trahissent en "
     "revanche un problème récurrent : le rapport distance photométrique / "
     "distance Gaia s'échelonne de 0,18 à 0,77 (noyau : 0,18 à 0,63) — "
     "quatre candidates (J011705.60−482856.9, J144531.27+304107.3, "
     "J192528.53−883931.7 et la « L6 » J213116.50−125010.1) sont "
     "discordantes d'un facteur supérieur à 2. Le cas de J213116 est "
     "emblématique : à sa distance Gaia (224 pc en DR4), sa "
     "magnitude absolue G est incohérente d'environ 3 mag avec une L6 de "
     "champ — le portrait typique d'une sous-naine dont les couleurs décalées "
     "imitent un type spectral plus tardif.")
para(story,
     "<b>Cibles n° 1 du programme — le progrès réel, c'est un spectre.</b> "
     "L'évaluation indépendante du 15/12 le demande explicitement et le "
     "croisement DR4 du rapport (§ 10.5) le justifie : J011705.60−482856.9 "
     "(parallaxe 9,2σ, v_tan 187 km/s, 69 pc photométriques contre 174 "
     "mesurés) et J213116.50−125010.1 (la « L6 » que Gaia place à 224 pc, "
     "RUWE 1,03, rapport de distances 0,18) sont les deux anomalies les plus "
     "extrêmes de l'échantillon DR4 : un seul spectre GNIRS/FIRE (ou "
     "X-shooter au VLT via FTC 118A) tranche sous-naine pauvre en métaux "
     "contre artefact d'astrométrie ou de phototypage. Toute chose égale, "
     "elles ouvrent chaque passe du noyau et l'ordre du tableau du § 3 en "
     "tient compte.")
para(story,
     "Deux lectures restent ouvertes, toutes deux instructives. Ou bien ce "
     "sont de vraies sous-naines de faible métallicité — leurs vitesses le "
     "suggèrent — et leurs spectres livreront le premier échantillon de "
     "sous-naines L/T sélectionnées par science citoyenne avec parallaxe et "
     "cinématique mesurées. Ou bien l'astrométrie Gaia dérive pour ces "
     "sources très rouges au bord des capacités du détecteur, et la "
     "spectroscopie de champ normal remettra les parallaxes en question. "
     "<b>Gaia DR4 (publié le 2 décembre 2026) a été intégré au rapport "
     "(§ 10.4-10.5)</b> : il confirme les deux régimes de distance et la "
     "cinématique chaude, mais signale 74 % des 120 ancrages comme "
     "astrométriquement non fiables — il ne tranche donc pas entre "
     "sous-naines et artefacts ; la spectroscopie tranche. "
     "Dans les deux scénarios, les "
     "spectres sont la marche suivante : ils seuls départagent "
     "métallicité faible, gravité faible ou astrométrie douteuse.")

# ---------------------------------------------------------------- 2
chapter(story, '2. Les cibles')
rows = []
for _, r in met.iterrows():
    rows.append([
        r['nom'], str(r['type_spectral']), fr(r['J']), fr(r['couleur_J_K'], 2),
        fr(r['W2']), f"{r['dist_gaia_pc']:.0f}", f"{r['vtan_gaia_km_s']:.0f}",
        fr(r['ruwe'], 2), f"{r['dec_deg']:+.1f}°",
    ])
data_table(story,
           ['Désignation', 'Type phot.', 'J', 'J−K', 'W2', 'd (pc)',
            'v_tan (km/s)', 'RUWE', 'Dec'],
           rows, [0.20, 0.08, 0.07, 0.09, 0.08, 0.08, 0.13, 0.09, 0.18],
           caption="Noyau 2027B — les 7 candidates de la file « métallicité », "
                   "classées par vitesse tangentielle décroissante. Distance, "
                   "v_tan et RUWE : Gaia DR4 (≥ 3σ, appariement sain ; mise à "
                   "jour du 10ᵉ tour — les valeurs DR3 figurent dans le "
                   "journal des corrections) ; RUWE médian 1,04 (vérifié au "
                   "13ᵉ tour sur les valeurs DR4 du CSV) — aucune "
                   "signature nette de binaire non résolue.",
           aligns=['l', 'c', 'c', 'c', 'c', 'c', 'c', 'c', 'c'])
para(story,
     "Leurs mouvements propres Gaia imposent des éphémérides de pointage : la plus "
     "rapide dérive de ~0,26\" par an — comparable à la demi-largeur d'une "
     "fente GNIRS de 0,3\", d'où l'usage des positions à la date d'observation. "
     "Des positions prédites aux époques 2026,5, 2027,5 et 2028,5 sont livrées "
     "dans <i>byw_metallicite_7_candidates.csv</i> (colonnes "
     "<i>ra_deg_ep20xx_*</i>) et au format d'import APT avec PM et parallaxe "
     "dans <i>byw_metallicite_7_apt.csv</i>. Les pointages doivent viser la "
     "position à la date d'observation, pas celle du catalogue. La file DR4 "
     "complète — noyau et extension, avec éphémérides 2026,5-2028,5 — est "
     "livrée dans <i>byw_metallicite_file_dr4.csv</i>.")
para(story,
     "<b>Extension 2028A — les 8 nouvelles chaudes DR4.</b> Chaudes en DR4 "
     "seulement, elles attendent la fenêtre 2028A et le lever des drapeaux "
     "(5 sur 8 portent « unreliable astrometry »). Leurs magnitudes J "
     "(16,19 à 16,73) les rendent aussi accessibles que le noyau ; deux sont "
     "australes profondes (Dec −46,3° et −25,1° → FIRE/Magellan ou "
     "X-shooter/VLT), les autres accessibles depuis Mauna Kea. La table "
     "complète figure dans <i>byw_metallicite_file_dr4.csv</i>.")
rows_ext = []
for _, r in ext_dr4.iterrows():
    rows_ext.append([
        r['nom'], str(r['type_spectral']), fr(r['J']),
        f"{r['dist_gaia_pc']:.0f}", f"{r['vtan_gaia_km_s']:.0f}",
        fr(r['ruwe'], 2), ('oui' if r['unreliable_astrometry'] else 'non'),
        f"{r['dec_deg']:+.1f}°",
    ])
data_table(story,
           ['Désignation', 'Type phot.', 'J', 'd_Gaia (pc)', 'v_tan (km/s)',
            'RUWE', 'Drapeau', 'Dec'],
           rows_ext, [0.22, 0.09, 0.08, 0.12, 0.14, 0.09, 0.11, 0.15],
           caption="Extension DR4 — 8 nouvelles candidates cinématiquement "
                   "chaudes (v_tan mesuré > 100 km/s, parallaxe ≥ 3σ), "
                   "fenêtre 2028A. Distance, v_tan, RUWE : Gaia DR4. « Drapeau » = "
                   "« unreliable astrometry » de DR4.",
           aligns=['l', 'c', 'c', 'c', 'c', 'c', 'c', 'c'])
eph = met.head(3)
rows = []
for _, r in eph.iterrows():
    dra = (r['ra_deg_ep2028_5'] - r['ra_deg_ep2026_5']) * math.cos(
        math.radians(r['dec_deg']))
    dde = r['dec_deg_ep2028_5'] - r['dec_deg_ep2026_5']
    derive = math.hypot(dra, dde) * 3600.0
    rows.append([
        r['nom'], f"{r['pm_total_mas_an']:.0f}",
        f"{r['ra_deg_ep2027_5']:.5f}°", f"{r['dec_deg_ep2027_5']:+.5f}°",
        f"{fr(derive, 2)}\"",
    ])
data_table(story,
           ['Désignation', 'PM total (mas/an)', 'RA prévue 2027,5',
            'Dec prévue 2027,5', 'Dérive totale 2026,5→2028,5 (arcsec)'],
           rows, [0.22, 0.15, 0.23, 0.22, 0.18],
           caption="Éphémérides des trois candidates les plus rapides "
                   "(propagation linéaire des PM Gaia J2016.0 ; les positions "
                   "catalogue sont cohérentes avec Gaia à ±2\" près).",
           aligns=['l', 'c', 'c', 'c', 'c'])

# ---------------------------------------------------------------- 3
chapter(story, '3. Instruments et répartition')
para(story,
     f"La répartition en déclinaison dicte l'arsenal : {len(nord)} candidates "
     "sont accessibles depuis l'hémisphère nord (Dec de −12,8° à +63,3°, "
     "élévation ≥ 40° depuis Mauna Kea) et 2 sont profondément australes "
     "(Dec −48,5° et −88,7°) — la seconde ne se lève même pas depuis Hawaï. "
     "L'instrument de référence pour la classification des naines brunes à "
     "8 mètres est GNIRS, au foyer de Gemini North : son mode cross-dispersé "
     "couvre 0,85-2,5 µm en un seul réglage (réseau 32 l/mm, caméra courte, "
     "R ≈ 1 800 pour une fente de 0,3\"), exactement la plage où se lisent "
     "les diagnostics de métallicité. Le réseau 111 l/mm offre R ≈ 7 200 en "
     "bande J (caméra courte) pour la seconde passe, haute résolution.")
para(story,
     "Le spectrograph NIRSPEC — précision utile, il est au Keck II, pas au "
     "Subaru ; l'instrument comparable au Subaru est IRCS — offre deux "
     "compléments : son prisme R ≈ 2 500 (0,95-2,5 µm) pour une "
     "classification rapide indépendante, et son mode échelle R ≈ 25 000 "
     "pour les doublets K I résolus. IRCS couvre la même gamme en grisms "
     "(R ≈ 400-1 400) et en échelle (R ≈ 5 000-20 000). Pour les deux "
     "candidates australes, FIRE au télescope Magellan Baade (R ≈ 6 000, "
     "0,8-2,5 µm) ou X-shooter au VLT (R ≈ 500-5 000, 0,3-2,5 µm) sont les "
     "choix naturels ; FLAMINGOS-2 à Gemini South (R ≈ 300-1 300) reste une "
     "option basse résolution. Attention : GNIRS n'est pas au Sud — les "
     "positions déc −48,5° et −88,7° n'y sont pas observables.")
rows = [
    ['GNIRS — Gemini North', 'R ≈ 1 800 (32 l/mm, XD, 0,85-2,5 µm)',
     'classification JHK, 5 nord', 'file d\u2019attente queue'],
    ['NIRSPEC — Keck II', 'R ≈ 2 500 (prisme) ; échelle R ≈ 25 000',
     'confirmation + K I résolus (1-2 cibles)', 'classique / NASA'],
    ['IRCS — Subaru', 'grisms R ≈ 400-1 400 ; échelle R ≈ 5 000-20 000',
     'alternative nord', 'classique'],
    ['FIRE — Magellan Baade', 'R ≈ 6 000 (0,8-2,5 µm)',
     'les 2 australes', 'classique'],
    ['X-shooter — VLT', 'R ≈ 500-5 000 (0,3-2,5 µm)',
     'les 2 australes (option)', 'ESO'],
]
data_table(story, ['Instrument — télescope', 'Configurations', 'Rôle ici', 'Accès'],
           rows, [0.24, 0.34, 0.28, 0.14],
           caption="Arsenal instrumental. La configuration de classification "
                   "retenue : GNIRS cross-dispersé 32 l/mm, fente 0,3\", "
                   "R ≈ 1 800, 0,85-2,5 µm en un seul réglage.",
           aligns=['l', 'l', 'l', 'c'])
para(story,
     "Budget photonique pour R ≈ 1 800 en bande J sur un 8,1 m (fente 0,3\", "
     "rendement total ≈ 0,12, extraction 0,27 arcsec² de ciel) : J = 16,2 "
     "donne S/N ≈ 260 par élément en 1 h, J = 16,6 environ 210, J = 17,1 "
     "environ 150. Le plafond pratique — soustraction de ciel entre les raies "
     "OH, résidus telluriques — ramène ces valeurs vers S/N ≈ 30-60 par "
     "élément : le plan retient 1,5 à 2,5 h par cible pour garantir S/N ≥ 30 "
     "sur tout le spectre utile, avec étoile A0V proche pour la calibration "
     "tellurique et photométrique. La seconde passe haute résolution (R ≥ 7 "
     "000) sur 2 à 3 candidates clés demande 2 à 3 h supplémentaires par "
     "cible.")

# ---------------------------------------------------------------- 4
chapter(story, '4. Plan d\u2019observation et calendrier')
rows = [
    ['Niveau 1 — classification JHK (R ≈ 1 800)', '7', '1,5-2,5 h + 0,5-1 h cal.',
     '≈ 15-25 h'],
    ['Niveau 2 — haute résolution (R ≥ 7 000)', '2-3 candidates clés',
     '2-3 h par cible', '≈ 5-9 h'],
    ['Extension DR4 — classification (2028A)', '8',
     '1,5-2,5 h + 0,5-1 h cal.', '≈ 16-25 h'],
]
data_table(story, ['Passe', 'Cibles', 'Temps unitaire', 'Total'],
           rows, [0.38, 0.16, 0.26, 0.20],
           caption="Budget de temps indicatif (pré-ITC). Niveau 2 prioritaire : "
                   "J011705.60−482856.9 (v_tan 187 km/s en DR4) et la « L6 » "
                   "J213116.50−125010.1 (rapport de distances 0,18). L'extension "
                   "DR4 vise la fenêtre 2028A, après validation des 7 du "
                   "noyau et lever des drapeaux DR4.",
           aligns=['l', 'c', 'c', 'c'])
para(story,
     "Le calendrier s'appuie sur les appels en vigueur, revus au 11ᵉ tour : "
     "Gemini reste semestriel — 2027B (observations 01/08/2027-31/01/2028, "
     "dépôt attendu fin mars 2027) puis 2028A (02-07/2028, dépôt attendu "
     "~30 septembre-1<sup>er</sup> octobre 2027, en même temps que la "
     "proposition Cycle 7). <b>ESO, lui, est passé aux cycles annuels</b> : "
     "P118 couvre le 1<sup>er</sup> mai 2027-30 avril 2028 et son appel "
     "ordinaire a clôturé le 22/09/2026 ; le découpage P112/P113 semestriel "
     "utilisé aux tours précédents n'existe plus — correction du calendrier "
     "signalée par l'évaluation indépendante du 15/12. Les voies rapides "
     "Fast Track FTC prennent le relais : FTC 117B (dépôt 16/12/2026 12h00 "
     "CET, observations mars-avril 2027, plafond 30 h) est trop imminent "
     "pour un premier dépôt indépendant ; <b>l'appel FTC 118A, annoncé pour "
     "février 2027, couvre mai-août 2027</b> et constitue la première échéance "
     "réaliste pour X-shooter ; suivent FTC 118B (septembre-décembre 2027) "
     "et 118C (janvier-avril 2028), puis l'appel ordinaire P119 (~septembre "
     "2027) pour les demandes plus vastes. Magellan garde ses fenêtres "
     "semestrielles comparables. Ce plan cible donc <b>Gemini 2027B pour le "
     "noyau</b> (première moitié de l'échantillon nord), <b>FTC 118A pour "
     "les australes au VLT</b> et 2028A pour le solde. En amont des "
     "dépôts, deux préparatifs : l'empilement multi-époques UNWISE/NEOWISE "
     "pour des mouvements propres indépendants de Gaia, et l'ingestion de "
     "Gaia DR4 dès sa publication pour raffermir les parallaxes limites.")

# ---------------------------------------------------------------- 5
chapter(story, '5. Analyse et retombées')
bullets(story, [
    "<b>Diagnostic spectral.</b> Indices H<sub>2</sub>O-J et H<sub>2</sub>O-H, "
    "bande FeH de Wing-Ford à 0,99 µm, Na I à 1,14 et 2,21 µm, doublets K I à "
    "1,17/1,25/1,52 µm : les sous-naines se signalent par des métaux "
    "affaiblis et des indices d'eau renforcés — l'inverse des objets jeunes à "
    "faible gravité, d'où la nécessité de R ≥ 1 800 pour séparer les deux "
    "effets.",
    "<b>Calibration.</b> Comparaison aux standards de sous-naines établis "
    "(LSR 1610-0040, 2MASS J1626+3925) et aux spectres de champ de la SpeX "
    "Prism Library ; ajustement de modèles d'atmosphères — Sonora (Marley "
    "et al. 2021) et, pour les basses métallicités, les grilles de "
    "Burgasser et al. (2025) calibrées sur les sous-naines — pour des "
    "[Fe/H] quantitatifs sur les 2-3 cibles en haute résolution. Les "
    "métaux affaiblis se lisent en outre directement dans les indices "
    "spectraux ci-dessus.",
    "<b>Retombée catalogue.</b> Chaque sous-naine confirmée corrige son type "
    "photométrique et sa distance — le retour au classement du rapport "
    "d'analyse (§ 10.1) réajustera aussi les 18 candidates sous-naines "
    "repérées par extrapolation cinématique, qui partagent le même biais de "
    "couleur.",
    "<b>Crédit citoyen.</b> Comme pour le programme JWST, les découvreurs "
    "bénévoles listés dans le catalogue (colonne <i>decouvreurs_noms</i>) "
    "seront crédités dans les produits.",
])

# ---------------------------------------------------------------- 6
chapter(story, '6. Risques et garde-fous')
bullets(story, [
    "<b>Astrométrie à la limite.</b> G 19-21 : si les spectres sortent "
    "« champ normal », l'astrométrie Gaia est mise en cause et Gaia DR4 "
    "tranchera ; aucune des deux issues ne déprécie l'observation.",
    "<b>Airmass au Sud.</b> Recalcul par site (26ᵉ tour) : J011705 "
    "(dec −48,5°) culmine à 66,1° depuis Paranal (airmass 1,09) et à "
    "70,5° depuis Las Campanas (1,06) — la meilleure cible australe du "
    "spectre test est hautement observable depuis les deux sites ; seule "
    "J192528 (−88,7°) culmine bas : 25,9° (2,29) depuis Paranal, 30,3° "
    "(1,98) depuis Las Campanas : faisable en bandes J/H avec calibration "
    "tellurique soignée, à planifier loin de la Lune et en fin de nuit "
    "méridionale.",
    "<b>Éphémérides.</b> Mouvements propres jusqu'à 264 mas/an : en un "
    "semestre, la dérive (~0,13\") décale d'un tiers une fente de 0,3\" — les "
    "pointages doivent utiliser les positions prédites fournies (3 époques) ; "
    "une acquisition hors éphéméride perd une part significative du flux.",
    "<b>Duplication.</b> Écran MAST exécuté (déc. 2026) : 0 observation JWST "
    "pointée, 0 produit Spitzer pointé sur ces positions ; HST n'a jamais "
    "visé ces objets invisibles en optique. Aucun conflit archivale.",
])

# ---------------------------------------------------------------- Références
chapter(story, 'Références')
refs = [
    "Schneider, A. C., et al. (dont The Backyard Worlds: Planet 9 "
    "Collaboration), 2026, « Three Thousand Motion-Confirmed L and T Dwarf "
    "Candidates from the Backyard Worlds: Planet 9 Citizen Science Project », "
    "<i>Astronomical Journal</i> (accepté), arXiv:2604.01323 — catalogue "
    "source ; croisement Gaia DR4 et file « métallicité » (chapitres 10.4-10.5 "
    "du rapport d'analyse, tour 10).",
    "Gaia Collaboration, 2021, « Gaia Early Data Release 3 », <i>Astronomy "
    "and Astrophysics</i>, 649, A1 — astrométrie DR3 (parallaxes, mouvements "
    "propres, RUWE).",
    "Gaia Collaboration, 2026, « Gaia Data Release 4 (66 months) », ESA Gaia "
    "Archive, gea.esac.esa.int (publié le 2 décembre 2026) — recoupement du "
    "rapport (§ 10.4-10.5) : 120 parallaxes ≥ 3σ, 15 candidates chaudes ; "
    "74 % de drapeaux « unreliable astrometry ».",
    "Marley, M. S., Saumon, D., et al., 2021, « The Sonora Brown Dwarf "
    "Atmosphere and Evolution Models. I. Cloudless, Solar-metallicity, "
    "CEG-free Models for L, T and Y Dwarfs », <i>Astrophysical Journal</i>, "
    "920, 85 — modèles d'atmosphères (correction du 7ᵉ tour : la référence "
    "« Saumon & Marley 2008, Cool Subdwarfs as Metal-poor Atmospheres, ApJ "
    "685 » des versions précédentes n'existe pas ; le vrai Saumon & Marley "
    "2008 — « The Evolution of L and T Dwarfs in Color-Magnitude Diagrams », "
    "<i>ApJ</i>, 689, 1327 — porte sur les diagrammes couleur-magnitude).",
    "Burgasser, A. J., Schneider, A. C., Meisner, A. M., Caselden, D., et al., "
    "2025, « New Cold Subdwarf Discoveries from Backyard Worlds and a "
    "Metallicity Classification System for T Subdwarfs », <i>Astrophysical "
    "Journal</i>, 982, 79, DOI 10.3847/1538-4357/adb39f, arXiv:2411.01378 — "
    "31 sous-naines T confirmées (dont 3 très pauvres en métaux) et système "
    "de classification de métallicité : ce plan sol s'y positionne "
    "explicitement (nos 7 candidates restent à confirmer ; leurs cibles "
    "sont déjà spectroscopées).",
    "McLean, I. S., et al., 1998, « Design and development of NIRSPEC: a "
    "near-infrared echelle spectrograph for the Keck II telescope », "
    "<i>SPIE</i>, 3354 — NIRSPEC/Keck II (prisme R ≈ 2 500 ; échelle "
    "R ≈ 25 000).",
    "Tokunaga, A. T., et al., 1998, « Infrared camera and spectrograph for "
    "the Subaru Telescope », <i>SPIE</i>, 3354 — IRCS/Subaru.",
    "Simcoe, R. A., et al., 2013, « FIRE: a near-infrared cross-dispersed "
    "echelle spectrograph for the Magellan telescopes », <i>Publications of "
    "the Astronomical Society of the Pacific</i>, 125 — FIRE/Magellan.",
    "Vernet, J., et al., 2011, « X-shooter, the new wide-band intermediate "
    "resolution spectrograph at the ESO VLT », <i>Astronomy and "
    "Astrophysics</i>, 536, A105.",
    "Gemini Observatory, 2026, appels d'offres semestriels (2026A/2026B, "
    "gemini.edu) — schéma de calendrier transposé à 2027B/2028A ; "
    "documentation instrument GNIRS (0,8-5,4 µm, R ≈ 1 200-18 000).",
]
for r in refs:
    story.append(Paragraph(r.replace(' — ', '\u00A0— '), S['ref']))

# ---------------------------------------------------------------- build
doc = SimpleDocTemplate(
    OUT_BODY, pagesize=A4,
    leftMargin=MARGIN, rightMargin=MARGIN,
    topMargin=MARGIN + 0.35 * cm, bottomMargin=MARGIN,
    title="Plan de suivi au sol — file métallicité (7 candidates)",
    author='Alexis Lopez (analyse assistée Z.ai)', creator='Z.ai',
    subject="Spectroscopie GNIRS/Keck/VLT des 7 candidates à v_tan > 100 km/s")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK corps :', OUT_BODY)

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
    '/Title': "Plan de suivi au sol — file métallicité (7 candidates)",
    '/Author': 'Alexis Lopez (analyse assistée Z.ai)', '/Creator': 'Z.ai',
    '/Subject': "Spectroscopie au sol des 7 candidates Backyard Worlds à "
                "v_tan Gaia > 100 km/s (GNIRS, Keck, Magellan, VLT)",
})
with open(OUT, 'wb') as f:
    writer.write(f)
r = PdfReader(OUT)
print('OK :', OUT, '|', len(r.pages), 'pages')
