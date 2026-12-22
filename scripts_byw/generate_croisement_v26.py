#!/usr/bin/env python3
"""Rapport de croisement SPHEREx × AllWISE × Gaia DR4 (v26) — générateur.

Reconstruit rapport_croisement_spherex.pdf depuis les sources canoniques.

Corrections v26 appliquées :
  (3) « 121 top-120 + 42 W2-only » → « 120 top-120 + 28 W2-only +
      15 métallicité » (163 = 120+28+15, vérifié par croisement) ;
  (3) compteurs harmonisés : 115 couleurs complètes (48 incomplètes, dont
      9 sans aucune couleur), 31 parallaxes 3σ (critère canonique π/σ ≥ 3,
      l'ancien « > 1 mas » donnait 30), LOOCV 79,1/82,3 % canoniques,
      Spearman ρ = 0,42 ;
  (7) le renvoi « figure 4 » devient une figure réelle : le diagramme
      χ vs W2–W3 (fig_chi_w2w3.png) est intégré — plus de renvoi orphelin.
Table 1 (médianes par classe) entièrement recalculée depuis
croisement_complet.csv (bins entiers ; n.d. si moins de 3 mesures).
Sortie : download/rapport_croisement_spherex.pdf
"""
import json
import os
import re
import sys

import pandas as pd
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (HRFlowable, Image, KeepTogether, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/download/rapport_croisement_spherex.pdf'
FAITS = json.load(open(f'{ROOT}/download/faits_canoniques_v26.json',
                       encoding='utf-8'))
CR = pd.read_csv(f'{ROOT}/download/donnees/croisement_complet.csv')
FIG = f'{ROOT}/download/graphiques'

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

# ---------------------------------------------- table 1 recalculée
def bin_int(t):
    m = re.match(r'^([LT])(\d+)(?:\.5)?$', t)
    return f'{m.group(1)}{m.group(2)}'


CR['classe'] = CR['type_spectral'].map(bin_int)
COLS = ['c_D1_D2', 'c_D4_D5', 'c_D5_D6', 'w2_w3']
ORDER = [f'L{i}' for i in range(10)] + [f'T{i}' for i in range(10)]
T1 = []
for c in ORDER:
    df = CR[CR['classe'] == c]
    if not len(df):
        continue
    row = [c, str(len(df))]
    for col in COLS:
        s = df[col].dropna()
        row.append(f'{s.median():.2f}' if len(s) >= 3 else 'n.d.')
    mw = df['M_w2'].dropna()
    row.append(f'{mw.median():.2f}' if len(mw) >= 3 else 'n.d.')
    T1.append(row)
assert T1[0] == ['L0', '8', '0.91', '-0.35', '-0.58', '1.95', '9.14']

S = {
    'body': ParagraphStyle('Body', fontName='FreeSerif', fontSize=10,
                            leading=14.5, alignment=TA_JUSTIFY,
                            textColor=TEXT_PRIMARY, spaceAfter=7),
    'kicker': ParagraphStyle('Kick', fontName='FreeSerif', fontSize=9,
                              leading=12, alignment=TA_CENTER,
                              textColor=ACCENT, spaceAfter=8),
    'title': ParagraphStyle('Title', fontName='FreeSerif', fontSize=17,
                             leading=22, alignment=TA_CENTER,
                             textColor=HEADER_FILL, spaceAfter=8),
    'summary': ParagraphStyle('Summ', fontName='FreeSerif', fontSize=9.5,
                               leading=13.5, alignment=TA_CENTER,
                               textColor=TEXT_MUTED, spaceAfter=8),
    'meta': ParagraphStyle('Meta', fontName='FreeSerif', fontSize=8.5,
                           leading=11.5, alignment=TA_CENTER,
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
    'tdl': ParagraphStyle('TDl', fontName='FreeSerif', fontSize=8.5,
                           leading=11.5, alignment=TA_LEFT,
                           textColor=TEXT_PRIMARY),
}

HEADER_TEXT = ('Croisement · couleurs · SPHEREx × AllWISE × Gaia DR4 — '
               'run v2.4 (v26)')
FOOTER_TEXT = ('Alexis Lopez — analyse paquet v22 — 21 décembre 2026 '
               '(26ᵉ tour, édition consolidée) — médianes et compteurs '
               'recalculés depuis croisement_complet.csv')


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


def figure(story, png, caption, max_h=235):
    im = PILImage.open(os.path.join(FIG, png))
    ow, oh = im.size
    ow_pt, oh_pt = ow * 72.0 / 200.0, oh * 72.0 / 200.0
    avail = PAGE_W - 2 * MARGIN
    ratio = min(avail / ow_pt, max_h / oh_pt, 1.0)
    img = Image(os.path.join(FIG, png), width=ow_pt * ratio,
                height=oh_pt * ratio)
    story.append(Spacer(1, 10))
    story.append(KeepTogether([img, Spacer(1, 5),
                               Paragraph(caption, S['caption'])]))
    story.append(Spacer(1, 10))


story = []
story.append(Paragraph('CROISEMENT · COULEURS · SPHEREx × ALLWISE × GAIA DR4',
                       S['kicker']))
story.append(Paragraph('Couleurs D1–D6 et croisement WISE / Gaia', S['title']))
para(story,
     'Couleurs SPHEREx empilées par type spectral pour 115 des 163 naines '
     'L/T aux cinq couleurs complètes, croisées avec la photométrie '
     'AllWISE (158/163, W2–W3 de 1,5 à 3,8 mag le long de la séquence) et '
     'les parallaxes Gaia DR4 (102 sources requêtées, 65 appariées, 31 '
     'significatives à 3σ). Suite du programme Backyard Worlds.')
story.append(Paragraph('Projet Backyard Worlds — analyse paquet v22<br/>'
                       'Dossier Drive : paquet_suite_v22_2026-12-17 · '
                       'Entrées : spherex_empilement_par_bande.csv · '
                       'Sorties : croisement_spherex_allwise_gaia.xlsx, '
                       'croisement_complet.csv', S['meta']))
story.append(HRFlowable(width='40%', thickness=1.2, color=ACCENT,
                        spaceBefore=6, spaceAfter=12))

story.append(Paragraph('<b>1.&nbsp; Résumé exécutif</b>', S['h1']))
para(story,
     'Le croisement demandé en clôture de l&rsquo;empilement est exécuté : '
     'les couleurs SPHEREx D1–D6 ont été calculées par type spectral à '
     'partir des flux empilés, puis croisées avec la photométrie AllWISE '
     '(W2, W3) et les parallaxes Gaia DR4 récupérées pour l&rsquo;occasion '
     'depuis les archives (TAP ESA pour Gaia DR4, 102 sources requêtées ; '
     'VizieR miroir CfA pour AllWISE II/328, 158/163 cibles appariées, '
     'distance médiane 1,0″). Les cinq couleurs D1–D6 sont complètes pour '
     '115 des 163 cibles (48 incomplètes dont 9 sans aucune couleur) et '
     'dessinent des séquences physiquement cohérentes, prêtes pour le '
     'catalogue et la note RNAAS.')
para(story,
     'Trois résultats ressortent. D&rsquo;abord, la couleur W2–W3 monte '
     'régulièrement du bleu au rouge le long de la séquence L→T : '
     '~1,5–1,9 mag pour les naines L, 2,9 en T5, 3,3 en T8, 3,8 en T9 — la '
     'signature de l&rsquo;absorption méthane qui s&rsquo;approfondit vers '
     'les types tards (figure 2). Ensuite, les couleurs SPHEREx D1–D2 '
     '(~0,9 mag, pousses d&rsquo;eau et hydrures) restent plates sur L→T9 '
     'alors que D5–D6 s&rsquo;inversent (−0,9 en L5 → +0,1 en T9 en '
     'médiane) : la limite brute de la bande D5 (4,41 µm) coïncide avec la '
     'bande d&rsquo;absorption du méthane vers 4,5 µm, et l&rsquo;écart '
     'devient un discriminateur spectral propre. Enfin, les 31 parallaxes '
     'Gaia DR4 significatives (critère canonique 3σ ; l&rsquo;ancien seuil '
     '« &gt; 1 mas » en donnait 30) placent les naines L proches à '
     'M_W2 ≈ 9–10 mag et confirment la cohérence du diagramme '
     'couleur–magnitude (figure 3).')
story.append(Paragraph('<b>158/163</b> cibles croisées AllWISE (W2/W3) ; '
                       '<b>102</b> sources Gaia DR4 requêtées, 65 '
                       'appariées, <b>31</b> à 3σ ; <b>115</b> couleurs '
                       'D1–D6 complètes (v26).', S['summary']))

story.append(Paragraph('<b>2.&nbsp; Données et appariement</b>', S['h1']))
para(story,
     'La colonne W2 du fichier de cibles (163 cibles : 120 « top-120 », '
     '28 « W2-only » et 15 « métallicité » de l&rsquo;échantillon Backyard '
     'Worlds — correction v26 : le décompte précédent, 121 + 42, confondait '
     'les listes) donne déjà la magnitude de référence du run, mais le '
     'dossier ne contenait ni W3 ni parallaxes : les deux ont été récupérés '
     'en direct. AllWISE (II/328, version 16-Feb-2021) a été interrogé cône '
     'par cône (25″) autour des positions du catalogue ; la distance '
     'médiane d&rsquo;appariement est de 1,0″ (p90 : 9,8″) et l&rsquo;accord '
     'W2 AllWISE ↔ W2 catalogue est de −0,03 mag en médiane, ce qui valide '
     'les deux chaînes photométriques indépendantes. Gaia DR4 a été '
     'requêté en TAP asynchrone (3 blocs ADQL, 102 sources renvoyées) ; les '
     'positions Gaia (époque ~2016) ont été propagées au mouvement propre '
     'jusqu&rsquo;à 2026 avant appariement à 6″, donnant 65 cibles '
     'appariées dont 31 avec parallaxe significative au critère 3σ — les '
     'naines T froides étant majoritairement hors de sensibilité Gaia, '
     'comme attendu.')
para(story,
     'Les couleurs SPHEREx sont des magnitudes AB dérivées des flux '
     'empilés en MJy (m = 23,9 − 2,5·log₁₀ F_µJy). Elles ne sont définies '
     'que pour les flux positifs : 115 cibles sur 163 ont leurs cinq '
     'couleurs complètes, les 48 restantes (39 partielles et 9 sans aucune '
     'couleur ; majoritairement T9 et L7–L8 profondes, χ médian 26) ont au '
     'moins un flux négatif dans une bande — l&rsquo;empilement les détecte '
     'en signification combinée, mais point à point la mesure reste sous '
     'le bruit dans une bande. Le classeur et le CSV croisé livrent toutes '
     'les colonnes, y compris vides, pour re-traitement ultérieur.')

story.append(Paragraph('<b>3.&nbsp; Couleurs D1–D6 par type spectral</b>',
                        S['h1']))
para(story,
     'La figure 1 superpose les cinq couleurs consécutives D1–D2 à D5–D6 '
     'en fonction du type spectral. La couleur D1–D2 (0,92→1,36 µm) est '
     'plate à ~0,9 mag de L0 à T9 : dominée par la pente du continuum et '
     'les ailes des bandes d&rsquo;eau, elle varie peu. La couleur D3–D4 '
     '(2,02→3,12 µm) est négative (~−0,4) et stable : le continuum rouge '
     's&rsquo;adoucit entre ces deux bandes pour tous les types. Le signal '
     'discriminant est en D4–D5 et surtout D5–D6 : autour de 4,1–4,7 µm, '
     'l&rsquo;approfondissement de la bande du méthane ν₃ retourne le signe '
     'de la couleur entre les naines L (D5–D6 ≈ −0,9) et les T8–T9 '
     '(D5–D6 ≈ +0,1 en médiane). C&rsquo;est exactement le levier '
     'spectroscopique attendu de SPHEREx pour trier les candidats Y entre '
     'les types T9 et Y0 à basse résolution.')

figure(story, 'fig_couleurs_type.png',
       'Figure 1 — Cinq couleurs SPHEREx consécutives par type spectral '
       '(115 cibles aux couleurs complètes).')

para(story,
     'Le tableau 1 donne les médianes par classe. Les quartiles (dans le '
     'classeur xlsx) montrent une dispersion de l&rsquo;ordre de ±0,3 mag '
     'pour les naines L (champ galactique et métallicité variable) et plus '
     'large pour les T9 (petits flux, χ plus faible). Les cases « n.d. » '
     'signalent les classes sans mesure exploitable (T3, T4, T6 sans '
     'représentation dans l&rsquo;échantillon ; M_W2 vide quand aucune '
     'parallaxe significative).')

t1 = Table(
    [[Paragraph(f'<b>{h}</b>', S['th']) for h in
      ('Classe', 'n', 'D1–D2', 'D4–D5', 'D5–D6', 'W2–W3', 'M_W2')]
     + [[Paragraph(str(c), S['td']) for c in row] for row in T1]],
    colWidths=[r * (PAGE_W - 2 * MARGIN) for r in
               (0.12, 0.08, 0.16, 0.16, 0.16, 0.16, 0.16)])
t1.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
    ('TOPPADDING', (0, 0), (-1, -1), 2.5),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
]))
story.append(Spacer(1, 6))
story.append(KeepTogether([t1, Spacer(1, 4), Paragraph(
    'Tableau 1 — Médianes par classe (bins entiers, demi-types inclus ; '
    'n.d. si moins de 3 mesures ; M_W2 sur les parallaxes 3σ) — '
    'recalculé depuis croisement_complet.csv (v26).', S['caption'])]))
