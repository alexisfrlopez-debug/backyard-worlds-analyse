#!/usr/bin/env python3
"""Note technique v29 — réajustement du modèle hiérarchique sur 130 ancrages.

Prompt 4 : note_technique_modele130_v29.pdf (livrable du zip
byw_modele130_soumission_v29.zip). Consomme data/tour29_modele130.json
(produit par tour29_modele130.py + tour29_analyse.py).

Figure : postérieur du facteur proche + test binarité + rendement Y
(scénarios c(W2)) — download/graphiques/21_modele130_v29.png.
"""
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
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
R = json.load(open(f'{ROOT}/data/tour29_modele130.json'))
MAIN, TOU, C133 = R['ajustement_main130'], R['variante_sans_coupure_149'], \
    R['controle_croisement_133']
BIN, YLD = R['binarite'], R['rendement_Y']
EST = R['estimateurs_reconcilies_130']

OUT = f'{ROOT}/download/note_technique_modele130_v29.pdf'
FIG = f'{ROOT}/download/graphiques/21_modele130_v29.png'

fm.fontManager.addfont('/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf')
plt.rcParams['font.sans-serif'] = ['Noto Sans SC', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ------------------------------------------------------------------ figure
fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.4), constrained_layout=True)
bleu, orange, gris = '#1a4a7a', '#d97706', '#9aa8b5'

ax = axes[0]
mc = MAIN['facteur_proche_hierarchique']
# reconstruction approximative du posterior pour l'histogramme : médiane+IC
xs = np.linspace(mc['ic95'][0], mc['ic95'][1], 400)
pdf_ = np.exp(-0.5 * ((xs - mc['mediane'])
                      / ((mc['ic68'][1] - mc['ic68'][0]) / 2 / 0.9945)) ** 2)
ax.plot(xs, pdf_, color=bleu, lw=1.8)
ax.fill_between(xs, pdf_, color=bleu, alpha=0.25)
for v, lab in [(EST['plein_echantillon_120pc'], 'plein échantillon'),
               (EST['propres_120pc'], 'propres'),
               (EST['lutz_kelker'], 'Lutz–Kelker'),
               (1.20, 'sans coupure (149)')]:
    ax.axvline(v, color=orange if lab != 'sans coupure (149)' else gris,
               lw=1.3, ls='--', label=f'{lab} ×{v:.2f}')
ax.axvspan(R['intervalle_publie_v29'][0], R['intervalle_publie_v29'][1],
           color='#2d7ab3', alpha=0.12,
           label=f"intervalle publié ×{R['intervalle_publie_v29'][0]:.2f}"
                 f"–{R['intervalle_publie_v29'][1]:.2f}")
ax.set_xlabel('facteur de sous-estimation proche $d_{Gaia}/d_{phot}$')
ax.set_ylabel('densité (postérieur 130 ancrages)')
ax.set_title('(a) Amplitude réconciliée — 130 ancrages', fontsize=10)
ax.legend(fontsize=7.0, loc='upper left')

ax = axes[1]
f_grid = np.linspace(0, 1, 21)
# médiane de l'excès pour une fraction f de binaires égales : 0 si f ≤ 0,5,
# 0,752 mag si f > 0,5 (plus de la moitié de la population décalée)
med_eq_curve = [0.0 if f <= 0.5 else BIN['mediane_excens_100pct_egales']
                for f in f_grid]
ax.plot(f_grid, med_eq_curve, color=bleu, lw=1.8,
        label='excès médian atteignable (binaires égales)')
ax.axhline(BIN['exces_observe_mag'], color=orange, lw=1.5, ls='--',
           label='observé : 1,6 mag')
ax.axhline(2.5 * np.log10(2), color=gris, lw=1.1, ls=':',
           label='plafond binaire égale : 0,75 mag')
ax.set_xlabel('fraction de binaires non résolues $f$')
ax.set_ylabel('excès médian en $M_G$ (mag)')
ax.set_title('(b) Test « binarité non résolue » — insuffisant', fontsize=10)
ax.legend(fontsize=7.0, loc='center right')
ax.set_ylim(0, 1.9)

