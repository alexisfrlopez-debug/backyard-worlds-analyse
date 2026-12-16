#!/usr/bin/env python3
"""Tour 14 — Journal de l'action « empilements science gratuite » (P4 différée).

Exécution de la suggestion P4 de la 4e évaluation, différée au 13e tour sur
décision de l'auteur et inscrite au journal comme chantier séparé : recoupement
des cibles du projet dans les produits publics SPHEREx DR1, Euclid (base Q1)
et la paire d'époques WISE (AllWISE + CatWISE2020).

Livrable : download/journal_empilements_science_gratuite_2026-12-16.pdf
"""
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
from reportlab.platypus import (HRFlowable, Image, KeepTogether, PageBreak,
                                Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

SKILL = '/home/z/my-project/skills/pdf'
sys.path.insert(0, os.path.join(SKILL, 'scripts'))
from pdf import install_font_fallback  # noqa: E402

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/download/journal_empilements_science_gratuite_2026-12-16.pdf'
FIG = f'{ROOT}/download/graphiques/18_empilements_science_gratuite.png'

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
AVAIL_W = PAGE_W - 2 * MARGIN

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
S['th'] = ParagraphStyle('TH', fontName='FreeSerif-Bold', fontSize=8.0,
                         leading=10.2, textColor=colors.white)
S['td'] = ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.0, leading=10.2)
S['tdl'] = ParagraphStyle('TDL', fontName='FreeSerif', fontSize=8.0,
                          leading=10.2, alignment=TA_LEFT)
S['caption'] = ParagraphStyle('Caption', fontName='FreeSerif-Italic', fontSize=8.6,
                              leading=11.5, alignment=TA_CENTER,
                              textColor=TEXT_MUTED, spaceBefore=5, spaceAfter=10)

HEADER_TEXT = 'Empilements « science gratuite » (SPHEREx DR1 · Euclid Q1 · NEOWISE) — exécution du 16/12/2026'
FOOTER_TEXT = ('Journal des corrections — chaque affirmation est appuyée par un fichier '
               'recalculable. Assistance IA déclarée (Z.ai/GLM), auteur responsable A. Lopez.')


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