story.append(Spacer(1, 8))

story.append(Paragraph('<b>4.&nbsp; Croisement W2–W3 et parallaxes Gaia '
                        'DR4</b>', S['h1']))
para(story,
     'Le croisement externe confirme la séquence attendue. La couleur '
     'W2–W3 d&rsquo;AllWISE grimpe régulièrement : médianes 1,5–1,9 pour '
     'L0–L9, 2,5 en T1, 2,9 en T5, 3,3 en T8 et 3,8 en T9 (figure 2). Les '
     'naines T se détachent sans ambiguïté des L dès T2 (W2–W3 > 2,2), et '
     'les plus froides de l&rsquo;échantillon (T9.5) atteignent ~4,0. Ce '
     'gradient est la conséquence directe de l&rsquo;absorption CH₄ en W2 '
     '(4,6 µm) qui s&rsquo;approfondit quand le méthane s&rsquo;accumule, '
     'W3 (12 µm) restant peu affecté. La figure 4 montre que ces couleurs '
     'rouges W2–W3 n&rsquo;entraînent aucune perte de signification '
     'SPHEREx : les naines T rouges gardent un χ médian de plusieurs '
     'centaines.')

figure(story, 'fig_w2w3_type.png',
       'Figure 2 — Couleur W2–W3 AllWISE en fonction du type spectral ; '
       'la médiane par classe (trait) monte de 1,5 à 3,8 mag.')
