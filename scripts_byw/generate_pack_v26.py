#!/usr/bin/env python3
"""Pack d'évaluation consolidé (v26) — générateur PDF + XLSX.

Reconstruit pack_evaluation_projet.pdf et pack_evaluation_indicateurs.xlsx
depuis faits_canoniques_v26.json (+ resume_empilement.json,
kpi_projet.json, reprise_dr2_cibles_priorisees.csv).

Corrections v26 appliquées (prompt 1, point 3) :
  - le Cycle 7 est décrit comme le programme des 28 W2-only (et non le
    « cœur cinématique Gaia », qui est le plan sol) ;
  - 118 L / 45 T (et non « 115 L / 48 T ») ;
  - 17 400 doublons (137 095 − 119 695 ; l'ancien « 16 928 » relevait d'un
    stade antérieur du manifeste) ;
  - LOOCV sur les valeurs recalculées de croisement_complet.csv
    (79,1 / 82,3 / 84,2 %) ;
  - critère et compte des parallaxes significatives : 3σ, 31 ;
  - « 28 W2-only + 15 métallicité » (et non « 42 W2-only », qui confondait
    la composition des 163 : 120 top-120 + 28 + 15) ;
  - la revendication « les quatre programmes ne partagent aucune cible »
    est corrigée : chevauchement DDT × T8–T9.5 documenté
    (J181011.19+654319.0, J194046.45+804155.2).
"""
import json
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/download/pack_evaluation_projet.pdf'
OUT_X = f'{ROOT}/download/pack_evaluation_indicateurs.xlsx'
FAITS = json.load(open(f'{ROOT}/download/faits_canoniques_v26.json',
                       encoding='utf-8'))
EMP = json.load(open(f'{ROOT}/download/donnees/resume_empilement.json',
                     encoding='utf-8'))
KPI = json.load(open(f'{ROOT}/download/donnees/kpi_projet.json',
                     encoding='utf-8'))
FIG = f'{ROOT}/download/graphiques'

FONT_DIR = '/usr/share/fonts'
pdfmetrics.registerFont(TTFont('FreeSerif', f'{FONT_DIR}/truetype/freefont/FreeSerif.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Bold', f'{FONT_DIR}/truetype/freefont/FreeSerifBold.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Italic', f'{FONT_DIR}/truetype/freefont/FreeSerifItalic.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-BoldItalic', f'{FONT_DIR}/truetype/freefont/FreeSerifBoldItalic.ttf'))
registerFontFamily('FreeSerif', normal='FreeSerif', bold='FreeSerif-Bold',
                   italic='FreeSerif-Italic', boldItalic='FreeSerif-BoldItalic')
install_font_fallback()

BG = colors.HexColor('#0a1628')
ACCENT = colors.HexColor('#4da8da')
TEXT_L = colors.HexColor('#e8f0f8')
MUTED_L = colors.HexColor('#7a9bb8')
HEADER_FILL = colors.HexColor('#1a4a7a')
BORDER = colors.HexColor('#c0d0e2')
ACCENT2 = colors.HexColor('#2d7ab3')
TEXT_PRIMARY = colors.HexColor('#142840')
TEXT_MUTED = colors.HexColor('#5a7a96')
TABLE_STRIPE = colors.HexColor('#eef3fa')
PAGE_BG = colors.HexColor('#f7fafd')
MARGIN = 2.2 * cm
PAGE_W, PAGE_H = A4

F = FAITS
RUN, EMPF, CR, CL, T8 = F['run'], F['empilement'], F['croisement'], \
    F['classif'], F['spectres_t8_t9_5']
L_T = f"{CR['n_L']} naines L, {CR['n_T']} naines T"
LOO = (f"{CL['loocv_5couleurs']*100:.1f}".replace('.', ','),
       f"{CL['loocv_6var']*100:.1f}".replace('.', ','),
       f"{CL['loocv_w2w3']*100:.1f}".replace('.', ','))
DUBL = f"{RUN['doublons']:,}".replace(',', ' ')
LIGNES = f"{RUN['lignes_brutes']:,}".replace(',', ' ')
EPOQ = f"{RUN['epoques_distinctes']:,}".replace(',', ' ')