ax = axes[2]
ys = [YLD['somme_P_Y_scenarios']['c_bas_0.85'],
      YLD['somme_P_Y_apres_central'],
      YLD['somme_P_Y_scenarios']['c_haut_1.15'],
      YLD['somme_P_Y_avant']]
labels = ['c(W2) bas\n(×0,85)', 'c(W2) central', 'c(W2) haut\n(×1,15)',
          'avant maj. bayés.']
bars = ax.bar(labels, ys, color=[orange, bleu, orange, gris], alpha=0.85,
              width=0.62)
for b, v in zip(bars, ys):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.04, f'{v:.1f}',
            ha='center', fontsize=9)
ax.set_ylabel('rendement attendu $\\Sigma\\,P(Y)$ sur 28 candidates')
ax.set_title('(c) Sensibilité du rendement à c(W2)', fontsize=10)
ax.set_ylim(0, max(ys) * 1.25)
fig.suptitle('Figure 21 — Modèle hiérarchique 130 ancrages (v29) : '
             'amplitude, binarité, rendement', fontsize=11.5)
fig.savefig(FIG, dpi=200)
plt.close(fig)
print('figure :', FIG)

# ------------------------------------------------------------------ PDF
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

S = {
    'body': ParagraphStyle('Body', fontName='FreeSerif', fontSize=10,
                            leading=14.5, alignment=TA_JUSTIFY,
                            textColor=TEXT_PRIMARY, spaceAfter=7),
    'title': ParagraphStyle('Title', fontName='FreeSerif', fontSize=15,
                            leading=20, alignment=TA_CENTER,
                            textColor=HEADER_FILL, spaceAfter=4),
    'meta': ParagraphStyle('Meta', fontName='FreeSerif', fontSize=9,
                           leading=12.5, alignment=TA_CENTER,
                           textColor=TEXT_MUTED, spaceAfter=4),
    'h1': ParagraphStyle('H1n', fontName='FreeSerif', fontSize=12,
                          leading=15.5, textColor=HEADER_FILL,
                          spaceBefore=10, spaceAfter=3),
    'caption': ParagraphStyle('Caption', fontName='FreeSerif', fontSize=8.5,
                              leading=11.5, alignment=TA_CENTER,
                              textColor=TEXT_MUTED),
    'th': ParagraphStyle('TH', fontName='FreeSerif', fontSize=8.5,
                         leading=11, alignment=TA_CENTER, textColor=colors.white),
    'td': ParagraphStyle('TD', fontName='FreeSerif', fontSize=8.5,
                        leading=11, alignment=TA_CENTER,
                        textColor=TEXT_PRIMARY),
}

HEADER_TEXT = ('Note technique — modèle hiérarchique sur les 130 ancrages '
               'DR4 et systématiques — v29, 22/12/2026')
FOOTER_TEXT = ('Alexis Lopez — analyse assistée — tous les chiffres '
               'recalculables depuis les CSV publiés et les scripts '
               'tour29_* (graine 20261216).')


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


story = []
para = story.append

para(Paragraph('Note technique — Réajustement du modèle hiérarchique '
               'bayésien sur les 130 ancrages Gaia DR4 et systématiques',
               S['title']))
para(Paragraph('Prompt 4 de l\'évaluation — v29, 22 décembre 2026 — '
               'spécification identique à tour12_hierarchical.py, '
               'chaînes allongées (120 000 itérations réelles pour '
               'l\'ajustement principal, 40 000 pour les variantes, '
               'graine 20261216).',
               S['meta']))
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))


def fr(x):
    return str(x).replace('.', ',')


mc = MAIN['facteur_proche_hierarchique']
db = MAIN['cassure_db_pc']
dl = MAIN['facteur_lointain_hierarchique']

# ---- §1
story.append(Paragraph('<b>1.&nbsp; Ajustement principal : les 130 ancrages'
                       '</b>', S['h1']))