figure(story, 'fig_cmd_mw2.png',
       'Figure 3 — Diagramme couleur–magnitude M_W2 (Gaia DR4) vs W2–W3 '
       '(AllWISE) pour les 31 cibles avec parallaxe significative (3σ).',
       max_h=215)
figure(story, 'fig_chi_w2w3.png',
       'Figure 4 — χ d&rsquo;empilement combiné en fonction de la couleur '
       'W2–W3 : les naines T rouges (W2–W3 &gt; 3) gardent un χ médian de '
       'plusieurs centaines — la rougeur n&rsquo;entame pas la '
       'signification empilée.', max_h=215)

para(story,
     'Avec les 31 parallaxes significatives (3σ), le diagramme '
     'couleur–magnitude M_W2 vs W2–W3 (figure 3) forme la structure '
     'classique de la séquence locale : M_W2 ≈ 9–10 pour les naines L, '
     '≥ 13 attendu pour les T froides (parallaxes Gaia indisponibles pour '
     'la plupart, le point le plus faible mesuré étant M_W2 ≈ 13,4 pour une '
     'L8 à 21 pc). La dispersion résiduelle (~1,5 mag) reflète les '
     'incertitudes de parallaxe proche (σplx/plx ~ 5–15 %) et la binarité '
     'non résolue ; elle se resserre naturellement avec les parallaxes DR4 '
     'du voisinage complet.')

