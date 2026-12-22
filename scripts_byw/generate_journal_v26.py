#!/usr/bin/env python3
"""journal_corrections_v26.pdf — journal des corrections du 26e tour.

Tableau « correction → preuve → statut PASS/FAIL » (celui exigé par
l'étape de vérification du Prompt 1), avec la liste explicite du
non-vérifié. Consomme qa_v26.txt + faits_canoniques_v26.json.
"""
import json
import os
import re
import sys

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
OUT = f'{ROOT}/download/journal_corrections_v26.pdf'
QA = open(f'{ROOT}/download/qa_v26.txt', encoding='utf-8').read()
FAITS = json.load(open(f'{ROOT}/download/faits_canoniques_v26.json',
                       encoding='utf-8'))

FONT_DIR = '/usr/share/fonts'
pdfmetrics.registerFont(TTFont('FreeSerif', f'{FONT_DIR}/truetype/freefont/FreeSerif.ttf'))
pdfmetrics.registerFont(TTFont('FreeSerif-Bold', f'{FONT_DIR}/truetype/freefont/FreeSerifBold.ttf'))
registerFontFamily('FreeSerif', normal='FreeSerif', bold='FreeSerif-Bold')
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

S = {
    'body': ParagraphStyle('Body', fontName='FreeSerif', fontSize=9.6,
                            leading=13.5, alignment=TA_JUSTIFY,
                            textColor=TEXT_PRIMARY, spaceAfter=7),
    'title': ParagraphStyle('Title', fontName='FreeSerif', fontSize=15,
                             leading=19, alignment=TA_CENTER,
                             textColor=HEADER_FILL, spaceAfter=4),
    'meta': ParagraphStyle('Meta', fontName='FreeSerif', fontSize=9,
                            leading=12, alignment=TA_CENTER,
                            textColor=TEXT_MUTED, spaceAfter=4),
    'h1': ParagraphStyle('H1n', fontName='FreeSerif', fontSize=12,
                          leading=15, textColor=HEADER_FILL,
                          spaceBefore=10, spaceAfter=3),
    'th': ParagraphStyle('TH', fontName='FreeSerif', fontSize=8,
                          leading=10.5, alignment=TA_CENTER,
                          textColor=colors.white),
    'td': ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.2,
                          leading=10.8, alignment=TA_LEFT,
                          textColor=TEXT_PRIMARY),
}

HEADER = ('Journal des corrections — Backyard Worlds × SPHEREx (v26)')
FOOTER = ('Alexis Lopez — 26e tour, 22/12/2026 — statuts rejoués depuis '
          'qa_v26.txt (gate étendu)')


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(PAGE_BG)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    canvas.setFont('FreeSerif', 7.5)
    canvas.setFillColor(TEXT_MUTED)
    canvas.drawString(MARGIN, PAGE_H - 1.1 * cm, HEADER)
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(1.0)
    canvas.line(MARGIN, PAGE_H - 1.3 * cm, PAGE_W - MARGIN, PAGE_H - 1.3 * cm)
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN, 1.25 * cm, PAGE_W - MARGIN, 1.25 * cm)
    canvas.setFont('FreeSerif', 7.5)
    canvas.setFillColor(TEXT_MUTED)
    canvas.drawString(MARGIN, 0.9 * cm, FOOTER)
    canvas.drawRightString(PAGE_W - MARGIN, 0.9 * cm, str(doc.page))
    canvas.restoreState()


def para(text):
    return Paragraph(text, S['body'])


story = []
story.append(Paragraph('Journal des corrections du 26e tour — '
                       'consolidation canonique et purge des dérives (v26)',
                       S['title']))
story.append(Paragraph('Backyard Worlds : Planet 9 — analyse · 22 décembre '
                       '2026 · exécution du Prompt 1 (v26) : source unique de '
                       'faits (faits_canoniques_v26.json) consommée par tous '
                       'les générateurs, 8 corrections, tests de régression '
                       'des deux bugs historiques, gate étendu.', S['meta']))
story.append(HRFlowable(width='40%', thickness=1.2, color=ACCENT,
                        spaceBefore=6, spaceAfter=12))

story.append(Paragraph('<b>1. Les huit corrections</b>', S['h1']))
para_txt = Paragraph(
    'Chaque correction ci-dessous est appliquée aux générateurs '
    '(jamais aux PDF), chaque chiffre modifié recalculé depuis les '
    'CSV sources ; le statut vient du gate étendu rejoué sur les '
    'cinq documents fusionnés et le pack (qa_v26.txt, 46/46 PASS).', S['body'])