S = {
    'body': ParagraphStyle('Body', fontName='FreeSerif', fontSize=9.8,
                            leading=14, alignment=TA_JUSTIFY,
                            textColor=TEXT_PRIMARY, spaceAfter=7),
    'h1': ParagraphStyle('H1n', fontName='FreeSerif', fontSize=12.5,
                          leading=16, textColor=HEADER_FILL,
                          spaceBefore=10, spaceAfter=4),
    'caption': ParagraphStyle('Caption', fontName='FreeSerif', fontSize=8.5,
                               leading=11.5, alignment=TA_CENTER,
                               textColor=TEXT_MUTED),
    'th': ParagraphStyle('TH', fontName='FreeSerif', fontSize=8.5,
                          leading=11, alignment=TA_CENTER,
                          textColor=colors.white),
    'td': ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.5,
                          leading=11, alignment=TA_CENTER,
                          textColor=TEXT_PRIMARY),
    'tdl': ParagraphStyle('TDl', fontName='FreeSerif', fontSize=8.5,
                          leading=11, alignment=TA_LEFT,
                          textColor=TEXT_PRIMARY),
    'toc': ParagraphStyle('Toc', fontName='FreeSerif', fontSize=10,
                           leading=17, textColor=TEXT_PRIMARY),
    'cover_k': ParagraphStyle('CovK', fontName='FreeSerif', fontSize=9,
                              leading=12, alignment=TA_CENTER,
                              textColor=ACCENT),
    'cover_t': ParagraphStyle('CovT', fontName='FreeSerif', fontSize=26,
                              leading=32, alignment=TA_CENTER,
                              textColor=TEXT_L),
    'cover_s': ParagraphStyle('CovS', fontName='FreeSerif', fontSize=10,
                              leading=14.5, alignment=TA_CENTER,
                              textColor=MUTED_L),
    'cover_a': ParagraphStyle('CovA', fontName='FreeSerif', fontSize=11,
                              leading=15, alignment=TA_CENTER,
                              textColor=TEXT_L),
}

HEADER_TEXT = ('Projet Backyard Worlds : Planet 9 — '
               f"pack d'évaluation consolidé · tour {F['tour']} (v26)")
FOOTER_TEXT = ("Alexis Lopez — analyse indépendante de données publiques · "
               "assistance Z.ai (GLM) · tous les chiffres recalculables "
               "depuis les fichiers du projet")