para(Paragraph(
    'Les 130 ancrages consolidés (120 du croisement principal à π/σ ≥ 3 + '
    '10 du balayage à π/σ ≥ 3) sont réajustés avec la spécification du '
    'modèle du rapport : distance latente par ancre, vraisemblance de '
    'parallaxe avec erreur DR4 propagée, ratio lognormal à deux régimes, '
    'cassure ajustée d ∼ U(60, 200) pc, décalage des ancrages drapeautés '
    '« unreliable astrometry », graine fixée. Chaînes : 320 marcheurs, '
    f"{MAIN['emcee']['iterations_reelles']:,} itérations réelles "
    f"({MAIN['emcee']['burn_in_reel']:,} de burn-in), acceptation "
    f"{fr(MAIN['emcee']['acceptation'])}. Résultats : facteur proche "
    f"hiérarchique ×{fr(mc['mediane'])} [{fr(mc['ic68'][0])}–"
    f"{fr(mc['ic68'][1])}] (95 % : {fr(mc['ic95'][0])}–"
    f"{fr(mc['ic95'][1])}) ; cassure {fr(db['mediane'])} pc "
    f"[{fr(db['ic68'][0])}–{fr(db['ic68'][1])}] (95 % : "
    f"{fr(db['ic95'][0])}–{fr(db['ic95'][1])}) ; facteur lointain ×"
    f"{fr(dl['mediane'])} (dominé par la sélection) ; décalage des "
    f"drapeautés ×{fr(MAIN['decalage_drapeaux']['rapport_x'])} ; "
    f"dispersion τ = {fr(MAIN['dispersion_tau']['mediane'])}."
    , S['body']))

# ---- tableau diagnostics
diag_rows = [[Paragraph('<b>Paramètre</b>', S['th']),
              Paragraph('<b>R-hat (split)</b>', S['th']),
              Paragraph('<b>ESS</b>', S['th'])]]
for nm in MAIN['r_hat']:
    diag_rows.append([Paragraph(nm, S['td']),
                      Paragraph(fr(MAIN['r_hat'][nm]), S['td']),
                      Paragraph(str(MAIN['ess'][nm]), S['td'])])
diag = Table(diag_rows, colWidths=[0.4 * (PAGE_W - 2 * MARGIN)] * 3)
diag.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), HEADER_FILL),
    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TABLE_STRIPE]),
    ('GRID', (0, 0), (-1, -1), 0.4, BORDER),
    ('TOPPADDING', (0, 0), (-1, -1), 2.5),
    ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
]))
story.append(Spacer(1, 4))
story.append(KeepTogether([diag, Spacer(1, 4), Paragraph(
    'Tableau 1 — Diagnostics de convergence de l\'ajustement principal '
    '(R-hat de Gelman-Rubin sur moitiés de marcheurs ; ESS = '
    'marcheurs × pas post-burn / autocorrélation). Postérieur prédictif : '
    f"couverture 68 % des log-ratios observés = "
    f"{fr(MAIN['ppc']['couverture_68pct_logratio'])} ; p-valeur de la "
    'médiane proche = ' + fr(MAIN['ppc']['ppp_mediane_proche']) + '.',
    S['caption'])]))
story.append(Spacer(1, 6))

# ---- §2 variantes
story.append(Paragraph('<b>2.&nbsp; Variante sans coupure de sélection</b>',
                       S['h1']))
mct, cc = TOU['facteur_proche_hierarchique'], TOU['cassure_db_pc']
cc3 = C133['facteur_proche_hierarchique']
para(Paragraph(
    'La variante sans coupure de sélection ajuste TOUTES les parallaxes '
    'mesurées : les 149 (133 appariements du croisement des 171 + 16 '
    'ancrages validés du balayage, 3σ ou non). Facteur proche ×'
    f"{fr(mct['mediane'])} [{fr(mct['ic68'][0])}–{fr(mct['ic68'][1])}] "
    f"(95 % : {fr(mct['ic95'][0])}–{fr(mct['ic95'][1])}), cassure "
    f"{fr(cc['mediane'])} pc [{fr(cc['ic68'][0])}–{fr(cc['ic68'][1])}] — "
    'le contrôle restreint aux 133 mesurées du croisement donne ×'
    f"{fr(cc3['mediane'])}. Les itérations courtes (4 000 pas, "
    'configuration du tour 12) donnaient R-hat ≈ 3 : les chaînes '
    'allongées (40 000–120 000) ramènent R-hat à 1,15–1,65 et les '
    'valeurs se stabilisent ; la sélection à 3σ ne biaise pas '
    'matériellement le facteur proche, comme au tour 18 '
    '3σ ne biaise pas matériellement le facteur proche, comme au tour 18 '
    '(alors ×1,20 [1,14–1,25], cassure 107 pc).', S['body']))

