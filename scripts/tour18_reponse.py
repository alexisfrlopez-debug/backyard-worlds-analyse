#!/usr/bin/env python3
"""Tour 18 — Réponse : exécution des consignes différées du 17e tour.

La liste du « NON vérifié » du 17e tour (reponse_evaluation_2026-12-16_tour17,
§ 11) était un engagement ; ce tour exécute ce qui est exécutable depuis
l'environnement :
  (1) l'anomalie J133928 (v_tan 910 km/s > v_lib) est arbitrée ;
  (2) les 2 915 candidates non requêtées contre Gaia DR4 sont balayées ;
  (3) la veille est rejouée (VizieR Schneider+2026, Zenodo, IRSA) ;
  (4) le dépôt Zenodo v16 est retenté (blocage réseau : 403 documente).

Découverte du tour : sur 96 contreparties Gaia DR4 dans 2", 78 sont des
fortuites à PM incohérent — dont 6 à π/σ ≥ 3 dont la « parallaxe » est du
bruit d'astrométrie d'un quiescent : le contrôle de cohérence du mouvement,
absent du 9e tour, est obligatoire ; 10 nouvelles ancrages valides.

Livrable : download/reponse_evaluation_2026-12-16_tour18.pdf
"""
import json
import os
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (HRFlowable, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/download/reponse_evaluation_2026-12-16_tour18.pdf'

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
MARGIN = 2.1 * cm
PAGE_W, PAGE_H = A4

S = {}
S['body'] = ParagraphStyle('Body', fontName='FreeSerif', fontSize=10.2,
                           leading=15.0, alignment=TA_JUSTIFY,
                           textColor=TEXT_PRIMARY, spaceAfter=7)
S['title'] = ParagraphStyle('Title', fontName='FreeSerif', fontSize=16.5,
                            leading=21, alignment=TA_CENTER,
                            textColor=HEADER_FILL, spaceAfter=6)
S['author'] = ParagraphStyle('Author', fontName='FreeSerif', fontSize=11,
                             leading=15, alignment=TA_CENTER,
                             textColor=TEXT_PRIMARY, spaceAfter=2)
S['meta'] = ParagraphStyle('Meta', fontName='FreeSerif', fontSize=9,
                           leading=12.5, alignment=TA_CENTER,
                           textColor=TEXT_MUTED, spaceAfter=4)
S['h1'] = ParagraphStyle('H1', fontName='FreeSerif-Bold', fontSize=12.5,
                         leading=16, textColor=HEADER_FILL,
                         spaceBefore=8, spaceAfter=4)
S['th'] = ParagraphStyle('TH', fontName='FreeSerif-Bold', fontSize=7.6,
                         leading=9.8, textColor=colors.white)
S['td'] = ParagraphStyle('TD', fontName='FreeSerif', fontSize=7.6, leading=9.8)
S['tdl'] = ParagraphStyle('TDL', fontName='FreeSerif', fontSize=7.6,
                          leading=9.8, alignment=TA_LEFT)

HEADER_TEXT = ('Exécution des consignes différées — 18ᵉ session — '
               '16 décembre 2026')
FOOTER_TEXT = ('Journal des corrections — chaque affirmation est appuyée par un '
               'fichier recalculable ou une requête exécutée ce jour. Assistance IA '
               'déclarée (Z.ai/GLM), auteur responsable A. Lopez.')


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(PAGE_BG)
    canvas.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
    canvas.setFillColor(HEADER_FILL)
    canvas.rect(0, PAGE_H - 1.05 * cm, PAGE_W, 1.05 * cm, stroke=0, fill=1)
    canvas.setFillColor(colors.white)
    canvas.setFont('FreeSerif', 7.6)
    canvas.drawString(MARGIN, PAGE_H - 0.72 * cm, HEADER_TEXT)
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


def para(story, text, style='body'):
    story.append(Paragraph(text.replace(' — ', '\u00A0— '), S[style]))


def tbl(story, header, rows, ratios):
    data = [[Paragraph(f'<b>{h}</b>', S['th']) for h in header]]
    for row in rows:
        data.append([Paragraph(str(c), S['tdl']) for c in row])
    t = Table(data, colWidths=[r * (PAGE_W - 2 * MARGIN) for r in ratios],
              hAlign='CENTER', repeatRows=1)
    style = [('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
             ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
             ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
             ('LEFTPADDING', (0, 0), (-1, -1), 5),
             ('RIGHTPADDING', (0, 0), (-1, -1), 5),
             ('TOPPADDING', (0, 0), (-1, -1), 3),
             ('BOTTOMPADDING', (0, 0), (-1, -1), 3)]
    for r in range(1, len(data)):
        style.append(('BACKGROUND', (0, r), (-1, r),
                      TABLE_STRIPE if r % 2 == 0 else colors.white))
    t.setStyle(TableStyle(style))
    story.append(Spacer(1, 6))
    story.append(t)
    story.append(Spacer(1, 10))


story = []
t18_j = json.load(open(f'{ROOT}/data/tour18_j133928_arbitrage.json', encoding='utf-8'))
t18_b = json.load(open(f'{ROOT}/data/tour18_dr4_balayage.json', encoding='utf-8'))
t18_c = json.load(open(f'{ROOT}/data/tour18_classement_130.json', encoding='utf-8'))
t18_v = json.load(open(f'{ROOT}/data/tour18_veille.json', encoding='utf-8'))
t18_p = json.load(open(f'{ROOT}/data/tour18_probe_reseau.json', encoding='utf-8'))

story.append(Paragraph('Exécution des consignes différées<br/>'
                       '« Backyard Worlds : Planet 9 — analyse »', S['title']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=0, spaceAfter=10))
story.append(Paragraph('18ᵉ session — 16 décembre 2026', S['author']))
story.append(Paragraph('Suite de la réponse à la 5e évaluation : les points inscrits '
                       'au journal du 17ᵉ tour sont exécutés ou documentés · chaque '
                       'valeur traçable à un fichier recalculable ou une requête du jour',
                       S['meta']))
story.append(Spacer(1, 8))

para(story,
     "La réponse à la cinquième évaluation (17ᵉ session) fermait chaque "
     "directive par un tableau « affirmation → preuve → statut » et une liste "
     "explicite du NON vérifié. Cette liste n'était pas un aveu passif : les "
     "points exécutables depuis l'environnement sont traités à présent, avec "
     "la même discipline — exécution sur les générateurs, preuve rejouable, "
     "et verdict honnête quand le réseau bloque. Deux des trois consignes "
     "scientifiques produisent un résultat inédit ; la troisième (Zenodo) "
     "reste bloquée par le réseau et documentée.")

# ---------------------------------------------------------------- 1
story.append(Paragraph('<b>1. Le record de J133928 arbitré — une '
                       'incompatibilité, pas une vitesse</b>', S['h1']))
para(story,
     "Inscrit au journal du 17ᵉ tour : « le point de l'évaluation § 3.7 est "
     "reçu — v_tan dépasse la vitesse de libération locale (~550 km/s) : à "
     "traiter comme anomalie à arbitrer (µ ou d fautif), pas comme trophée ». "
     "Arbitrage exécuté (<i>byw_j133928_arbitrage.csv</i>, "
     "data/tour18_j133928_arbitrage.json). Le mouvement propre de la "
     "publication (1 882 ± 174 mas/an, 11,0σ, source 11 : ajustement sur "
     "détections individuelles — la plus grande valeur du catalogue) n'est "
     "pas le suspect : l'arbitrage porte sur la distance. À d_J = 102 pc, "
     "v_tan = 910 km/s ; à d_W2 = 73 pc, 651 km/s ; la borne physique "
     "v_tan ≤ 550 km/s exige <b>d ≤ 61,6 pc</b> — les deux distances "
     "photométriques sont exclues, la distance réelle est plus petite "
     "encore. Monte-Carlo sur le couple (µ, d) : P(v_tan > 550) = "
     "<b>0,974</b>. À la borne physique, M_J = 15,5 — sous-lumineux "
     "d'environ 2 mag pour une T3,5 de champ — et la couleur W1−W2 = 1,30 "
     "est bleue de 0,2-0,3 mag sur la séquence T (médiane T : 1,51). "
     "Recoupements du jour : SIMBAD (miroir Harvard, cône 15″) ne connaît "
     "pas l'objet ; Gaia DR4 (cône 10″, position propagée à 2016,0) ne le "
     "voit pas — la seule source du champ est une étoile de fond "
     "quiescente à 9,98″ (µ = 5,8 mas/an). <b>Verdict</b> : le chiffre "
     "910 km/s est retiré des usages comme vitesse et requalifié en borne "
     "photométrique incompatible ; la lecture retenue — candidate "
     "<b>sous-naine T du halo probable</b> (PM record, couleur bleue, M_J "
     "anormalement faible, distance photométrique surestimée) — rejoint la "
     "file métallicité du plan sol : seule la spectroscopie tranche. Les "
     "quatre passages du rapport qui citaient le record sont corrigés sur "
     "le générateur (§ 5, 7.2, 9, 10.6 → renvoi § 10.14).")

# ---------------------------------------------------------------- 2
story.append(Paragraph('<b>2. Les 2 915 candidates restantes balayées contre '
                       'Gaia DR4 — et un garde-fou découvert</b>', S['h1']))
para(story,
     "Le 9ᵉ tour n'avait requêté que les 177 candidates à photométrie Gaia "
     "dans la Table 1 ; le chantier inscrit au journal est exécuté : cônes "
     "de 2″ sur les positions propagées à l'époque DR4 (2016,0), 30 "
     "requêtes ADQL groupées avec reprise sur incident "
     "(<i>byw_gaia_dr4_balayage_complet.csv</i>). Résultat : "
     f"<b>{t18_b['avec_contrepartie_2as']} contreparties dans 2″</b>, dont "
     f"<b>{t18_b['ancre_pm_coherent']} seulement partagent le mouvement du "
     "candidat</b>. Les "
     f"{t18_b['fortuites_rejetees_pm_incoherent']} autres sont des étoiles "
     "de champ fortuites — et six d'entre elles avaient une « parallaxe » "
     "π/σ ≥ 3 : du bruit d'astrométrie de quiescents (0,4-1,9 mas) qui "
     "serait devenu de fausses ancrages sans le contrôle de cohérence du "
     "mouvement, absent du protocole du 9ᵉ tour. Ce garde-fou devient "
     "obligatoire pour tout appariement ultérieur. "
     f"<b>{t18_b['parallaxes_s3sigma_pm_coherent']} nouvelles parallaxes "
     "significatives (≥ 3σ)</b> dont "
     f"{t18_b['parallaxes_s5sigma_pm_coherent']} à ≥ 5σ ; toutes portent "
     "le drapeau « unreliable astrometry » (G ≈ 21), toutes sont des "
     "L0-L4,5 à ≤ 120 pc : le catalogue passe de 120 à "
     f"<b>{t18_b['total_ancrages_3sigma_catalogue']} ancrages DR4</b> "
     "(+8 %). Le rapport médian des nouvelles ancrages, 0,88, est "
     "cohérent avec le régime proche du 9ᵉ tour (0,89) — le balayage "
     "renforce les deux régimes sans les déplacer.")

# ---------------------------------------------------------------- 3
story.append(Paragraph('<b>3. Le classement consolidé sur 130 ancrages</b>',
                       S['h1']))
para(story,
     "Substitution des distances Gaia par nom (protocole du 17ᵉ tour) sur "
     f"les {t18_c['ancrages_total']} ancrages : "
     f"{t18_c['progressent']} progressent, {t18_c['reculent']} reculent, "
     f"{t18_c['stables']} stable — médiane |Δrang| "
     f"{t18_c['mediane_absdrang']:.0f}, maximum "
     f"{t18_c['max_drang']['avant']} → {t18_c['max_drang']['apres']} pour "
     "J213116.50−125010.1 : l'ancienne « L6 discordante à 224 pc » voit sa "
     "parallaxe Gaia la rapprocher — sa candidature sous-naine lointaine "
     "s'affaiblit au profit de la parallaxe (la divergence photométrie/"
     "parallaxe reste à arbitrer par spectroscopie, et l'objet reste "
     "cible n° 1 du plan sol). Les dix nouvelles ancrages, toutes proches, "
     "progressent massivement : le top 100 du classement passe de "
     f"{t18_c['top100_ancrages'][0]} à {t18_c['top100_ancrages'][1]} "
     "ancrages — la base parallactique du classement se densifie là où "
     "elle manquait. Figures 13 (régénérée) et 20 (nouvelle) ; "
     "byw_parallaxes_classement_spt.csv mis à jour (130 lignes, colonnes "
     "rang_avant/rang_apres complétées pour les 130).")

# ---------------------------------------------------------------- 4
story.append(Paragraph('<b>4. Veille du jour et réseau</b>', S['h1']))
para(story,
     "VizieR (miroir CfA, requêtes find_catalogs réelles) : Schneider+2026 "
     "reste <b>non ingéré</b> au 16/12/2026 — la recherche « Backyard "
     "Worlds » retourne les 10 catalogues historiques (Kiwy 2022 à "
     "Kirkpatrick 2024), aucun de 2026. IRSA : TCP 443 en timeout "
     "(filtrage réseau documenté § 10.4) — unTimely, les produits Euclid "
     "MER et les trames SPHEREx DR1+QR3 attendent un environnement "
     "joignant IRSA (recette consignée au journal du 15ᵉ tour). Zenodo : "
     "le dépôt v16 (17ᵉ tour) est retenté ce jour — l'API répond "
     "toujours <b>403 « unusual traffic from your network »</b> (deux "
     "sondes espacées, accès public sans jeton inclus) : blocage IP "
     "persistant, la recette d'envoi "
     "(scripts/tour17_zenodo_depot.py) reste en place. Gaia ESA TAP, "
     "VizieR CfA, SIMBAD Harvard, MAST et arXiv répondent normalement "
     "depuis cet environnement (sondage tracé "
     "data/tour18_probe_reseau.json).")

# ---------------------------------------------------------------- 5
story.append(Paragraph('<b>5. Tableau « consigne → preuve → statut »</b>',
                       S['h1']))
tbl(story,
    ['Consigne différée (journal du 17ᵉ tour)', 'Preuve (fichier / requête, 16/12/2026)',
     'Statut'],
    [
     ['Anomalie J133928 (910 km/s > v_lib) arbitrée : incompatibilité '
      'distance-photométrie ; sous-naine T du halo probable ; 910 km/s '
      'retiré comme vitesse',
      'byw_j133928_arbitrage.csv ; tour18_j133928_arbitrage.json ; '
      'SIMBAD cône 15″ vide ; Gaia DR4 cône 10″ sans contrepartie',
      'EXÉCUTÉ'],
     ['2 915 candidates balayées contre DR4 : 96 contreparties, 78 '
      'fortuites (dont 6 à π/σ ≥ 3 rejetées par incohérence PM), 16 ancrages '
      'PM-cohérents, 10 nouvelles ≥ 3σ',
      'byw_gaia_dr4_balayage_complet.csv ; data/tour18_dr4_balayage.json ; '
      '30 requêtes TAP avec reprise',
      'EXÉCUTÉ'],
     ['Classement consolidé sur 130 ancrages (substitution par nom) : '
      '91/38/1, médiane 228 ; top 100 : 14 → 23 ancrages',
      'byw_parallaxes_classement_spt.csv (130 lignes) ; '
      'data/tour18_classement_130.json ; figures 13 et 20',
      'EXÉCUTÉ'],
     ['Veille VizieR Schneider+2026 : toujours non ingéré (10 catalogues '
      'BYW historiques seuls)',
      'find_catalogs « Backyard Worlds » sur vizier.cfa.harvard.edu, ce '
      'jour ; data/tour18_veille.json',
      'EXÉCUTÉ (négatif)'],
     ['Dépôt Zenodo v16 retenté',
      '403 « unusual traffic » ×2 (sondes espacées) ; recette '
      'tour17_zenodo_depot.py inchangée',
      'BLOQUÉ (réseau)'],
     ['unTimely / Euclid MER IRSA : re-sondés',
      'TCP 443 timeout (data/tour18_probe_reseau.json) — filtrage réseau '
      '§ 10.4, indépendant de ce projet',
      'BLOQUÉ (réseau)'],
     ['Courriel BYW + soumission note RNAAS : actes de l\'auteur',
      'courriel_byw_equipe_en.txt prêt ; note conditionnelle au spectre '
      'test — inchangés ce tour',
      'HORS PÉRIMÈTRE AGENT'],
    ],
    [0.40, 0.42, 0.18])

# ---------------------------------------------------------------- 6
story.append(Paragraph('<b>6. Ce qui reste ouvert (liste honnête)</b>',
                       S['h1']))
para(story,
     "Les 2 915 balayées ne donnent que 16 contreparties partageant le "
     "mouvement : le catalogue reste dominé par des objets rouges que "
     "Gaia ne voit pas (limite astrométrique G ≈ 21) — l'absence de "
     "contrepartie est une information sur la population, pas un échec de "
     "requête. Les 16 ancrages nouvelles ont des erreurs de parallaxe de "
     "1,3 à 8,3 mas (G ≈ 21) : elles valent pour la cohérence d'ensemble, "
     "pas pour des distances individuelles précises. Le dépôt Zenodo v16 "
     "reste la seule consigne non exécutée du fait du réseau ; l'archive "
     "et le script sont prêts, l'envoi se fera depuis un réseau non "
     "filtré. Aucune parallaxe ne sera inventée pour J133928 : son "
     "arbitrage repose sur la borne physique et les recoupements "
     "externes, la spectroscopie tranche.")

doc = SimpleDocTemplate(OUT, pagesize=A4,
                         leftMargin=MARGIN, rightMargin=MARGIN,
                         topMargin=1.6 * cm, bottomMargin=1.6 * cm,
                         title='Réponse — exécution des consignes différées '
                               '(18ᵉ session)',
                         author='A. Lopez')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('PDF :', OUT)