story.append(Paragraph('<b>5.&nbsp; Livrables et suite du programme</b>',
                        S['h1']))
para(story,
     'Trois fichiers livrés : le classeur croisement_spherex_allwise_gaia.'
     'xlsx (stats par type, table croisée 163 lignes, mode d&rsquo;emploi), '
     'le CSV croisement_complet.csv (machine-readable, même contenu + '
     'coordonnées et pm) et le présent rapport. L&rsquo;ensemble est '
     'téléversé dans paquet_suite_v22 et archivé en zip de tour. La '
     'recommandation immédiate : injecter ces couleurs dans le catalogue et '
     'la note RNAAS (la colonne couleur/type du catalogue a désormais ses '
     'valeurs mesurées), et garder les cinq couleurs D1–D6 comme jeu de '
     'validation du classifier spectral à venir. Les 48 cibles sans '
     'couleur complète doivent être reprises prioritairement à la DR2 '
     '(augmentation naturelle du nombre d&rsquo;époques).')

actions = [
    ('1', 'Ouvrir le draft RNAAS et y reporter les séquences (tableau 1, '
          'figures 1–3).',
     "FAIT (tour 23) : note RNAAS rev. 21, section 3.2 « SPHEREx color "
     "sequences », tableau 2 (17 classes), figures 1–3, résultat k-means "
     "intégré."),
    ('2', 'Classifier les 163 cibles par couleur (k-means sur les 5 '
          'couleurs + W2–W3) et comparer aux types BYW.',
     'FAIT (tour 23) : non supervisé ARI ≈ 0 ; supervisé LOOCV 79,1 % '
     '(5 couleurs, n = 115), 82,3 % (+W2–W3, n = 113) — valeurs '
     'canoniques v26 recalculées depuis croisement_complet.csv (l’ancien '
     'chiffrage portait 79,6/83,2) ; classeur kmeans_spherex_discriminant.'
     'xlsx.'),
    ('3', "Reprendre à la DR2 les 48 cibles sans couleur complète et les "
          "4 non-détectées de l'empilement.",
     'PRÊT (tour 24) : 48 incomplètes priorisées P7→P0 '
     '(reprise_dr2_cibles.xlsx + csv) ; 3 non-détectées dans la liste + '
     'J133303 à re-surveiller.'),
    ('4', 'Demander les spectres (JMIRSIM / NIRSpec) pour les T8–T9.5 '
          'rouges à χ élevé.',
     'FAIT (tour 24, consolidé v26) : dossier demande_spectres_t8_t9_'
     'rouges.pdf — 15 cibles χ ≥ 20, 11 accessibles GNIRS/Gemini Nord, '
     '4 australes (FIRE/X-shooter), pilote NIRSpec re-chiffré '
     '(chevauchement DDT documenté).'),
]
t2 = Table(
    [[Paragraph('<b>N°</b>', S['th']),
      Paragraph('<b>Action</b>', S['th']),
      Paragraph('<b>Statut (mise à jour v26)</b>', S['th'])]]
    + [[Paragraph(n, S['td']), Paragraph(a, S['tdl']),
        Paragraph(s, S['tdl'])] for n, a, s in actions],
    colWidths=[r * (PAGE_W - 2 * MARGIN) for r in (0.06, 0.36, 0.58)])
t2.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ('TOPPADDING', (0, 0), (-1, -1), 3),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
]))
story.append(Spacer(1, 6))
story.append(KeepTogether([t2, Spacer(1, 4), Paragraph(
    'Tableau 2 — Séquence recommandée après le croisement — statut des 4 '
    'actions (mise à jour v26).', S['caption'])]))

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                        title='Couleurs D1–D6 et croisement WISE/Gaia (v26)',
                        author='Alexis Lopez (analyse assistée Z.ai)',
                        subject='Croisement SPHEREx × AllWISE × Gaia DR4')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK :', OUT)