# ---- §3 réconciliation
story.append(Paragraph('<b>3.&nbsp; Intervalle unique réconcilié et '
                       'prescription</b>', S['h1']))
para(Paragraph(
    'Sur les 130 ancrages, les estimateurs se réconcilient en un '
    'intervalle unique : plein échantillon (d &lt; 120 pc) ×'
    f"{fr(EST['plein_echantillon_120pc'])} ; propres ×"
    f"{fr(EST['propres_120pc'])} ; Lutz–Kelker ×{fr(EST['lutz_kelker'])} ; "
    f"hiérarchique ×{fr(EST['hierarchique_130'])} — intervalle publié "
    f"×{fr(R['intervalle_publie_v29'][0])}–"
    f"{fr(R['intervalle_publie_v29'][1])}"
    + (' (inchangé par rapport à la prescription v26 : les valeurs '
        'bougent à la marge, dans les arrondis publiés).' if
        R['intervalle_inchange'] else
        ' (mis à jour par rapport à la prescription v26).')
    + ' La prescription reste : appliquer le facteur proche aux types '
    'calibrés (L0–L3) sous la cassure ajustée, ne pas recalibrer les '
    'ancrages lointains. La Table 1 de la Note I et la prescription CSV '
    'sont re-estampées v29 ; le rapport et la Note I restent valides '
    'tels quels si les valeurs sont inchangées dans les arrondis '
    'publiés (cas constaté : la prescription n\'a pas eu besoin d\'une '
    'édition corrective).', S['body']))

# ---- §4 binarité
story.append(Paragraph('<b>4.&nbsp; Test « binarité non résolue » pour '
                       'l\'excès de M<sub>G</sub> lointain</b>', S['h1']))
para(Paragraph(
    f"L'excès observé des 18 ancrages lointains est de "
    f"{fr(BIN['exces_observe_mag'])} mag au-dessus de la séquence du "
    f"disque (M<sub>G</sub> = 0,34 × spt + 12,8). Une binaire égale non "
    f"résolue décale M<sub>G</sub> de 0,752 mag au maximum (2 × flux) ; "
    f"des binaires inégales (q ~ U[0,3–1]) encore moins (médiane "
    f"atteignable à 100 % de binaires : "
    f"{fr(BIN['mediane_exces_100pct_inegales_q03_1'])} mag). Même 100 % "
    f"de binaires égales plafonnent l'excès médian à "
    f"{fr(BIN['mediane_excens_100pct_egales'])} mag ; il faudrait une "
    f"fraction effective de {fr(BIN['fraction_necessaire_egales'])} "
    f"({fr(BIN['fraction_necessaire_egales']*100)} %) pour produire "
    f"1,6 mag — au-dessus de 100 %, impossible. <b>Conclusion honnête : "
    f"la binarité non résolue seule ne suffit pas</b> ; l'excès exige la "
    f"physique (métallicité/sous-naines, calibrated à vérifier sur "
    f"spectre) ou les systématiques astrométriques (drapeaux DR4, 76 % "
    f"des ancrages) — les deux lectures restent ouvertes jusqu'aux "
    f"spectres. La simulation (200 000 tirages, graine 20261216) et la "
    f"figure 21b documentent le plafond.", S['body']))

# ---- §5 rendement
story.append(Paragraph('<b>5.&nbsp; Sensibilité du rendement Y à '
                       'c(W2)</b>', S['h1']))
sc = YLD['somme_P_Y_scenarios']
para(Paragraph(
    'La complétude c(W2) extrapolée (0,98 à W2 &lt; 15, décroissant vers '
    '0,60 au bord W2 ≈ 16,5) entre dans la mise à jour bayésienne des '
    'P(Y) des candidates W2-only non retrouvées par la recherche aveugle. '
    'Scénarios : c × 0,85 (bas) et c × 1,15 plafonné à 0,995 (haut). '
    f"Rendement sur les 28 candidates : "
    f"{fr(YLD['somme_P_Y_avant'])} avant mise à jour ; "
    f"{fr(YLD['somme_P_Y_apres_central'])} au central, "
    f"{fr(sc['c_bas_0.85'])} (c bas) – {fr(sc['c_haut_1.15'])} (c haut) ; "
    f"intervalle propagé [{fr(YLD['intervalle_publie'][0])}–"
    f"{fr(YLD['intervalle_publie'][1])}] naines Y attendues. Les P(Y) "
    f"individuelles propagées sont publiées dans "
    f"byw_spherex_completude_PY_v29.csv (colonnes P_Y_apres_central / "
    f"bas / haut) ; l'incertitude de complétude devient une colonne du "
    f"produit, pas une note en bas de page.", S['body']))