def tbl(story, header, rows, ratios):
    col_w = [r * AVAIL_W for r in ratios]
    data = [[Paragraph(f'<b>{h}</b>', S['th']) for h in header]]
    for row in rows:
        data.append([Paragraph(c, S['tdl']) for c in row])
    t = Table(data, colWidths=col_w, repeatRows=1)
    st = [('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
          ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
          ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
          ('TOPPADDING', (0, 0), (-1, -1), 3),
          ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
          ('LEFTPADDING', (0, 0), (-1, -1), 4),
          ('RIGHTPADDING', (0, 0), (-1, -1), 4)]
    for r in range(1, len(data)):
        st.append(('BACKGROUND', (0, r), (-1, r),
                   TABLE_STRIPE if r % 2 == 0 else colors.white))
    t.setStyle(TableStyle(st))
    story.append(t)
    story.append(Spacer(1, 7))


story = []
para(story, "Empilements « science gratuite » : exécution de l'action différée P4", 'title')
para(story, "Journal du chantier séparé — Backyard Worlds : Planet 9, analyse des "
            "données publiques", 'author')
para(story, "16 décembre 2026 — Alexis Lopez, auteur responsable ; production assistée "
            "par Z.ai (GLM). La suggestion P4 de la quatrième évaluation indépendante "
            "(« science gratuite avant le TAC : empilements SPHEREx DR1, NEOWISE, "
            "Euclid DR1 ») avait été différée sur décision de l'auteur et inscrite au "
            "journal du 13e tour comme action à part ; l'auteur l'a déclenchée ce jour. "
            "Chaque chiffre ci-dessous est recalculé depuis les CSV livrés et les "
            "archives interrogées le 16/12/2026 ; les scripts tour14_*.py rejouent "
            "l'intégralité.", 'meta')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

# ------------------------------------------------------------- 1. Résumé
para(story, "1. Résumé exécutif", 'h1')
para(story,
     "Les trois empilements sont exécutés avec les accès réellement disponibles. "
     "<b>SPHEREx DR1</b> (via les produits dérivés publics, IRSA restant muet) : "
     "<b>251 candidates recoupées sur 3 086</b> — dont <b>123 types spectraux "
     "gratuits</b> (T4-Y1, dont 12 Y0/Y1), 123 spectres à 102 canaux livrés, zéro "
     "doublon externe, et une validation du phototypage W2 sur n = 123 (médiane "
     "+0,5 sous-type). <b>Euclid (base Q1)</b> : l'empreinte couvre 62 "
     "candidates ; <b>0/62</b> dans les catalogues UCD de Žerjal+ 2026 et "
     "Mohandasan+ 2026 — les recherches photométriques d'Euclid sont aveugles à "
     "nos mobiles, la fenêtre de nouveauté en sort renforcée ; la W2-only du trio "
     "DDT, J181011, présente une contrepartie EDF-N <b>ponctuelle</b> à 0,76\" de "
     "la position prédite, conforme au gabarit Y0-Y1 en bande Y — consignée "
     "comme piste, sans statut de preuve. <b>NEOWISE</b> : la paire d'époques "
     "AllWISE (2010,66) / CatWISE2020 (2015,40) donne <b>129 matches fiables</b> "
     "sur 163 cibles prioritaires ; huit W2-only gagnent une ancre précoce (dont "
     "J181011) et les flux sont <b>stables</b> entre époques (ΔW2 médiane "
     "−0,03) — les budgets ETC/DDT reposent sur des sources calmes. Personne n'a "
     "préempté la science JWST : le cap « seule la spectroscopie type » tient.")

# ------------------------------------------------------- 2. Décision et accès
para(story, "2. Décision, traçabilité et accès réels", 'h1')
para(story,
     "Le 13e tour consignait : « Empilements DIFFÉRÉS sur décision de l'auteur "
     "(chantier de données externes, inscrit au journal comme action à part) », "
     "le pré-enregistrement du modèle de rendement étant déjà effectif (Zenodo "
     "v12 en ligne, 10.5281/zenodo.25254331 ; v13 déposée). L'exécution du "
     "16/12/2026 complète cette entrée. La sonde d'accès "
     "(<i>tour14_probe_archives.py</i>) établit le périmètre exécutable :")
tbl(story,
    ['Porte', 'État au 16/12/2026', 'Conséquence'],
    [
        ["IRSA TAP (SPHEREx DR1, base NEOWISE single-exposure)", "MUET — "
         "confirmé (contrainte connue, rapport § 10.4)", "Empilements via les "
         "produits dérivés publics ; la pile multi-époques 2014-2024 reste à "
         "faire quand IRSA répondra"],
        ["Archive Euclid ESA (DR1-Foundation)", "MUET", "Empilement sur la "
         "base Q1 servie par VizieR (EDF-N) ; EDF-S/EDF-F non servis"],
        ["unwise.me (coadds epochaux)", "MUET", "Écarté"],
        ["Miroir VizieR CfA-Harvard", "OPÉRATIONNEL", "II/388/mer1 (Q1 EDF-N), "
         "J/A+A/711/A37 (Žerjal+ 2026, 5 306), J/A+A/713/A245 (Mohandasan+ 2026, "
         "201), II/328 (AllWISE)"],
        ["API Zenodo", "OPÉRATIONNEL", "Jeu Cepeda-Arroita & Rebolo 2026 (DOI "
         "10.5281/zenodo.24527431 : catalogue 976, naines connues 596, spectres, "
         "spectres moyens par type) ; SUDA (DOI 10.5281/zenodo.20659257 : 1 675)"],
        ["J/A+A/712/A183 (Stepney+ 2026, « Hidden Monsters with SPHEREx »)",
         "Examiné", "Quasars fortement rougis — hors sujet naines brunes, ÉCARTÉ"],
        ["Dominguez-Tagle+ 2026 (arXiv:2611.35138, >760 UCD DR1 spectroscopiques)",
         "Catalogue non déposé (VizieR/Zenodo) au 16/12", "À surveiller — "
         "inscrit au journal"],
    ],
    [0.28, 0.22, 0.50])

# ------------------------------------------------------- 3. SPHEREx
para(story, "3. Empilement 1 — SPHEREx DR1 (produits dérivés)", 'h1')
para(story,
     "<b>Méthode.</b> Les 3 086 positions (Table 1, époque CatWISE 2015,40) sont "
     "recoupées contre : le catalogue de recherche Cepeda-Arroita & Rebolo 2026 "
     "(976 objets, positions CatWISE ~2015,3 — rayon 2,5\" ; contrôle "
     "indépendant par désignation, 123/123 d'accord), leur liste de 596 naines "
     "T5-Y « connues » (positions SPHEREx MJD ~61040, nos positions propagées à "
     "2026,04 — rayon 3\"), et l'atlas SUDA (1 675, positions propagées "
     "SPHEREx — rayon 3,5\"). Toutes les associations sont conscientes du "
     "mouvement propre.")
tbl(story,
    ['Mesure', 'Valeur', 'Fichier'],
    [
        ["Candidates recoupées (3 086 + 28 et 15 inclus)", "<b>251</b>", "byw_spherex_dr1_empilement.csv"],
        ["… dans le catalogue de recherche (types T4-Y1)", "<b>123</b> (123/123 confirmées par désignation)", "idem"],
        ["… dans la liste des naines connues (récupérations)", "<b>127</b> — toutes à désignation BYW26/CWISE : <b>zéro doublon externe</b>", "idem"],
        ["… dans SUDA", "1", "idem"],
        ["Candidates typées Y0/Y1 (basse résolution, avertissement des auteurs)", "<b>12</b> : J025232, J062038, J094402, J113556, J114242, J164910, J181134, J205339, J212520, J221713 + J162509 et J194325 (déjà documentées)", "idem + JSON"],
        ["Confirmations de mouvement gagnées (pm_sig Cepeda 5,3 et 2,3)", "2 (J114242, J113556 — sans mouvement confirmé côté catalogue)", "JSON tour14"],
        ["Spectres SPHEREx 102 canaux livrés", "<b>123</b>", "byw_spherex_spectres_recoupes/"],
        ["Voie A Cycle 7 recoupée", "2/15 — l'exception documentée J162509 et sa jumelle J194325 ; <b>le reste de la liste est intact</b>", "idem"],
        ["Trio DDT avec spectre gratuit", "<b>0</b> — J194046, J181011, J195303 sans type public", "idem"],
    ],
    [0.44, 0.36, 0.20])
para(story,
     "<b>Validation du phototypage.</b> Les écarts « type SPHEREx − phototype du "
     "projet » (n = 123) ont pour médiane <b>+0,5 sous-type</b> ; 80/123 dans "
     "±1, 108/123 dans ±2, 15 au-delà — l'anecdote Honaker (J110428 : L3 au "
     "spectre contre L6 en phototype, n = 1) devient une statistique de bord "
     "T/Y. Les types SPHEREx Y0/Y1 sont basse résolution (R ≈ 40-100) : "
     "l'avertissement des auteurs (le typage surestime les Y) s'applique — ces "
     "12 candidates sont un vivrier à confirmer par spectroscopie, pas des "
     "découvertes.")

# ------------------------------------------------------- 4. Euclid
para(story, "4. Empilement 2 — Euclid (base Q1)", 'h1')
para(story,
     "<b>Méthode.</b> Pré-filtre géométrique des 3 086 positions sur les "
     "empreintes Q1 (EDF-N/S/F), propagation PM à l'époque Q1 (~2024,0), "
     "recoupement contre Žerjal+ 2026 (5 306) et Mohandasan+ 2026 (201) à 3\", "
     "puis cônes de 8\" dans le catalogue fusionné EDF-N (II/388/mer1) avec "
     "diagnostics morphologiques et densité locale. Résultat central : <b>62 "
     "candidates dans l'empreinte</b> (49 EDF-S, 10 EDF-F, 3 EDF-N), dont "
     "J181011 — et <b>0/62</b> dans les deux catalogues UCD (plus proche entrée "
     "Žerjal : 83\"). Les recherches UCD photométriques d'Euclid ne reprennent "
     "pas nos mobiles, même brillants : la fenêtre de nouveauté du dossier DDT "
     "(relais des relevés, rapport § 10.7) en sort renforcée.")
tbl(story,
    ['Mesure', 'Valeur'],
    [
        ["Empreinte Q1 sur nos candidates", "62 (49 EDF-S · 10 EDF-F · 3 EDF-N ; dont 1 W2-only : J181011)"],
        ["Recoupements Žerjal+ 2026 / Mohandasan+ 2026", "<b>0/62</b> — pipelines UCD aveugles à nos movers"],
        ["Couverture effective II/388/mer1 (EDF-N)", "J181011 seule ; J172403 et J182341 hors emprise (cônes vides à 30\")"],
        ["Contrepartie J181011", "0,76\" de la position prédite 2024 ; ponctuelle (Diffmu −1,31) ; "
         "VIS non détectée (> ~27 AB) ; Y 24,33 / J 22,96 / H 23,58 AB"],
        ["Test SED (gabarits moyens Cepeda, échelle W2 AB 20,26)", "Y conforme à Y0-Y1 à +0,08 mag ; J/H en excès 0,7-0,9 ; gabarit T9 : écarts +1,5/+0,6/+0,6"],
        ["Trajectoire PM", "résidu hors trajectoire 0,73\" (≈ 1,8σ CatWISE×Euclid) ; époque impliquée 2023,3 = visites Q1 EDF-N"],
        ["Alignement fortuit", "~7 % sous 0,75\" (densité locale 0,04 source/arcsec²)"],
        ["Statut", "<b>PISTE, sans statut de preuve</b> — l'hypothèse d'un objet de fond (dropout à grand z) n'est pas exclue par les seules couleurs ; seule la spectroscopie tranche (cap maintenu)"],
    ],
    [0.40, 0.60])

# ------------------------------------------------------- 5. NEOWISE
para(story, "5. Empilement 3 — NEOWISE (paire d'époques WISE)", 'h1')
para(story,
     "<b>Méthode.</b> IRSA (single-exposure 2014-2024) restant muet, l'empilement "
     "exécutable empile AllWISE (II/328, époque 2010,66) sur CatWISE2020 "
     "(2015,40) pour les 163 cibles prioritaires (28 W2-only + 15 métallicité + "
     "top-120 spectroscopique) : positions reculées de 4,74 ans par les PM de la "
     "Table 1, cônes de 12\", seuil de fiabilité 2,5\" (au-delà : voisin de fond "
     "fortuit).")
tbl(story,
    ['Mesure', 'Valeur'],
    [
        ["Matches fiables ≤ 2,5\"", "<b>129</b> / 163 (22 voisins de fond exclus ; 12 non détectées à l'époque 2010,66)"],
        ["W2-only avec ancre 2010,66", "<b>8</b> : J010951, J011840, J014622, J024615, J031957, J065229, J133303, J181011"],
        ["Cas J181011", "0,56\" de la position reculée ; W2 17,15 contre 16,92 CatWISE (ΔW2 +0,23) — confirmation précoce indépendante du mobile"],
        ["Cas J194046 / J195303 (trio DDT)", "non détectées à l'époque 2010,66 — cohérent avec W2 16,3-16,6 près de la limite AllWISE"],
        ["Stabilité inter-époques", "ΔW2 médiane <b>−0,03</b> (MAD 0,04) — les budgets ETC/DDT reposent sur des flux calmes"],
        ["Cas consignés pour vérification (pas des résultats)", "J004151 (−0,65) ; J162600 (+1,16) — variabilité possible ou confusion"],
        ["Mise en garde", "les colonnes pmRA/pmDE d'AllWISE sont non fiables pour ces sources faibles et mobiles (valeurs absurdes 0,8-3,7\"/an, PSF étalée) — le test valable est la cohérence position/PM, qui passe"],
    ],
    [0.40, 0.60])

# ------------------------------------------------------- 6. Implications
para(story, "6. Implications pour les dossiers d'observation", 'h1')
para(story,
     "<b>(i)</b> Aucune cible clé n'a été préemptée : le trio DDT n'a pas de "
     "spectre public, et la voie A ne perd que l'exception déjà documentée et sa "
     "jumelle. <b>(ii)</b> Le rendement recalibré du 12e tour reste l'étalon — "
     "les types SPHEREx Y0/Y1 basse résolution portent l'avertissement de leurs "
     "auteurs ; ils ne changent pas la liste Cycle 7. <b>(iii)</b> La file Y du "
     "catalogue s'étoffe de 12 candidates basse résolution à confirmer : un "
     "vivrier pour les cycles futurs. <b>(iv)</b> L'argument DDT « fenêtre qui "
     "se referme » gagne deux appuis empiriques : les pipelines UCD d'Euclid "
     "sont aveugles à nos movers (0/62), et J181011 présente dans EDF-N une "
     "piste de contrepartie conforme à l'hypothèse Y — que seul un spectre "
     "tranchera. <b>(v)</b> La stabilité inter-époques des flux conforte les "
     "temps de pose calculés pour le Cycle 7 et la DDT.")

# ------------------------------------------------------- 7. Livrables
story.append(PageBreak())
para(story, "7. Livrables et reproduction", 'h1')
tbl(story,
    ['Livrable', 'Contenu'],
    [
        ["byw_spherex_dr1_empilement.csv", "3 086 lignes : chaque candidate, son recoupement, source, type SPHEREx, séparation, drapeaux voie A / top-120 / UltraCoolSheet"],
        ["byw_spherex_spectres_recoupes/", "123 spectres SPHEREx 102 canaux (µJy) des candidates recoupées"],
        ["byw_euclid_q1_empilement.csv", "62 candidates dans l'empreinte Q1 : champ, positions propagées, recoupements, contrepartie EDF-N"],
        ["byw_allwise_empilement.csv", "163 cibles : photométrie AllWISE 2010,66, statut du match, ΔW2"],
        ["graphiques/18_empilements_science_gratuite.png", "figure 18 (A/B/C) intégrée au rapport § 10.11"],
        ["rapport_backyard_worlds_analyse.pdf", "36 p. — NOUVEAU § 10.11 « Quatorzième session : les empilements » + figure 18 + références (Mohandasan+ 2026, II/388, AllWISE)"],
        ["scripts tour14_*.py", "probe_archives, decouverte, vizier_tables, vizier_fetch, empilement_spherex, empilement_euclid, empilement_neowise, figure, journal — rejouent l'intégralité depuis les CSV et les archives"],
        ["data/tour14_*.json", "sondes d'accès, tables VizieR, stats des trois empilements"],
        ["Cette note", "journal_empilements_science_gratuite_2026-12-16.pdf"],
    ],
    [0.34, 0.66])
para(story,
     "<b>Limites inscrites au journal.</b> La pile NEOWISE complète 2014-2024, "
     "les champs EDF-S/EDF-F d'Euclid et le catalogue spectroscopique DR1 de "
     "Dominguez-Tagle+ 2026 attendent des portes accessibles (IRSA, archive ESA, "
     "dépôt des auteurs) : à re-sonder à la prochaine session. Les types SPHEREx "
     "de Y0/Y1 restent soumis à l'avertissement de basse résolution ; la "
     "contrepartie Euclid de J181011 reste une piste — aucun de ces résultats ne "
     "remplace la spectroscopie, cap maintenu.")

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=MARGIN + 0.35 * cm, bottomMargin=MARGIN,
                        title="Empilements science gratuite — journal du 16/12/2026",
                        author='Alexis Lopez (analyse assistée Z.ai)', creator='Z.ai',
                        subject="Backyard Worlds: Planet 9 — empilements SPHEREx DR1 / Euclid Q1 / NEOWISE")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK :', OUT)