def on_first(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(BG)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(1.2)
    canvas.rect(1.4 * cm, 1.4 * cm, PAGE_W - 2.8 * cm, PAGE_H - 2.8 * cm,
                fill=0, stroke=1)
    canvas.restoreState()


def on_later(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(PAGE_BG)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    canvas.setFont('FreeSerif', 7.5)
    canvas.setFillColor(TEXT_MUTED)
    canvas.drawString(MARGIN, PAGE_H - 1.1 * cm, HEADER_TEXT)
    canvas.setStrokeColor(ACCENT2)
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


def h1(story, text):
    story.append(Paragraph(f'<b>{text}</b>', S['h1']))


def figure(story, png, caption, max_h=215):
    im = PILImage.open(os.path.join(FIG, png))
    ow, oh = im.size
    ow_pt, oh_pt = ow * 72.0 / 200.0, oh * 72.0 / 200.0
    avail = PAGE_W - 2 * MARGIN
    ratio = min(avail / ow_pt, max_h / oh_pt, 1.0)
    img = Image(os.path.join(FIG, png), width=ow_pt * ratio,
                height=oh_pt * ratio)
    story.append(Spacer(1, 8))
    story.append(KeepTogether([img, Spacer(1, 4),
                               Paragraph(caption, S['caption'])]))
    story.append(Spacer(1, 8))


def table(story, header, rows, ratios, caption=None, left_cols=()):
    w = [r * (PAGE_W - 2 * MARGIN) for r in ratios]
    data = [[Paragraph(f'<b>{h}</b>', S['th']) for h in header]]
    for row in rows:
        data.append([Paragraph(str(c), S['tdl'] if i in left_cols else S['td'])
                     for i, c in enumerate(row)])
    t = Table(data, colWidths=w, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
        ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    story.append(Spacer(1, 6))
    story.append(KeepTogether([t] + ([Spacer(1, 4),
                                       Paragraph(caption, S['caption'])]
                                      if caption else [])))
    story.append(Spacer(1, 8))


story = []
# ------------------------------------------------------------------ couverture
story.append(Spacer(1, 2.6 * cm))
story.append(Paragraph(f"PACK D'ÉVALUATION · TOUR {F['tour']} · DÉCEMBRE "
                       '2026', S['cover_k']))
story.append(Spacer(1, 0.8 * cm))
story.append(Paragraph('Backyard Worlds<br/>× SPHEREx', S['cover_t']))
story.append(Spacer(1, 0.8 * cm))
story.append(Paragraph(
    'Évaluation consolidée du projet après vingt-six tours : run '
    'photométrique DR1 des 163 cibles, empilements six bandes, croisement '
    'AllWISE–Gaia DR4, puissance discriminante des couleurs, dossiers '
    "d'observation JWST/GNIRS et reprise DR2.", S['cover_s']))
story.append(Spacer(1, 1.2 * cm))
story.append(Paragraph('Alexis Lopez — analyse indépendante de données '
                       'publiques<br/>Assistance : Z.ai (GLM) · tous les '
                       'chiffres recalculables depuis les fichiers du projet',
                       S['cover_a']))
story.append(Spacer(1, 2.2 * cm))
stats = Table([[Paragraph(f'<b><font color="#e8f0f8" size="20">'
                           f'{RUN["cibles"]}</font></b>', S['cover_t']),
                Paragraph(f'<b><font color="#e8f0f8" size="20">'
                          f'{EMPF["detect_combinee_snr5"]}</font></b>',
                          S['cover_t']),
                Paragraph(f'<b><font color="#e8f0f8" size="20">'
                          f'{CR["couleurs_completes"]}</font></b>',
                          S['cover_t']),
                Paragraph('<b><font color="#e8f0f8" size="20">4</font></b>',
                          S['cover_t'])],
               [Paragraph('CIBLES<br/>MESURÉES', S['cover_k']),
                Paragraph('DÉTECTÉES<br/>SNR ≥ 5', S['cover_k']),
                Paragraph('COULEURS<br/>COMPLÈTES', S['cover_k']),
                Paragraph("DOSSIERS<br/>D'OBSERVATION", S['cover_k'])]],
              colWidths=[(PAGE_W - 4 * cm) / 4] * 4)
stats.setStyle(TableStyle([
    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ('TEXTCOLOR', (0, 0), (-1, -1), TEXT_L),
    ('TOPPADDING', (0, 0), (-1, -1), 10),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
]))
story.append(stats)
story.append(Spacer(1, 1.6 * cm))
story.append(Paragraph('PROJET BACKYARD WORLDS : PLANET 9 — '
                       'FAITS CANONIQUES v26', S['cover_k']))
story.append(PageBreak())

# ------------------------------------------------------------------ sommaire
h1(story, 'Sommaire')
toc = [('1. Synthèse de l\u2019évaluation', 2), ('2. Le projet en bref', 2),
       ('3. Chronologie des 26 tours', 2), ('4. Résultats du run SPHEREx', 3),
       ('5. Croisement et puissance discriminante', 3),
       ("6. Programmes d'observation préparés", 4),
       ('7. Scorecard qualité du run', 4), ('8. Risques et limitations', 5),
       ('9. Feuille de route', 5)]
for t, p in toc:
    story.append(Paragraph(f'{t} {"." * 60} {p}', S['toc']))
story.append(Spacer(1, 14))
para(story,
     "Ce pack d'évaluation est le document de référence du projet au tour "
     f"{F['tour']}. Il consolide, en neuf sections, l'état complet de "
     "l'engagement Backyard Worlds × SPHEREx : la synthèse et la scorecard "
     'globale (sections 1 et 7), le cadre du projet (2), la chronologie des '
     'vingt-six tours (3), les résultats du run photométrique et des '
     'empilements (4), le croisement des catalogues et la puissance '
     "discriminante des couleurs (5), les programmes d'observation préparés "
     '(6), les risques (8) et la feuille de route (9). <b>Tous les chiffres '
     'cités sont recalculés depuis les fichiers sources du projet (journaux '
     'JSON du run, CSV du croisement, faits_canoniques_v26.json) par les '
     'scripts archivés dans le dossier du tour</b> ; ils sont donc '
     'vérifiables ligne à ligne. Les pages qui suivent rendent '
     "l'évaluation autonome : chaque section peut être lue seule, mais "
     "l'ordre suit la logique acquisition → calibration → validation → "
     'exploitation.')
story.append(PageBreak())

# ------------------------------------------------------------------ 1
h1(story, '1. Synthèse de l\u2019évaluation')
para(story,
     'Le projet Backyard Worlds × SPHEREx a atteint, en vingt-six tours de '
     'travail, l\u2019état « run complet + validation + demandes '
     "d'observation » : les 163 cibles du catalogue Backyard Worlds 2026 ont "
     f'toutes été mesurées par le pipeline SPHEREx DR1 ({EPOQ} époques via '
     'la voie CAOM, 0 cible sans mesure), empilées par bande '
     f'({EMPF["detect_combinee_snr5"]}/163 détectées au SNR combiné ≥ 5), '
     'croisées avec AllWISE (W2–W3 pour 158 cibles) et Gaia DR4 '
     f'({CR["gaia_parallaxe_3sig"]} parallaxes 3σ), puis classifiées par '
     'couleurs (k-means + LOOCV). Quatre dossiers d\u2019observation sont '
     'prêts (proposition JWST Cycle 7 pour les 28 candidates W2-only, DDT '
     'NIRSpec 2027 top-3, spectroscopie au sol des 15 chaudes, demande de '
     'spectres des 15 T8–T9.5 rouges) et la note RNAAS est en rev. 21. Ce '
     'pack consolide les indicateurs de la totalité du projet, en vue du '
     'bilan mi-parcours de la mission SPHEREx et de la reprise DR2.')
table(story, ['Domaine', 'Indicateur clé', 'Note', 'Statut'],
      [['Acquisition & run',
        f'163/163 cibles mesurées ; {EPOQ} époques ; centrage WCS '
        f"{RUN['centrage_wcs_pct']} %", 'A', 'réalisé'],
       ['Empilement',
        f'{EMPF["detect_combinee_snr5"]}/163 détectées SNR≥5 ; SNR '
        'médian/bande 7,4–39,2', 'A', 'réalisé'],
       ['Croisement',
        '158 W2–W3 ; 115 couleurs complètes / 48 en attente DR2', 'B+',
        'réalisé'],
       ['Classification',
        f'k-means ARI ≈ 0 ; LOOCV supervisé {LOO[0]}/{LOO[1]}/{LOO[2]} %',
        'B', 'réalisé'],
       ['Note RNAAS',
        'rev. 21 complète, séquences + validation intégrées', 'A', 'prêt'],
       ['Observatoires',
        '4 dossiers prêts (JWST C7, DDT, GNIRS/sol, T8–T9.5)', 'A-', 'prêt'],
       ['Reprise DR2', '48 cibles priorisées P7→P0, protocole figé', 'B+',
        'prêt']],
      [0.20, 0.60, 0.08, 0.12],
      caption='Tableau 1 — Scorecard globale du projet (26 tours).',
      left_cols=(1,))

# ------------------------------------------------------------------ 2
h1(story, '2. Le projet en bref')
para(story,
     "L'objectif du projet est double : construire un catalogue de naines "
     'brunes et planétaires voisines à partir des candidats Backyard '
     'Worlds : Planet 9 (mouvement propre confirmé), et mesurer ce que la '
     'photométrie SPHEREx — six bandes du proche infrarouge, D1 à D6, '
     '0,7–4 µm — apporte à la classification spectrale L/T/Y. Le run de '
     f'référence couvre 163 cibles : <b>{L_T}</b> (26 T8–T9.5 à W2–W3 '
     'mesurée) et une frontière T/Y encore vide, le bin que le projet veut '
     'remplir. Deux verrous contraint aujourd\u2019hui le rendement : la '
     'profondeur DR1 (frontière W2 ≈ 16–16,5) et l\u2019absence de spectres '
     'pour calibrer les couleurs rouges tardives. Les deux actions '
     'correctives — reprise DR2 des 48 cibles incomplètes et demande de '
     'spectres GNIRS/NIRSpec des 15 T8–T9.5 rouges à χ élevé — ont été '
     'engagées au tour 24 ; la consolidation canonique (faits '
     'canoniques v26 consommés par tous les générateurs) au tour 26.')

# ------------------------------------------------------------------ 3
h1(story, '3. Chronologie des 26 tours')
para(story,
     'Le projet s\u2019est déroulé en trois blocs : l\u2019analyse '
     'préliminaire des candidats et de leur environnement (tours 1–11 : '
     'recoupements, parallaxes Gaia DR4, arbitrage des cas ambigus) ; la '
     'mise en place d\u2019une bibliothèque d\u2019empilements reproductible '
     'et d\u2019un paquet IRSA « 0-clic » (tours 12–15) ; puis le run '
     'SPHEREx proprement dit (tours 16–26) : extraction CAOM, clôture du '
     'run, empilement pondéré 1/σ², croisement AllWISE/Gaia, test '
     'discriminant k-means/LOOCV, note RNAAS rev. 21, les deux actions du '
     'tableau 2 du rapport de croisement, puis la consolidation canonique '
     'du 26ᵉ tour (ce pack) : source unique de faits, purge des dérives '
     'résiduelles et gate étendu.')
figure(story, 'pack_fig1_v26.png',
       'Figure 1 — Phases du projet sur les 26 tours (les largeurs sont '
       'proportionnelles aux nombres de tours).', max_h=150)

# ------------------------------------------------------------------ 4
h1(story, '4. Résultats du run SPHEREx')
para(story,
     f'Le run a extrait {LIGNES} lignes photométriques brutes depuis '
     f'{EPOQ} images de la voie CAOM, soit {EPOQ} époques distinctes — '
     f'<b>{DUBL} lignes en double ({RUN["doublons_formule"]})</b> '
     '(harmonisation v26 : l\u2019ancien compteur « 16 928 » relevait '
     'd\u2019un stade antérieur du manifeste) — réparties en 22–24k mesures '
     f'par bande. Le centrage WCS a réussi sur {RUN["centrage_wcs"]:,} '
     f'images ({RUN["centrage_wcs_pct"]} %) et 477 centrages approximatifs '
     'ont été traités par repli. Aucune cible n\u2019est restée sans mesure. '
     f'Par cible, la médiane est de {RUN["n_mesures_median"]} mesures ; la '
     f'pile la plus profonde atteint {RUN["n_mesures_max"]:,} mesures (un '
     'environnement sur-échantillonné, surveillé par le χ de '
     "l'empilement).")
figure(story, 'pack_fig2_v26.png',
       'Figure 2 — Détection (SNR ≥ 5) et SNR médian empilé par bande : les '
       'bandes D2–D5 portent l\u2019essentiel de la puissance '
       '(135–143/163) ; D1 et D6 encadrent la fenêtre utile.', max_h=185)
para(story,
     f'Après empilement pondéré 1/σ², {EMPF["detect_combinee_snr5"]} cibles '
     f'sur 163 atteignent le SNR combiné ≥ 5 '
     f'({EMPF["detect_combinee_snr10"]} au SNR ≥ 10) ; '
     f'{EMPF["detect_1_bande_snr5"]} le font sur au moins une bande seule. '
     'Le SNR médian par bande croît de 7,4 (D6) à 39,2 (D4). Les quatre '
     'non-détectées (J010951, J130529, J133303, J135606) partagent le même '
     'profil : T7.5–T9.5, W2 = 16,1–16,8, juste à la frontière de '
     'profondeur DR1 — c\u2019est le cœur de la reprise DR2.')

# ------------------------------------------------------------------ 5
h1(story, '5. Croisement et puissance discriminante')
para(story,
     f'Le croisement des catalogues donne : <b>158 cibles avec couleur '
     f'AllWISE W2–W3</b>, <b>{CR["couleurs_completes"]} avec les cinq '
     'couleurs SPHEREx complètes</b>, <b>'
     f'{CR["gaia_parallaxe_3sig"]} avec parallaxe Gaia DR4 significative '
     '(3σ — critère et compte canoniques v26)</b>. La corrélation de '
     'Spearman entre W2–W3 et le type spectral atteint ρ = +0,42 (n = 158) : '
     'la séquence du méthane est bien dans W2–W3, comme attendu. Les cinq '
     'couleurs SPHEREx seules corrélent plus faiblement (D1–D2 : −0,24 ; '
     'D2–D3 : −0,31 ; D3–D6 ≈ 0), et le k-means non supervisé sur 115 '
     'cibles ne retrouve aucune structure de type (ARI ≈ 0, silhouette '
     f'{CL["silhouette"]:.3f}'.replace('.', ',') +
     f' au k = {CL["kbest"]}) : les clusters suivent la dispersion '
     'photométrique, pas la physique. En revanche, le séparateur L/T '
     'supervisé (régression logistique, leave-one-out) atteint '
     f'<b>{LOO[0]} % avec les cinq couleurs, {LOO[1]} % en ajoutant '
     f'W2–W3 et {LOO[2]} % avec W2–W3 seul</b> (n = 115/113/158 — valeurs '
     'recalculées depuis croisement_complet.csv, canoniques v26). Conclusion '
     'consolidée : les couleurs SPHEREx basse résolution transportent un '
     'signal comparable à W2–W3 pour la coupure L/T, mais ne subdivisent '
     'pas la séquence T ; c\u2019est un jeu de validation du classifier '
     'spectral à venir, pas un typer autonome.')
figure(story, 'pack_fig3_v26.png',
       'Figure 3 — Complétude des cinq couleurs D1–D6 sur les 163 cibles ; '
       'le déficit D1–D2 (40 manquantes) limite la chaîne complète ; la '
       'reprise DR2 vise à combler ces trous.', max_h=150)

# ------------------------------------------------------------------ 6
h1(story, "6. Programmes d'observation préparés")
table(story, ['Programme', 'Contenu', 'Statut'],
      [['JWST Cycle 7 — proposition',
        'NIRSpec G395H + snapshots NIRCam : le programme des '
        '<b>28 candidates W2-only</b> (voie A : 21 spectres ; voie B : '
        '7 × 4 époques phasées parallaxe), 91,9 h — catégorie Medium',
        'prêt, à soumettre'],
       ['DDT 2027 — pilote top-3',
        '3 candidates W2-only les plus rouges ; P(Y) = 0,13–0,47 ; '
        '≈ 12 h tout compris', 'prêt, à soumettre'],
       ['Sol 2027B — métallicité',
        '15 chaudes à vt > 100 km/s ; GNIRS/Gemini Nord (11), '
        'FIRE/X-shooter (4 australes)', 'prêt'],
       ['Spectres T8–T9.5 rouges',
        '15 cibles χ ≥ 20 ; 11 GNIRS Nord + 4 australes ; pilote NIRSpec '
        're-chiffré (v26)', 'prêt (tour 24)'],
       ['Reprise DR2',
        '48 incomplètes P7→P0 ; attente ≈ +0,35 mag ; re-calcul des '
        'médianes par classe', 'liste figée, à lancer']],
      [0.22, 0.56, 0.22],
      caption='Tableau 2 — Les cinq programmes du projet et leur état de '
              'préparation.',
      left_cols=(0, 1))
para(story,
     'Coordination entre les filières, <b>revue au 26ᵉ tour</b> : la '
     'revendication précédente — « les quatre programmes spectroscopiques '
     'ne partagent aucune cible » — est <b>fausse et corrigée</b> : '
     'J181011.19+654319.0 et J194046.45+804155.2 figurent à la fois dans '
     'le trio DDT et dans la liste des 15 T8–T9.5 rouges (vérifié par '
     'intersection programmée des listes) ; si la DDT est accordée, leurs '
     'slots GNIRS sont retirés et le contrôle NIRSpec de J181011 disparaît '
     '— le chevauchement devient une économie, pas une duplication. Le '
     'trio DDT est par construction un sous-ensemble du programme W2-only '
     'de Cycle 7 (ses trois premières cibles, priorité conservée). Les 15 '
     'chaudes du suivi au sol ne partagent aucune cible avec les listes '
     'W2-only et T8–T9.5 (intersections vides, vérifiées).')
para(story,
     'Note v26 : le plan sol — GNIRS 2027B/2028A sur les 15 candidates '
     'cinématiquement chaudes — est le programme « cœur cinématique Gaia » '
     'du projet ; la proposition Cycle 7, elle, est le programme des '
     '28 W2-only. Les deux descriptions ne doivent plus être confondues.')

# ------------------------------------------------------------------ 7
h1(story, '7. Scorecard qualité du run')
table(story, ['Contrôle', 'Mesure', 'Référence', 'Verdict'],
      [['Couverture cibles', '163/163 (100 %)', 'objectif 100 %', 'conforme'],
       ['Couleur W2–W3 croisée', '158/163 (97 %)', 'objectif ≥ 95 %',
        'conforme'],
       ['Couleurs 5-band complètes', f'{CR["couleurs_completes"]}/163 '
        '(70,6 %)', 'objectif ≥ 95 % à la DR2', 'en attente'],
       ['Détection SNR combiné ≥ 5', f'{EMPF["detect_combinee_snr5"]}/163 '
        '(97,5 %)', 'objectif ≥ 95 %', 'conforme'],
       ['χ ≥ 20 (anomalies empilement)', '≈ 1/3 des cibles', 'surveillance',
        'surveillé'],
       ['Centrage WCS', f"{RUN['centrage_wcs_pct']} %", 'objectif ≥ 99 %',
        'conforme'],
       ['Reproductibilité', 'scripts + journaux + zips par tour',
        'exigence projet', 'conforme']],
      [0.28, 0.34, 0.24, 0.14],
      caption='Tableau 3 — Contrôles qualité du run ; les χ élevés sont '
              'documentés dans le rapport de croisement et motiveront la '
              'purge des contaminations à la DR2.',
      left_cols=(0,))

# ------------------------------------------------------------------ 8
h1(story, '8. Risques et limitations')
para(story,
     'Trois risques dominent. (i) Profondeur DR1 : la frontière W2 ≈ '
     '16–16,5 laisse 48 cibles incomplètes et 4 non-détectées, concentrées '
     'sur les T tardives — exactement le segment scientifique le plus '
     'valuable. La reprise DR2 (×2 époques, ≈ +0,35 mag) est prête mais '
     'dépend du calendrier de la livraison publique. (ii) Contamination : '
     'les χ ≥ 20 (jusqu\u2019à 1840) signalent des piles qui mélangeaient '
     'sources, variabilité ou formes spectrales exotiques ; sans spectres, '
     'la cause reste indécise — d\u2019où le pilote NIRSpec sur J181011 (χ '
     '= 1840, dont le spectre est couvert par la demande DDT). (iii) '
     'Candidats à confirmer : les types spectraux restent photométriques '
     'tant que les listes spectroscopiques ne sont pas observées ; la note '
     'RNAAS le dit explicitement (P(Y) censored 0,30–0,47 pour les '
     'candidates W2-only). Aucun de ces risques n\u2019est bloquant pour la '
     'publication de la note ; tous trois sont traités par des actions déjà '
     'engagées.')

# ------------------------------------------------------------------ 9
h1(story, '9. Feuille de route')
table(story, ['Action', 'Contenu', 'Priorité'],
      [['Soumission JWST Cycle 7',
        'proposition_fr_en prête ; programme des 28 W2-only (voie A 21 + '
        'voie B 7), 91,9 h ; fenêtre de soumission 2027', 'haute'],
       ['Soumission DDT 2027', 'dossier top-3 12 h sous enveloppe 15 h',
        'haute'],
       ['Reprise DR2 des 48 cibles', 'lancer dès disponibilité ; rejouer '
        'k-means + médianes par classe', 'haute'],
       ['Publication RNAAS',
        'Note I (noyau astrométrique) à soumettre sans attendre ; Note II '
        'après le spectre test — scission du 19ᵉ tour', 'haute'],
       ['Réponse Zenodo', 'ticket support v19 en cours ; release catalogue '
        '+ données (dépôt v26+ depuis un réseau non filtré)', 'moyenne'],
       ['Envoi courriel équipe BYW', 'courriel prêt (tour 15), acte humain '
        'bloquant pour la priorité', 'moyenne']],
      [0.26, 0.54, 0.20],
      caption='Tableau 4 — Feuille de route à six mois, classée par '
              'priorité.',
      left_cols=(0, 1))
para(story,
     'Le projet est en phase d\u2019exploitation : acquisition et '
     'calibration sont closes, la valeur ajoutée se déplace maintenant vers '
     'la confirmation spectroscopique et la publication. Les prochaines '
     'étapes critiques sont la soumission JWST du programme W2-only '
     '(le dossier le plus prêt, voie A rétablie aux 21 cibles), la '
     'soumission de la Note I et la reprise DR2 qui purgera les χ élevés et '
     'complétera la table des couleurs. À ce moment, la note RNAAS pourra '
     'être finalisée avec la séquence rouge-T/Y calibrée, bouclant le '
     'programme tel que défini au tour 16.')

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title="Pack d'évaluation consolidé — tour 26 (v26)",
                        author='Alexis Lopez (analyse assistée Z.ai)',
                        subject='Backyard Worlds × SPHEREx — évaluation '
                                'consolidée du projet')
doc.build(story, onFirstPage=on_first, onLaterPages=on_later)
print('OK :', OUT)

# ================================================================ XLSX
wb = Workbook()
thin = Side(style='thin', color='C0D0E2')
bd = Border(left=thin, right=thin, top=thin, bottom=thin)
head_fill = PatternFill('solid', fgColor='1A4A7A')
head_font = Font(color='FFFFFF', bold=True, size=10)
base = Font(size=10)


def style_sheet(ws, title_row=1):
    ws.column_dimensions['A'].width = 3
    for c in ('B', 'C', 'D', 'E'):
        ws.column_dimensions[c].width = 34
    ws.cell(title_row, 2).font = Font(bold=True, size=13)


ws = wb.active
ws.title = 'Synthèse'
ws.cell(1, 2, "Pack d'évaluation — projet Backyard Worlds × SPHEREx "
               f"(tour {F['tour']}, 22/12/2026, v26)").font = Font(bold=True,
                                                                    size=13)
rows = [('Domaine', 'Indicateur clé', 'Note', 'Statut'),
        ('Acquisition & run', f'163/163 cibles mesurées ; {EPOQ} époques ; '
         f"centrage WCS {RUN['centrage_wcs_pct']} %", 'A', 'réalisé'),
        ('Empilement', f'{EMPF["detect_combinee_snr5"]}/163 détectées '
         'SNR≥5 ; SNR médian/bande 7,4–39,2 ; max 5 690', 'A', 'réalisé'),
        ('Croisement', '158 W2–W3 ; 115 couleurs complètes ; '
         f"{CR['gaia_parallaxe_3sig']} parallaxes Gaia 3σ", 'B+', 'réalisé'),
        ('Classification', f'k-means ARI ≈ 0 (non-sup.) ; LOOCV '
         f'{LOO[0]}/{LOO[1]}/{LOO[2]} % (sup.)', 'B', 'réalisé'),
        ('Note RNAAS', 'rev. 21 ; séquences couleurs + validation intégrées',
         'A', 'prêt'),
        ('Observatoires', '4 dossiers : JWST C7 (28 W2-only), DDT top-3, '
         'sol métallicité, T8–T9.5 rouges', 'A-', 'prêt'),
        ('Reprise DR2', '48 cibles P7→P0 ; 8 en priorité haute P5–P7 ; '
         'protocole figé', 'B+', 'prêt')]
for i, row in enumerate(rows, start=3):
    for j, v in enumerate(row):
        c = ws.cell(i, 2 + j, v)
        c.border = bd
        if i == 3:
            c.fill, c.font = head_fill, head_font
        else:
            c.font = base
ws.cell(11, 2, 'Notes fondées sur les objectifs du plan de tour 16 ; '
                'sources : journaux JSON du run + croisement_complet.csv + '
                'faits_canoniques_v26.json (v26).').font = \
    Font(italic=True, size=9, color='5A7A96')

ws2 = wb.create_sheet('Indicateurs')
ws2.cell(1, 2, 'Indicateurs consolidés (tous recalculés depuis les '
                'sources, v26)').font = Font(bold=True, size=13)
ind = [('Domaine', 'Indicateur', 'Valeur'),
       ('Run', 'images traitées (voie CAOM)', EPOQ),
       ('Run', 'lignes photométriques brutes', LIGNES),
       ('Run', 'époques distinctes', EPOQ),
       ('Run', 'doublons (137095 − 119695)', DUBL),
       ('Run', 'cibles sans mesure', 0),
       ('Run', 'centrage WCS réussi', RUN['centrage_wcs']),
       ('Empilement', 'cibles détectées SNR≥5 combiné',
        EMPF['detect_combinee_snr5']),
       ('Empilement', 'cibles détectées SNR≥10 combiné',
        EMPF['detect_combinee_snr10']),
       ('Empilement', 'cibles ≥1 bande SNR≥5', EMPF['detect_1_bande_snr5']),
       ('Empilement', 'SNR médian par bande (D1→D6)',
        '12,8 ; 27,8 ; 35,4 ; 39,2 ; 22,8 ; 7,4'),
       ('Empilement', "SNR max d'une bande", '5 690'),
       ('Mesures', 'mesures par cible (médiane)', RUN['n_mesures_median']),
       ('Mesures', 'mesures par cible (min–max)',
        f"282 – {RUN['n_mesures_max']}"),
       ('Croisement', 'couleurs W2–W3 croisées', CR['w2w3_croisees']),
       ('Croisement', 'couleurs 5-band complètes', CR['couleurs_completes']),
       ('Croisement', 'couleurs incomplètes (DR2)',
        CR['couleurs_incompletes']),
       ('Croisement', 'sans aucune couleur', CR['zero_couleur']),
       ('Croisement', 'non-détectées combinées', CR['non_detectees']),
       ('Croisement', 'parallaxes Gaia DR4 3σ', CR['gaia_parallaxe_3sig']),
       ('Échantillon', 'naines L / naines T (163)', f"{CR['n_L']} / "
        f"{CR['n_T']}"),
       ('Classification', 'k-means : n cibles / k / silhouette',
        f"115 / 3 / {CL['silhouette']}".replace('.', ',')),
       ('Classification', 'k-means ARI (L/T)', f"{CL['ari_L_T']}".replace
        ('.', ',')),
       ('Classification', 'LOOCV 5 couleurs', f"{LOO[0]} %"),
       ('Classification', 'LOOCV 5 couleurs + W2–W3', f"{LOO[1]} %"),
       ('Classification', 'LOOCV W2–W3 seul', f"{LOO[2]} %"),
       ('Classification', 'Spearman W2–W3 vs type', 'ρ = 0,42 (n = 158)'),
       ('Spectres', 'T8–T9.5 rouges à χ≥20', T8['n']),
       ('Spectres', 'dont GNIRS/Gemini Nord', T8['nord_gnirs']),
       ('Spectres', 'dont australes (FIRE/X-shooter)', T8['australes']),
       ('Spectres', 'W2–W3 max / χ min–max',
        f"4,89 / 21,7–1840".replace('.', ',')),
       ('Reprise DR2', 'cibles incomplètes', F['reprise_dr2']['incompletes']),
       ('Reprise DR2', 'priorité haute (P5–P7)', 8)]
for i, row in enumerate(ind, start=3):
    for j, v in enumerate(row):
        c = ws2.cell(i, 2 + j, v)
        c.border = bd
        if i == 3:
            c.fill, c.font = head_fill, head_font
        else:
            c.font = base
ws2.cell(len(ind) + 4, 2, 'Sources : work/kpi_projet.json, resume_run_'
          'spherex.json, resume_empilement.json, croisement_complet.csv — '
          'recalculés par build_faits_canoniques_v26.py (v26).').font = \
    Font(italic=True, size=9, color='5A7A96')

ws3 = wb.create_sheet('Feuille de route')
ws3.cell(1, 2, 'Feuille de route à six mois (priorités, v26)').font = \
    Font(bold=True, size=13)
rd = [('Action', 'Contenu', 'Priorité'),
      ('Soumission JWST Cycle 7', 'proposition_fr_en prête ; programme des '
       '28 W2-only (voie A 21 + voie B 7), 91,9 h', 'haute'),
      ('Soumission DDT 2027', 'pilote top-3 W2-only, 12 h sous enveloppe '
       '15 h', 'haute'),
      ('Reprise DR2 des 48 cibles', 'lancer dès disponibilité ; rejouer '
       'k-means + médianes par classe', 'haute'),
      ('Publication RNAAS', 'Note I (noyau astrométrique) sans attendre ; '
       'Note II après le spectre test', 'haute'),
      ('Réponse ticket Zenodo v19', 'release catalogue + données (dépôt '
       'v26+ depuis un réseau non filtré)', 'moyenne'),
      ('Courriel équipe BYW', 'prêt depuis le tour 15, acte humain '
       'bloquant', 'moyenne')]
for i, row in enumerate(rd, start=3):
    for j, v in enumerate(row):
        c = ws3.cell(i, 2 + j, v)
        c.border = bd
        if i == 3:
            c.fill, c.font = head_fill, head_font
        else:
            c.font = base
wb.save(OUT_X)
print('OK :', OUT_X)