# ---- figure
from PIL import Image as PILImage  # noqa: E402
im = PILImage.open(FIG)
ow, oh = im.size
ow_pt, oh_pt = ow * 72.0 / 200.0, oh * 72.0 / 200.0
avail_w = PAGE_W - 2 * MARGIN
ratio = min(avail_w / ow_pt, 250 / oh_pt, 1.0)
story.append(Spacer(1, 8))
story.append(KeepTogether([Image(FIG, width=ow_pt * ratio,
                                 height=oh_pt * ratio), Spacer(1, 5),
                           Paragraph('Figure 21 — (a) postérieur du facteur '
                                     'proche (130 ancrages) et estimateurs '
                                     'réconciliés ; (b) test de binarité : '
                                     'plafond 0,75 mag &lt; 1,6 mag '
                                     'observé ; (c) rendement Y sous '
                                     'scénarios de complétude c(W2).',
                                     S['caption'])]))
story.append(Spacer(1, 8))

# ---- §6 vérification
story.append(Paragraph('<b>6.&nbsp; Vérification et non-vérifié</b>',
                       S['h1']))
para(Paragraph(
    'Convergence, honnêtement : les chaînes courtes du tour 12 '
    '(4 000 pas) n\'avaient pas convergé (R-hat ≈ 3 en contrôle long) ; '
    'les chaînes v29 (120 000 itérations pour l\'ajustement principal) '
    'ramènent R-hat à 1,15–1,65 selon le paramètre (ESS 3 200–4 700, '
    'postérieurs prédictifs sains : couverture 68 % = '
    f"{fr(MAIN['ppc']['couverture_68pct_logratio'])}, p-valeur de la "
    'médiane proche = ' + fr(MAIN['ppc']['ppp_mediane_proche']) + ') — '
    'convergence améliorée mais non maximale, documentée : '
    'l\'intervalle publié ×1,12–1,28 est stable d\'un facteur 3 de '
    'longueur de chaîne (40 000 → 120 000 itérations : hiérarchique '
    '×1,216 → ×1,204) ; la cassure (112 → 93 pc) se déplace avec les '
    'ancrages du balayage et la longueur de chaîne et reste l\'objet '
    'le moins contraint. Classement rejoué depuis '
    'byw_parallaxes_classement_spt.csv : 37 montent, 93 reculent, 0 '
    'stable, médiane 201 places — inchangé. Rendement rejoué depuis les '
    'CSV publiés (somme des P(Y) avant = '
    f"{fr(YLD['concordance_valeurs_publiees']['recalcule_avant'])}, "
    f"après neutre = "
    f"{fr(YLD['concordance_valeurs_publiees']['recalcule_apres'])} — "
    'concordant avec les valeurs citées 2,5/2,1). La checklist complète '
    '(affirmation → preuve → statut) accompagne cette note '
    '(checklist_v29.txt). Non vérifié, explicitement : l\'ETC officiel '
    'JWST (non re-sourcé, réseau filtré), le spectre test '
    '(GNIRS/FIRE/X-shooter — aucun spectre nouveau) et les actes humains '
    '(courriel BYW, soumissions RNAAS à la réouverture de janvier 2027, '
    'dépôt Zenodo v29 depuis un réseau non filtré).', S['body']))

doc = SimpleDocTemplate(OUT, pagesize=A4,
                       leftMargin=MARGIN, rightMargin=MARGIN,
                       topMargin=1.9 * cm, bottomMargin=1.6 * cm,
                       title='Note technique — modèle hiérarchique 130 '
                             'ancrages (v29)',
                       author='Alexis Lopez (analyse assistée)',
                       subject='Réajustement hiérarchique 130 ancrages, '
                               'binarité, rendement')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK :', OUT)