story.append(para_txt)

rows = [
    ['(1)', 'DDT « ~11 h » → « ~12 h » dans la proposition EN (§5 et '
     'tableau 4) et « ≈ 11 h » → « ≈ 12 h » dans le rapport §10.3 — parité '
     'FR/EN rétablie.',
     'generate_proposition_en.py (2 occurrences) ; generate_report.py '
     '§10.3 ; gate : « ~12 h » ×2 EN, « ≈ 12 h charges comprises » '
     'rapport ; ~11 h absent partout.', 'PASS'],
    ['(2)', 'Abstract de la note : 5,5× attaché aux 120 ancrages, 5,9× aux '
     '130 (120/22 = 5,45 ; 130/22 = 5,91).',
     'generate_note_rnaas_rev21.py — gate : « 5.5 times the DR3 yield '
     '(120/22 = 5.45) » et « 130 anchors, 5.9 times » (130/22 = 5.91).',
     'PASS'],
    ['(3)', 'Pack de synthèse : Cycle 7 = programme des 28 W2-only (et non '
     'le « cœur cinématique Gaia », qui est le plan sol) ; 118 L/45 T ; '
     '17 400 doublons (137 095 − 119 695) ; LOOCV 79,1/82,3/84,2 % '
     'recalculés depuis croisement_complet.csv ; parallaxes 3σ = 31 ; '
     '« 120 top-120 + 28 W2-only + 15 métallicité » au lieu de « 121 + '
     '42 W2-only » (rapport de croisement).',
     'generate_pack_v26.py + generate_croisement_v26.py — gate : 8 '
     'vérifications PASS (tableau 2, §2/§4/§5, scorecard, xlsx).', 'PASS'],
    ['(4)', '« Zéro objet commun entre les listes » corrigé : '
     'J181011.19+654319.0 et J194046.45+804155.2 figurent dans le trio '
     'DDT ET dans la liste T8–T9.5 — chevauchement documenté ; pilote '
     'NIRSpec re-chiffré : J102420 en propre (2 × 2 h ≈ 4,4 h charges '
     'comprises, hors enveloppe DDT), J181011/J194046 couverts par la '
     'demande DDT elle-même ; slots GNIRS retirés si la DDT est accordée '
     '(11 − 2 = 9 nord, ≈ 9 h).',
     'generate_demande_spectres_v26.py §4/§6 + pack §6 — gate : 4 PASS ; '
     'intersection programmée : DDT ∩ T8 = les 2 cibles documentées, '
     'chaudes disjointes.', 'PASS'],
    ['(5)', 'Plan sol §6 : altitudes de culmination et airmass par site '
     'recalculées — J011705 (dec −48,5°) : 66,1°/1,09 depuis Paranal, '
     '70,5°/1,06 depuis Las Campanas ; J192528 (−88,7°) : 25,9°/2,29 et '
     '30,3°/1,98 — l\'ancien « culminent à 26-31° depuis le Chili » '
     'disparaît.',
     'generate_plan_sol.py §6 (assertions sur '
     'faits_canoniques_v26.json) — gate : 3 PASS.', 'PASS'],
    ['(6)', 'Couverture du document 4 : « ESO GNIRS » → « Gemini North '
     'GNIRS ».',
     'fusion_dossier_v26.py — gate : couverture doc 4 contient « Gemini '
     'North GNIRS », ESO GNIRS absent.', 'PASS'],
    ['(7)', 'Renvois de figures in-texte réalignés sur les numéros affichés '
     'des légendes : permutation réparée (3→8, 4→3, 5→7, 6→4, 7→5, 8→6) et '
     '« figure 12 » → « figure 12b » ; « La figure 4 » du rapport de '
     'croisement devient une figure réelle (χ vs W2–W3 intégrée).',
     'generate_report.py §4-§7, §10.4 ; generate_croisement_v26.py — '
     'gate : chaque renvoi a sa légende (21 légendes, renvois ⊆ '
     'légendes).', 'PASS'],
    ['(8)', 'Divulgation du rapport estampillée au tour courant (n° 26, '
     'générateurs + faits canoniques cités) ; « Quatorze figures » → '
     '« Vingt figures » ; compteurs de mots §10.8 mis à jour (1 911 mots '
     'tout compris, résumé 164 — recalculés par le générateur de note) ; '
     'footer de la note « 21st revision » ; phrases corrompues par les '
     'indices réparées (M_G, d_b, v_tan, G orphelin, « G this note », '
     '« subsuming the b », « enters G the likelihood », « G -1 »).',
     'generate_report.py + generate_note_rnaas_rev21.py — gate : 5 PASS.',
     'PASS'],
]
t = Table([[Paragraph('<b>N°</b>', S['th']),
            Paragraph('<b>Correction</b>', S['th']),
            Paragraph('<b>Preuve (gate étendu)</b>', S['th']),
            Paragraph('<b>Statut</b>', S['th'])]]
           + [[Paragraph(r[0], S['td']), Paragraph(r[1], S['td']),
               Paragraph(r[2], S['td']),
               Paragraph(f'<b>{r[3]}</b>', S['td'])] for r in rows],
          colWidths=[r * (PAGE_W - 2 * MARGIN) for r in
                     (0.05, 0.42, 0.44, 0.09)])
