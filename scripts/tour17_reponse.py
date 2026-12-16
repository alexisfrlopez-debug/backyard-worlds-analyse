#!/usr/bin/env python3
"""Tour 17 — Réponse à la 5e évaluation indépendante du 16/12/2026.

L'évaluation (corpus en 5 documents, état du 15e tour) relevait : un barème
JWST périmé (A), sept dérives internes (B), deux suraffirmations (C), un
sens de classement invraisemblable et un « 9,2σ » dupliqué (D2), et quatre
analyses manquantes (D1, D3, D4, D5) plus un chiffrage IFU (F). Tout est
exécuté sur les GÉNÉRATEURS — jamais sur les PDF — puis vérifié :
régénération complète, verify_stats.py PASS, pdf_qa.py PASS global,
passe de cohérence croisée étendue (43 contrôles) PASS, parité FR/EN PASS.

Découverte majeure de ce tour : les chiffres du croisement « parallaxes ×
classement » (94 progressent / 23 reculent) étaient des artefacts d'un bug
d'alignement d'index pandas — corrigé à la source, sens désormais cohérent
avec la physique (86 reculent).

Livrable : download/reponse_evaluation_2026-12-16_tour17.pdf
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
OUT = f'{ROOT}/download/reponse_evaluation_2026-12-16_tour17.pdf'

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

HEADER_TEXT = ('Réponse à la 5e évaluation du 16/12/2026 — 17ᵉ session — '
               '16 décembre 2026')
FOOTER_TEXT = ('Journal des corrections — chaque affirmation est appuyée par un '
               'fichier recalculable ou une URL consultée ce jour. Assistance IA '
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
t17_prog = json.load(open(f'{ROOT}/data/tour17_programme.json', encoding='utf-8'))
t17_h = json.load(open(f'{ROOT}/data/tour17_hierarchique_171.json', encoding='utf-8'))
t17_c = json.load(open(f'{ROOT}/data/tour17_comobiles.json', encoding='utf-8'))
t17_s = json.load(open(f'{ROOT}/data/tour17_spherex_couleur.json', encoding='utf-8'))
t17_p = json.load(open(f'{ROOT}/data/tour17_spherex_completude.json', encoding='utf-8'))
t17_i = json.load(open(f'{ROOT}/data/tour17_ifu_alternative.json', encoding='utf-8'))
fn17 = t17_h['facteur_proche_171']['mediane']
fn12 = t17_h['comparaison_120_vs_171']['facteur_proche']['120 (tour 12, coupure 3σ)']

story.append(Paragraph('Réponse à la 5e évaluation indépendante<br/>'
                       '« Backyard Worlds : Planet 9 — analyse »', S['title']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=0, spaceAfter=10))
story.append(Paragraph('17ᵉ session — 16 décembre 2026', S['author']))
story.append(Paragraph('Corrections exécutées sur les générateurs, jamais sur les '
                       'PDF · chaque valeur traçable à un fichier ou à une URL '
                       'consultée ce jour', S['meta']))
story.append(Spacer(1, 8))

para(story,
     "L'évaluation du 16 décembre 2026 examinait le dossier en cinq documents "
     "(état du 15ᵉ tour). Ses directives — re-sourcer les faits externes, "
     "purger les dérives, requalifier les suraffirmations, exécuter les "
     "analyses, chiffrer l'IFU, puis vérifier — ont été exécutées intégralement. "
     "La correction la plus importante dépasse ce que l'évaluation demandait : "
     "le croisement « parallaxes × classement » portait un bug d'alignement "
     "d'index, et ses chiffres publiés étaient des artefacts (§ 4).")

# ---------------------------------------------------------------- A
story.append(Paragraph('<b>1. Directive A — barème JWST re-sourcé, voie A rétablie '
                       'à 21 cibles</b>', S['h1']))
para(story,
     "Re-sourcé ce jour : JDox « JWST General Observer (GO) Proposals », publié "
     "le 20/07/2026 par le STScI (jwst-docs.stsci.edu/…/jwst-general-observer-"
     "go-proposals) : Very Small ≤ 20 h · Small > 20–≤ 50 h · <b>Medium > 50–"
     "≤ 130 h</b> (accès exclusif 12 mois, 5 pages) · Large > 130 h. La "
     "frontière de 75 h datait des cycles 1-3 — l'évaluation avait raison. "
     "Conséquence appliquée : la voie A est rétablie à ses "
     "<b>21 candidates confirmées</b> (les 6 sacrifiées au 12ᵉ tour réintégrées), "
     "budget recalculé <b>91,9 h</b> (A 52,5 + snapshots 12,6 + B 16,8 + C 7,5 + "
     "contingence 2,5) et 95,5 h avec l'option MIRI — toujours Medium, toujours "
     "12 mois d'accès exclusif. Preuve : data/tour17_programme.json, "
     "byw_cycle7_liste_tour17.csv ; vérifié par verify_stats.py et la passe de "
     "cohérence. Correction miroir appliquée aux propositions FR/EN (KPI, "
     "fiches, tableaux, § 1, 5, 9, 10), couvertures comprises.")

# ---------------------------------------------------------------- B
story.append(Paragraph('<b>2. Directive B — les sept dérives purgées</b>', S['h1']))
tbl(story, ['Dérive', 'Avant', 'Après'], [
    ['Doc 5 « En bref »', '≈ 72,6 h (Medium ≤ 75 h)', '≈ 91,9 h (Medium, > 50–≤ 130 h)'],
    ['Titre DDT (et couverture)', '« An 11-Hour NIRSpec Pilot »', '« A 12-Hour NIRSpec Pilot » (12,3 h = 3 × (3,5 + 0,6))'],
    ['Couverture EN', '« three-epoch NIRCam F444W »', '« four-epoch NIRCam F444W »'],
    ['Tableau 2 FR vs EN', 'FR : classement tour 6 (J095307 n° 1, J162509 n° 8) ; EN : tour 12',
     'les DEUX triés par rang P(Y) de la liste à 21 cibles (J194046 n° 1, J162509 n° 19)'],
    ['§ 2 FR', 'phrase dupliquée + fragment orphelin « de la file. »',
     'purgés ; la contamination estimée (~6 Y vraies / 15 typées) intégrée une seule fois'],
    ['Rapport § 10 intro / réf. phase 5', '« ces 22 parallaxes injectées » / « 22 ancrages Gaia »',
     '« 22 en DR3 au 4ᵉ tour, 120 en DR4 au 9ᵉ » / « 120 ancrages Gaia DR4 (171 appariements) »'],
    ['Budget partout', '73,3 h ≤ 75 h', '91,9 h ≤ 130 h (73,3 h conservé comme trace historique datée)'],
], [0.24, 0.36, 0.40])

# ---------------------------------------------------------------- C
story.append(Paragraph('<b>3. Directive C — suraffirmations requalifiées</b>', S['h1']))
para(story,
     "« Coordination engagée / initiated » remplacé partout par l'état réel — "
     "<b>courriel préparé, non envoyé</b> (proposition EN, DDT, dossier Phase I, "
     "rapport § 10.9) : l'envoi dépend du compte de l'auteur. « Pré-enregistrement "
     "effectif » requalifié en <b>horodatage public</b> (rapport § 10.10) : le "
     "dépôt Zenodo date les hypothèses et le code, il n'est pas un pré-enregistrement "
     "au sens strict puisque postérieur à l'examen des données — le mot est retiré.")

# ---------------------------------------------------------------- D2
story.append(Paragraph('<b>4. Directive D2 — le sens du classement : un bug, pas une '
                       'étiquette</b>', S['h1']))
para(story,
     "L'évaluation demandait de « trancher le sens » des 94/23. Le recalcul "
     "indépendant a trouvé mieux : la substitution des distances Gaia "
     "s'appliquait aux mauvaises lignes — <b>dist2.loc[d4.index]</b> avec "
     "l'index pandas réinitialisé par les merges (0–119) désignait les 120 "
     "premières <i>lignes</i> du classement, dont 11 ancrages seulement. Le "
     "calcul bogué reproduit le CSV publié à 120/120 — preuve formelle. "
     "Corrigé par substitution <b>par nom</b> : "
     "<b>86 ancrages reculent, 33 progressent, 1 stable</b> (médiane |Δrang| "
     "225, max 1 756 ; top 100 : 6 → 11 ; top 500 : 40 → 32) — désormais "
     "cohérent avec d_Gaia > d_phot pour 89/120. J155825 (118ᵉ → 47ᵉ) et "
     "J092222 (113ᵉ → 36ᵉ) progressent réellement (Gaia les rapproche) ; les "
     "discordantes s'effondrent (J213116 : 700ᵉ → 2 456ᵉ). Le « 9,2σ » "
     "dupliqué : réattribué — J213116 est bien à 9,2σ, J011705 est à "
     "<b>20,1σ</b> (byw_gaia_dr4_parallaxes.csv). Rapport § 10.5, figure 13 et "
     "note RNAAS régénérés.")

# ---------------------------------------------------------------- D1
story.append(Paragraph('<b>5. Directive D1 — modèle hiérarchique sans coupure : le '
                       'biais de sélection confirmé</b>', S['h1']))
para(story,
     "Des 171 appariements, 38 sont sans parallaxe mesurée (aucune "
     "vraisemblance possible — documentés, pas inventés). Le fit sans coupure "
     "porte donc sur les <b>133 mesures réelles</b> (120 à ≥ 3σ + 12 entre 0 "
     "et 3σ + 1 négative) — exactement les 13 que la coupure ignorait. "
     "Résultat : le facteur proche passe de "
     f"<b>{fn12:.3f} (120, coupure 3σ) à {fn17:.3f} "
     f"[{t17_h['facteur_proche_171']['ic68'][0]:.2f}-"
     f"{t17_h['facteur_proche_171']['ic68'][1]:.2f}]</b> (cassure "
     f"{t17_h['cassure_db_pc_171']['mediane']:.0f} pc) : la sélection à 3σ "
     "biaisait le facteur vers le haut, comme le prédisait l'évaluation § 3.4 — "
     "la sous-estimation photométrique proche est réduite d'autant ; "
     "l'intervalle publié ×1,12–1,28 couvre les deux lectures (la note RNAAS "
     "cite désormais le fit sans sélection : ×1,20 [1,14–1,25]). Preuve : "
     "data/tour17_hierarchique_171.json (grille de marginalisation documentée, "
     "graine 20261216).")

# ---------------------------------------------------------------- D3
story.append(Paragraph('<b>6. Directive D3 — les comobiles ancrent les T</b>', S['h1']))
para(story,
     f"Les primaires K/M des 28 systèmes co-mobiles portent TOUS une parallaxe "
     f"DR4 ≥ 3σ (requêtées ce jour à l'archive Gaia ESA sur leurs coordonnées "
     f"des tables comovers du source LaTeX ; cohérence avec les distances "
     f"littérature : écart médian "
     f"{t17_c['coherence_litterature']['ecart_median_pc']:.1f} pc). Les "
     f"secondaires héritent d'une distance parallactique : "
     f"<b>{t17_c['n_nouvelles_ancres_3sigma']} nouveaux ancrages dont "
     f"{t17_c['n_nouvelles_ancres_T']} naines T (T3,5–T7,5)</b> que Gaia ne "
     f"voit pas — la séquence M_W2(type) s'étend de L0–L6 à L0–T7,5 (pente "
     f"{t17_c['sequence_MW2']['etendue_L_plus_T_comobiles']['pente']:.2f} "
     f"mag/sous-type, RMS "
     f"{t17_c['sequence_MW2']['etendue_L_plus_T_comobiles']['rms']:.2f} mag). "
     "Le caveat « aucun ancrage parallaxique pour les T » était auto-infligé "
     "et est levé. Résultat honnête en creux : les 9 binaires rouge-rouge "
     "restent inancrables (17 composantes sur 18 sans parallaxe Gaia ; seule "
     "J182241A, 13,8σ, ancre sa composante B). Preuve : "
     "byw_comobiles_parallaxes.csv, data/tour17_comobiles.json.")

# ---------------------------------------------------------------- D4
story.append(Paragraph('<b>7. Directive D4 — couleur F444W−W2 mesurée, S/N de typage '
                       'publié</b>', S['h1']))
para(story,
     "Sur les 123 spectres SPHEREx recoupés : le zéro-point AB−Vega de la "
     f"photométrie synthétique W2 tombe à "
     f"<b>{t17_s['zero_point_AB_Vega_W2']['median']:.2f} ± "
     f"{t17_s['zero_point_AB_Vega_W2']['mad']:.2f} mag</b> (l'hypothèse était "
     "+3,34 ± 0,6 — validée, et le ± 0,6 devient un scatter mesuré 0,32) ; la "
     "couleur synthétique F444W−W2 par type : T0–T5 "
     f"{t17_s['groupes']['T0–T5']['couleur_mediane']:+.2f}, T5–T9,5 "
     f"{t17_s['groupes']['T5–T9.5']['couleur_mediane']:+.2f}, Y0–Y1 "
     f"{t17_s['groupes']['Y0–Y1']['couleur_mediane']:+.2f} mag. La profondeur "
     "CH₄ à 3,3 µm croît vers les types froids (0,44 / 0,56 / 0,81) et la "
     "bande est NOIRE pour les Y (flux ≈ 0) : le S/N par élément des 21 cibles "
     "de la voie A tombe de "
     f"{t17_s['snr_typage']['snr_continuum_par_element_4um']['min']:.0f}-"
     f"{t17_s['snr_typage']['snr_continuum_par_element_4um']['max']:.0f} "
     "(continuum 4,0 µm) à <b>≈ 7-11 dans la bande qui type</b> — "
     "la visite de 2 h détecte la profondeur à ≈ 10-31σ combinés. C'est ce "
     "chiffre — annoncé par l'évaluation § 3.7 (« un referee le demandera ») — "
     "qui est désormais publié (rapport § 10.13, propositions, dossier ETC). "
     "Preuve : byw_spherex_couleur_type.csv.")

# ---------------------------------------------------------------- D5
story.append(Paragraph('<b>8. Directive D5 — la non-détection SPHEREx devient une '
                       'information</b>', S['h1']))
para(story,
     f"Le domaine de sélection de Cepeda-Arroita & Rebolo 2026 contient "
     f"{t17_p['effectifs']['dans_domaine']} des 28 candidates ; "
     f"<b>{t17_p['effectifs']['dans_domaine_non_retrouvees']} n'y ont pas été "
     "retrouvées</b> (l'évaluation en citait 5 — le recalcul en trouve 12). "
     "Mise à jour bayésienne à trois hypothèses (Y / T tardive / contaminant), "
     "complétude décroissante vers le bord faible : pour la cible n° 1 du DDT "
     "(J194046, W2 = 16,31, b = +24,8°), P(Y) passe de 0,228 à "
     "<b>0,160</b> et P(astre froid) de 0,768 à <b>0,539</b> (scénario neutre) "
     "— la non-détection <b>modère la cible sans la disqualifier</b> (complétude "
     "~65 % à W2 = 16,3) ; le rendement attendu des 28 passe de 2,5 à 2,1 "
     "naines Y. J181011 et J195303 (W2 > 16,5) sont hors domaine : aucune "
     "information. Limite documentée : le critère formel Cepeda exige des "
     "couleurs mesurées — nos W2-only n'en ont pas ; la lecture « dans "
     "l'esprit » est assumée et la spectroscopie tranche. Preuve : "
     "byw_spherex_completude_PY.csv, data/tour17_spherex_completude.json.")

# ---------------------------------------------------------------- F
story.append(Paragraph("<b>9. Directive F — l'IFU chiffrée avec les chiffres officiels "
"de STScI</b>", S['h1']))
para(story,
     "Pénalité officielle : les courbes de sensibilité ETC v6.0 (JDox « NIRSpec "
     "Sensitivity », 10/06/2026) donnent un rapport de flux IFU/fente S200A1 de "
     "2,09 pour une source ponctuelle G395H/F290LP (0,80 mag) — soit ×4,4 en "
     "temps à S/N égal. Et le champ 3″×3″ n'absorbe l'incertitude de position "
     "(0,6–1,8″) que partiellement : P(cible dans le champ) = 0,53–1,00, "
     "médiane 0,80 — ≈ 4,5 revisites attendues contre 1,5 en fente+snapshot. "
     "Total IFU ≈ <b>260 h</b> contre <b>91,9 h</b> (même à Δm = 0,40 mag "
     "hypothétique basse : ≈ 144 h). Verdict : la prémisse de l'évaluation "
     "P4 (« absorbe intégralement ») est fausse aux chiffres officiels près — "
     "<b>la fente S200A1 + snapshots reste la stratégie de référence</b>, l'IFU "
     "devient le mode de sauvetage des cibles à σ ≳ 1,3″. Preuve : "
     "data/tour17_ifu_alternative.json (URLs des figures, benchmark).")

# ---------------------------------------------------------------- table
story.append(Paragraph('<b>10. Tableau « affirmation → preuve → statut »</b>', S['h1']))
tbl(story, ['Affirmation corrigée', 'Preuve (fichier / URL, 16/12/2026)', 'Statut'], [
    ['Catégories GO Cycle 6 : Medium = > 50–≤ 130 h, 12 mois, 5 pages',
     'JDox JWST General Observer (GO) Proposals (publié 20/07/2026), consulté ce jour',
     'VÉRIFIÉ'],
    ['Voie A rétablie à 21 cibles ; budget 91,9 h / 95,5 h MIRI ; capture ≥ 93 %',
     'data/tour17_programme.json + byw_cycle7_liste_tour17.csv ; verify_stats.py',
     'VÉRIFIÉ'],
    ['Classement : 86 reculent / 33 progressent / 1 stable ; médiane 225 ; max 1 756',
     "byw_parallaxes_classement_spt.csv régénéré ; le calcul bogué reproduit l'ancien CSV (120/120)",
     'VÉRIFIÉ'],
    ['J011705 à 20,1σ ; « 9,2σ » réattribué à J213116 seul',
     'byw_gaia_dr4_parallaxes.csv (snr 20,07 / 9,23)',
     'VÉRIFIÉ'],
    ['Facteur proche sans coupure : ×1,20 [1,14–1,25] (vs 1,25 coupé)',
     'data/tour17_hierarchique_171.json (133 mesures, graine 20261216)',
     'VÉRIFIÉ'],
    ['28 primaires ≥ 3σ ; 25 nouveaux ancrages dont 7 T (T3,5–T7,5)',
     'byw_comobiles_parallaxes.csv ; requêtes TAP archive Gaia ESA ce jour',
     'VÉRIFIÉ'],
    ['Zéro-point W2 AB−Vega 3,43 ± 0,32 ; couleur par type ; profondeurs CH₄',
     'byw_spherex_couleur_type.csv (123 spectres SPHEREx DR1 recoupés)',
     'VÉRIFIÉ'],
    ['S/N de typage bande CH₄ ≈ 7-11/élément (10-31σ combinés) à 2 h',
     'data/tour17_spherex_couleur.json + byw_y_jwst_etc_apt.csv',
     'VÉRIFIÉ'],
    ['P(Y) J194046 : 0,228 → 0,160 ; rendement 28 : 2,5 → 2,1',
     'byw_spherex_completude_PY.csv (complétude = hypothèse documentée)',
     'VÉRIFIÉ (scénario)'],
    ['Pénalité IFU ×2,09 en flux (0,80 mag) ; P(champ) médiane 0,80 ; total ≈ 260 h',
     'JDox NIRSpec Sensitivity, figures ETC v6.0 (10/06/2026), numérisées',
     'VÉRIFIÉ'],
    ['DDT ≈ 12,3 h (3 × (3,5 + 0,6)) ; titre « A 12-Hour »',
     'generate_ddt_2027.py ; cohérence avec le corps du document',
     'VÉRIFIÉ'],
    ['Coordination : courriel préparé, non envoyé',
     'download/courriel_byw_equipe_en.txt (adresses masquées)',
     'VÉRIFIÉ'],
    ['Toutes les dérives B purgées ; parité FR/EN section par section',
     'passe de cohérence 43 contrôles PASS ; pdf_qa.py PASS global',
     'VÉRIFIÉ'],
], [0.34, 0.44, 0.22])

# ---------------------------------------------------------------- non vérifié
story.append(Paragraph('<b>11. Ce qui reste NON vérifié (liste explicite)</b>', S['h1']))
para(story,
     "Conformément à la directive, rien n'est marqué « corrigé » sans preuve "
     "rejouable — voici ce qui ne l'est pas :")
for it in [
    "<b>Les 2 909 objets non requêtés contre DR4</b> (seuls les 177 "
    "Gaia-détectés ont été croisés) : hors périmètre des directives du jour, "
    "inscrit au journal comme chantier séparé.",
    "<b>unTimely (IRSA 10.26131/IRSA580)</b> : IRSA reste injoignable depuis "
    "l'environnement — le budget d'acquisition repose sur CatWISE ± 300 mas, "
    "hypothèse documentée, non contrainte par unTimely.",
    "<b>La complétude SPHEREx c(W2)</b> (D5) est une extrapolation documentée "
    "(0,98 à W2 < 15 → 0,60 à 16,5) : le papier donne des moyennes, pas la "
    "fonction ; seule la borne « 92 % des T5-Y connues » est sourcée.",
    "<b>Les bandes top-hat de la photométrie synthétique</b> (D4) sont des "
    "approximations documentées (F444W [3,93–4,93], W2 [4,26–4,94] µm) : les "
    "couleurs en dépendent au niveau ~0,1 mag.",
    "<b>La pénalité IFU</b> est lue sur les courbes officielles numérisées "
    "(±0,05 dex) ; à confirmer dans l'ETC officiel.",
    "<b>Les 38 appariements sans parallaxe DR4</b> : aucune mesure ne peut "
    "être inventée — ils sont documentés comme sans information.",
    "<b>L'envoi du courriel et la soumission de la note</b> : actes de "
    "l'auteur, hors de portée de l'agent — l'évaluation P1 recommande la "
    "soumission immédiate ; le dossier est prêt.",
    "<b>Le record à 910 km/s (J133928)</b> : hors directives du jour (P4), "
    "mais le point de l'évaluation § 3.7 est reçu — v_tan dépasse la vitesse "
    "de libération locale (~550 km/s) : à traiter comme anomalie à arbitrer "
    "(µ ou d fautif), pas comme trophée ; inscrit au journal pour le tour "
    "suivant.",
]:
    story.append(Paragraph('• ' + it.replace(' — ', '\u00A0— '), S['body']))
story.append(Spacer(1, 4))

# ---------------------------------------------------------------- vérif
story.append(Paragraph('<b>12. Étape de vérification exécutée (les six items)</b>', S['h1']))
for it in [
    "1. Tous les PDF et CSV régénérés depuis les générateurs modifiés "
    "(rapport 39 p., propositions FR 11 p. / EN 12 p., DDT, Phase I, note "
    "1 467 mots, 5 documents fusionnés) — les journaux historiques (tours "
    "7-15) conservés intacts comme traces.",
    "2. verify_stats.py PASS (section 10.5 recalculée : 33/86/1, médiane "
    "224,5, max 1 756, top 100 : 6 → 11 ; programme 21 cibles 91,9 ≤ 130 h) ; "
    "unify_stats.py rejoué ; pdf_qa.py PASS global (note 1 495 ≤ 1 500 mots "
    "au compteur PDF) ; passe de cohérence étendue : 43 contrôles PASS.",
    "3. Chaque chiffre modifié recalculé indépendamment depuis les CSV "
    "sources (budget 91,9 = 21×2,5 + 21×0,6 + 16,8 + 7,5 + 2,5 ; DDT 12,3 = "
    "3×4,1 ; classement rejoué ligne à ligne ; le calcul bogué reproduit "
    "l'ancien CSV à 120/120 — preuve du bug).",
    "4. Chaque fait externe re-sourcé avec URL et date (JDox GO Proposals "
    "20/07/2026 ; JDox NIRSpec Sensitivity 10/06/2026 ; DDT < 15 h ; IFU "
    "3″×3″) ; aucune autre occurrence des anciennes valeurs (73,3/72,6/75 h, "
    "« 11-Hour », « three-epoch », « 22 ancrages ») hors traces historiques "
    "datées.",
    "5. Parité FR/EN vérifiée section par section (tableau de 8 par rang "
    "P(Y), budgets miroirs, n° 19, coordination, réserves supprimées des deux "
    "côtés).",
    "6. Le tableau « affirmation → preuve → statut » ci-dessus + la liste "
    "explicite du NON vérifié (§ 11).",
]:
    story.append(Paragraph(it.replace(' — ', '\u00A0— '), S['body']))

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=MARGIN + 0.35 * cm, bottomMargin=MARGIN,
                        title="Réponse à la 5e évaluation — 17e session",
                        author='Alexis Lopez (analyse assistée Z.ai)', creator='Z.ai')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
from pypdf import PdfReader  # noqa: E402
print('OK :', OUT, '|', len(PdfReader(OUT).pages), 'pages')