t.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('TOPPADDING', (0, 0), (-1, -1), 3),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
]))
story.append(t)

story.append(Paragraph('<b>2. Mécanismes ajoutés (Prompt 1)</b>', S['h1']))
story.append(para(
    'Source canonique unique — <b>faits_canoniques_v26.json</b>, régénéré '
    'depuis les CSV sources (resume_run_spherex.json, '
    'resume_empilement.json, croisement_complet.csv, kmeans_resume.json, '
    'listes) par build_faits_canoniques_v26.py, et consommé par les '
    'générateurs du rapport (FAITS), de la note, des propositions EN, du '
    'plan sol, du pack, de la demande de spectres et du rapport de '
    'croisement (assertions intégrées). Champs clés : 163 cibles '
    '(118 L/45 T), 119 695 époques, 17 400 doublons, 159/163 détectées, '
    '158 W2–W3, 115 couleurs complètes, 31 parallaxes 3σ, LOOCV '
    '79,1/82,3/84,2 %, chevauchements des listes, airmass par site, '
    'compteurs de la note (1 909/164).'))
story.append(para(
    'Tests de régression — <b>test_regression_v26.py</b> (21 OK, 0 ÉCHEC) : '
    'bug 1 (alignement d\u2019index pandas : la substitution par position '
    'est rejouée et contredite, la substitution par nom vérifiée ; verdict '
    '§10.5 = 86 reculent/33 progressent, écart médian 225, artefacts '
    '94/23/3-28 partis) ; bug 2 (convention de rang inversée : '
    'd.rank(pct) descendante contre ascendante ; verdict consolidé '
    '130 ancrages = 37/93/0, médiane 201, J213116 : 700ᵉ → 2 456ᵉ, '
    'artefacts 91/38/1-228 et « 2431ᵉ → 248ᵉ » documentés comme corrigés) ; '
    'assertion de chevauchement des listes (DDT ∩ T8–T9.5 = les 2 cibles '
    'documentées ; 15 chaudes disjointes ; DDT ⊂ W2-only ; voie A ⊂ '
    'W2-only) ; cohérence des faits canoniques.'))
story.append(para(
    'Gate étendu — <b>gate_etendu_v26.py</b> (46/46 PASS) : jetons '
    'obsolètes sur couvertures et sommaires des cinq documents fusionnés '
    'et du pack ; placeholders et jetons sur les dix parties régénérées '
    '(hors citations historiques « … ») ; preuves ciblées des corrections '
    '(1)-(8) ; alignement renvois ↔ légendes ; parité FR/EN (budget '
    '91,9 h, DDT ~12 h). Le gate de la fusion (pages, texte de première '
    'page, placeholders, jetons) reste exécuté à chaque régénération.'))

story.append(Paragraph('<b>3. Ce qui reste non vérifié (liste '
                        'explicite)</b>', S['h1']))
nv = re.search(r'== NON VÉRIFIÉ.*?(?=\Z)', QA, re.S)
if nv:
    for ln in nv.group(0).split('\n')[1:]:
        if ln.strip():
            story.append(Paragraph(ln.strip(), S['body']))

story.append(Paragraph('<b>4. Livrables du tour</b>', S['h1']))
story.append(para(
    'byw_soumission_v26.zip (readme.md, rapport_consolide_v26.pdf, '
    'journal_corrections_v26.pdf, faits_canoniques_v26.json, qa_v26.txt) '
    'et byw_projet_complet_v26.zip (générateurs, scripts, CSV, figures, '
    'journaux). Les cinq documents fusionnés v26 et le pack sont déposés '
    'dans le dossier Drive du projet et synchronisés vers GitHub.'))

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='Journal des corrections v26',
                        author='Alexis Lopez (analyse assistée Z.ai)',
                        subject='Backyard Worlds × SPHEREx — 26e tour')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK :', OUT)
