#!/usr/bin/env python3
"""Tour 15 — Journal des suites des empilements « science gratuite ».

Exécution des « suites » inscrites au journal du 14e tour (§ 7, « Limites
inscrites au journal ») : re-sondage des portes (IRSA pour la pile NEOWISE
2014-2024, archive Euclid ESA pour les champs EDF-S/EDF-F, dépôt du catalogue
spectroscopique DR1 de Dominguez-Tagle+ 2026) et veille sur les dépôts.

Trouvailles de la session :
  1. Les portes ESA/IRSA ont changé d'état : l'archive Euclid ESA a MIGRÉ
     (portail COSMOS + Euclid Data Space à compte), et les produits DR1 qui
     nous manquent sont désormais PUBLICS sur IRSA (MER Wide 10.26131/IRSA673,
     MER Deep 10.26131/IRSA675, spectres SPHEREx DR1/QR3 10.26131/IRSA678/662,
     unTimely 10.26131/IRSA580) — la contrainte restante est le filtrage réseau
     de l'environnement d'analyse, pas la disponibilité des données.
  2. La veille Zenodo intercepte un dépôt publié la veille (Essai 2026,
     DOI 10.5281/zenodo.25244354) : six candidates UCD Euclid DR1 × CatWISE2020
     × SPHEREx — recoupées 0/6 contre nos 3 086 et 0/6 contre tous les
     catalogues publics de référence : aucune préemption, mais la preuve datée
     que la fenêtre de nouveauté est activement minée par d'autres.
  3. Dominguez-Tagle+ 2026 : catalogue toujours non déposé (VizieR, Zenodo,
     arXiv vérifiés).

Livrable : download/journal_suites_empilements_2026-12-16.pdf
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
OUT = f'{ROOT}/download/journal_suites_empilements_2026-12-16.pdf'
FIG = f'{ROOT}/download/graphiques/19_suites_veille.png'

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

HEADER_TEXT = ('Suites des empilements « science gratuite » — re-sondage et veille '
               '— 16/12/2026 (15ᵉ session)')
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
para(story, "Suites des empilements « science gratuite » : re-sondage des portes et veille", 'title')
para(story, "Journal du chantier séparé (suite) — Backyard Worlds : Planet 9, analyse des "
            "données publiques", 'author')
para(story, "16 décembre 2026, 15ᵉ session — Alexis Lopez, auteur responsable ; production "
            "assistée par Z.ai (GLM). Le journal du 14ᵉ tour inscrivait trois suites : "
            "« la pile NEOWISE complète 2014-2024, les champs Euclid EDF-S/EDF-F et le "
            "catalogue spectroscopique DR1 de Dominguez-Tagle+ 2026 attendent des portes "
            "accessibles : à re-sonder à la prochaine session ». Cette session les exécute. "
            "Chaque affirmation ci-dessous est appuyée par les sondes "
            "tour15_probe_archives{,2}.py, tour15_veille_catalogues.py et "
            "tour15_essai_recoupement.py, rejouables intégralement.", 'meta')
story.append(HRFlowable(width='100%', thickness=1.2, color=ACCENT,
                        spaceBefore=4, spaceAfter=10))

# ------------------------------------------------------------- 1. Résumé
para(story, "1. Résumé exécutif", 'h1')
para(story,
     "<b>Le re-sondage change la nature de la contrainte.</b> IRSA reste "
     "injoignable depuis l'environnement d'analyse (DNS résolu, connexion TCP "
     "filtrée : contrainte d'environnement, § 10.4), et l'ancien point d'accès "
     "TAP de l'archive Euclid ESA a disparu (404) — l'archive a migré vers le "
     "portail COSMOS et l'<b>Euclid Data Space</b>, accessible sur compte. "
     "Mais la veille établit un fait décisif : <b>les produits qui nous "
     "manquent sont désormais publics sur IRSA</b> — catalogues Euclid DR1 "
     "MER Wide (DOI 10.26131/IRSA673) et MER Deep (10.26131/IRSA675), spectres "
     "SPHEREx DR1+QR3 au niveau des trames (10.26131/IRSA678, 10.26131/IRSA662) "
     "et catalogue unTimely 2010-2020 (10.26131/IRSA580). Nous n'attendons "
     "plus des données : seulement un environnement qui joigne IRSA. En "
     "revanche, la traque du catalogue de Dominguez-Tagle+ 2026 reste vaine "
     "(VizieR, Zenodo et arXiv vérifiés ce jour : non déposé), et la veille "
     "intercepte un dépôt publié la veille — <b>Essai (2026)</b>, six "
     "candidates UCD tirées d'Euclid DR1 × CatWISE2020 avec spectres SPHEREx : "
     "recoupées <b>0/6</b> contre nos 3 086 candidates et <b>0/6</b> contre "
     "tous les catalogues publics de référence — aucune préemption de nos "
     "objets, mais la preuve datée (15/12/2026) que d'autres minent déjà la "
     "même fenêtre de nouveauté. Le cap « seule la spectroscopie type » "
     "sort une fois de plus renforcé.")

# ------------------------------------------------- 2. Re-sondage des portes
para(story, "2. Re-sondage des portes : ce qui a changé depuis le 14ᵉ tour", 'h1')
para(story,
     "La sonde du 14ᵉ tour (<i>tour14_probe_archives.py</i>) utilisait un GET "
     "simple sur les points d'accès TAP ; un serveur TAP répond naturellement "
     "404 à un GET sans paramètres. La sonde du jour "
     "(<i>tour15_probe_archives.py</i>, <i>tour15_probe_archives2.py</i>) "
     "re-sonde avec de vraies requêtes ADQL en POST, plus les racines des "
     "domaines :")
tbl(story,
    ['Porte', 'État au 14ᵉ tour', 'État au 16/12 (15ᵉ session)', 'Lecture'],
    [
        ["IRSA TAP (SPHEREx DR1, base NEOWISE single-exposure)", "status 0 — « muet »",
         "status 0 confirmé ; <b>DNS résolu</b> (134.4.54.42), connexion TCP en timeout",
         "Filtrage réseau de l'environnement, PAS une absence de données — voir § 3 : "
         "les produits manquants sont publics sur IRSA"],
        ["Archive Euclid ESA (euclid.esac.esa.int)", "« muette » (status 404 en GET)",
         "racine 200 ; tous les points TAP historiques 404 ; le SOC renvoie vers le "
         "portail COSMOS et l'Euclid Data Space",
         "<b>Précision au journal :</b> le 404 du 14ᵉ tour était la réponse normale "
         "d'un serveur à un GET sans paramètres — la porte n'était pas muette, elle "
         "avait migré ; l'accès aux données se fait désormais sur compte (Data Space) "
         "ou via IRSA"],
        ["TAP VizieR CDS (Strasbourg)", "status 0", "status 0 confirmé",
         "Miroir CfA-Harvard reste la voie opérationnelle"],
        ["Miroir VizieR CfA-Harvard", "opérationnel", "opérationnel — aucun nouveau "
         "catalogue UCD Q2/DR1-Foundation ni Dominguez-Tagle ingéré",
         "La veille « nouveaux catalogues » passe donc par Zenodo/arXiv (§ 4)"],
        ["unwise.me (coadds epochaux)", "status 0", "status 0 confirmé",
         "Écarté ; la voie multi-époques W2 s'appelle unTimely sur IRSA (§ 3)"],
        ["API Zenodo", "opérationnelle", "opérationnelle — la veille tourne "
         "(section 4)", "Porte de fait pour les jeux dérivés"],
        ["MAST (vérification)", "status 404 (chemin d'API périmé)",
         "racine 200 — joignable", "Sans changement pour le projet"],
    ],
    [0.24, 0.17, 0.28, 0.31])

# ------------------------------------------------- 3. La carte des portes publiques
para(story, "3. Les produits manquants sont publics : la carte des portes (issue de la veille)", 'h1')
para(story,
     "La veille Zenodo du jour intercepte le dépôt <b>Essai (2026), « Six "
     "Ultracool Dwarf Candidates from ESA Euclid DR1 and CatWISE2020 »</b> "
     "(DOI 10.5281/zenodo.25244354, publié le 15/12/2026, licence CC BY 4.0 "
     "pour les tables dérivées). Son README crédite précisément les portes "
     "que nous cherchions depuis le 13ᵉ tour :")
tbl(story,
    ['Produit (nos suites différées)', 'Porte publique établie le 16/12/2026', 'Usage pour le projet'],
    [
        ["Champs EDF-S / EDF-F (59 candidates dans l'empreinte DR1)", "Euclid DR1 "
         "MER Deep Survey — IRSA, DOI 10.26131/IRSA675 (et MER Wide 10.26131/IRSA673, "
         "~2 052 deg²) ; ESA DOI 10.57780/esa-d079c51 (Aussel et al. 2026, "
         "arXiv:2611.16510)", "Recouper les 59 candidates EDF-S/EDF-F laissées "
         "hors emprise Q1 servie (49 + 10) et les 3 086 contre le MER — la recette "
         "est prête (tour14_empilement_euclid.py se rejoue sur les colonnes du MER)"],
        ["Pile NEOWISE 2014-2024 (163 cibles prioritaires)", "Catalogue unTimely "
         "(Meisner, Caselden, Schlafly & Kiwy 2023, AJ 165, 36) — IRSA, DOI "
         "10.26131/IRSA580 — époques W2 2010-2020", "Prolonger la paire "
         "AllWISE/CatWISE du 14ᵉ tour par les époques intermédiaires unTimely ; "
         "Essai l'utilise déjà (« unTimely_W2_Fit_Rec » 41/41, 11/11, 15/18, 10/13, "
         "12/15, 16/17) — la méthode est validée de l'extérieur"],
        ["Re-validation des 12 Y0/Y1 SPHEREx basse résolution", "Spectres SPHEREx "
         "DR1 et QR3 au niveau des trames — IRSA, DOI 10.26131/IRSA678 et "
         "10.26131/IRSA662", "Contrôler les types Y0/Y1 du catalogue Cepeda sur les "
         "trames (pooled PSF), comme Essai le fait pour ses 6 candidates"],
        ["Spectroscopie UCD DR1 (Dominguez-Tagle+ 2026)", "Table d'association "
         "euclid.objectid_spectrafile_association_dr1 (IRSA) — les spectres SIR "
         "co-additionnés existent et sont indexés", "Le catalogue de l'équipe n'est "
         "pas déposé, mais les spectres DR1 sont atteignables : la vérification "
         "« personne n'a typé nos cibles » pourra se faire sur les produits SIR"],
    ],
    [0.30, 0.37, 0.33])

# ------------------------------------------------------- 4. La veille : Essai
para(story, "4. La veille : Essai (2026) — la fenêtre est activement minée, nos objets intacts", 'h1')
para(story,
     "<b>Qui, quoi, comment.</b> Auteur indépendant (Yassir Essai, ORCID "
     "0009-0005-6988-3037), dépôt Zenodo du 15/12/2026 au format note RNAAS : "
     "sélection PLAT dans le catalogue MER Wide d'Euclid DR1 (~2 052 deg²) "
     "recoupée à CatWISE2020, comptabilité non chevauchante de 48 objets dont "
     "42 exclus (31 UltracoolSheet/SIMBAD/Euclid antérieurs, 5 Schneider et al. "
     "2026, 4 catalogues 2025-2026, 1 Meisner et al. 2020, 1 Vander Galien 2026), "
     "<b>6 candidates "
     "conservées</b> (3 Tier1 avec spectre SPHEREx validé, 1 Tier1b marginale, "
     "2 Tier2 sous seuil), types ATMO 2020 estimés (pas des classifications), "
     "photométrie W2 CatWISE 16,42-17,23 Vega, mouvements propres de deux "
     "époques 80,9-235,6 mas/an, contrôle T7 publié (WISE J024124.73−365327.5, "
     "Kirkpatrick et al. 2021) et tests de robustesse documentés (nulls, "
     "splits DR1/QR3).")
para(story,
     "<b>Recoupement (rejouable : tour15_essai_recoupement.py).</b> Les 6 "
     "candidates sont vérifiées contre notre liste maîtresse et quatre "
     "catalogues publics de référence :")
tbl(story,
    ['Jeu de référence', 'Effectif', 'Matches ≤ 30″ (UCS : 30″)', 'Désignation commune'],
    [
        ["Nos 3 086 candidates (Table 1 + W2-only + métallicité)", "3 086", "<b>0/6</b>", "aucune"],
        ["Cepeda-Arroita & Rebolo 2026 — catalogue de recherche", "976", "<b>0/6</b> (min 33′)", "aucune"],
        ["Cepeda-Arroita & Rebolo 2026 — naines « connues »", "596", "<b>0/6</b>", "aucune"],
        ["SUDA (Tu et al. 2026)", "1 675", "<b>0/6</b>", "aucune"],
        ["UltracoolSheet v2.1.0 (Best et al. 2024, re-téléchargée ce jour)", "2 602 (avec positions)", "<b>0/6</b> (min 3,8′)", "aucune"],
    ],
    [0.42, 0.14, 0.20, 0.24])
para(story,
     "L'entrée la plus proche de l'un quelconque de ces catalogues est à "
     "<b>229 secondes d'arc</b> (~3,8′) : aucune des six candidates n'est "
     "connue, et aucune n'est à nous. La revendication de l'auteur (« no prior "
     "public ultracool-dwarf identification ») tient contre tous les jeux que "
     "nous détenons — vérification indépendante qui va dans les deux sens : "
     "sa nouveauté est réelle, et <b>nos files restent inviolées</b> (0/6 "
     "aussi sur les 62 Q1, les 28 W2-only, les 15 métallicité et le top-120, "
     "puisque tous sont inclus dans les 3 086).")
story.append(Image(FIG, width=AVAIL_W, height=AVAIL_W * 4.15 / 10.6))
para(story,
     "Figure 19 — (A) Sur la carte galactique, les 6 candidates d'Essai "
     "(étoiles rouges) tombent hors de nos listes et loin des champs profonds "
     "Q1 ; nos 3 086 candidates en gris, les 62 dans l'empreinte Q1 en bleu. "
     "(B) Dans le plan W2 × mouvement propre, Essai mine exactement la fenêtre "
     "de nos 28 W2-only (W2 16,4-17,2 ; pm 80-236 mas/an) — l'espace des "
     "paramètres est le même, les objets sont tous différents.",
     'caption')

# --------------------------------------------- 5. Dominguez-Tagle
para(story, "5. Dominguez-Tagle+ 2026 : le catalogue spectroscopique DR1 reste introuvable", 'h1')
para(story,
     "Le catalogue promis (> 760 UCD confirmés spectroscopiquement dans les "
     "spectres DR1, dont 400 naines T et 600 découvertes nouvelles ; "
     "arXiv:2611.35138) n'est toujours déposé nulle part au 16/12/2026 : "
     "absent de VizieR (CfA interrogé sur « Dominguez-Tagle », « Euclid DR1 », "
     "« ultracool dwarf spectroscopy »), absent de Zenodo (requêtes "
     "« Dominguez-Tagle », « Euclid DR1 ultracool », « Euclid DR1 "
     "spectroscopic » : aucun catalogue), et la page arXiv ne porte aucune "
     "mention de disponibilité des données. La veille rapporte en revanche "
     "deux dépôts adjacents de la même équipe, sans catalogues : Tsilia, "
     "Žerjal, Dominguez-Tagle, Martín & Bouy (23/11/2026, DOI "
     "10.5281/zenodo.24481419 — IMF substellaire de la nébuleuse de la Tête "
     "de Cheval avec les ERO d'Euclid ; PDF de présentation seulement) et "
     "Sedighi, Martín, Phillips, Baraffe et al. (08/06/2026, DOI "
     "10.5281/zenodo.20596018 — grille ATMO2020 mise à jour, Teff 200-3000 K, "
     "log g 2,5-5,5, [M/H] −1,5 à +0,5 ; affiche seulement). À surveiller : "
     "la grille ATMO2020 étendue servira nos ajustements SED dès qu'elle "
     "sera déposée en tables machine-readables ; le catalogue spectroscopique, "
     "lui, pourrait être reconstitué via la table d'association SIR d'IRSA "
     "(section 3) sans attendre les auteurs.")

# --------------------------------------------- 6. Implications
para(story, "6. Ce que ces suites changent pour les dossiers d'observation", 'h1')
para(story,
     "<b>(i) Préemption : zéro.</b> Aucune de nos candidates — ni le trio DDT "
     "ni la voie A ni les files W2-only et métallicité — n'est touchée par "
     "Essai (2026) ou par un quelconque catalogue public vérifié ce jour ; le "
     "Cycle 7 et la demande DDT sont inchangés. <b>(ii) La fenêtre se referme "
     "— preuve datée.</b> L'argument DDT « relais des relevés / fenêtre de "
     "nouveauté » (rapport § 10.7, § 10.11) gagne son exemple concret : un "
     "chercheur indépendant a déjà publié, au 15/12/2026, une sélection UCD "
     "CatWISE×Euclid DR1×SPHEREx au niveau RNAAS — l'espace des paramètres "
     "exact de notre file Y est activement miné, et le rythme de publication "
     "justifie le DDT court plutôt qu'une attente du Cycle 7. <b>(iii) La "
     "contrainte d'accès a changé de nature.</b> Les trois suites différées "
     "(EDF-S/F, pile NEOWISE, re-validation Y0/Y1) ne dépendent plus de "
     "sorties de données : les produits sont publics sur IRSA avec DOI ; il "
     "suffit d'un environnement joignant IRSA (machine de l'auteur ou session "
     "à venir). <b>(iv) Honnêteté méthodologique.</b> Les types publiés par "
     "Essai sont des estimations ATMO 2020 (pas des classifications "
     "spectroscopiques) et deux de ses candidates sont sous son propre seuil "
     "de détection — comme nos 12 Y0/Y1 SPHEREx basse résolution, ces objets "
     "restent des candidates jusqu'à spectroscopie : le cap est maintenu.")

# --------------------------------------------- 7. Livrables
story.append(PageBreak())
para(story, "7. Livrables et reproduction", 'h1')
tbl(story,
    ['Livrable', 'Contenu'],
    [
        ["journal_suites_empilements_2026-12-16.pdf", "la présente note (15ᵉ session)"],
        ["byw_essai2026_recoupement.csv", "6 lignes : chaque candidate Essai, tiers, W2, J−W2, pm, Teff estimés, séparations aux quatre catalogues de référence et à notre liste"],
        ["graphiques/19_suites_veille.png", "figure 19 (A/B) — disjoint sur le ciel, mêmes fenêtres en W2 × pm"],
        ["scripts tour15_*.py", "probe_archives (re-sondage ADQL POST), probe_archives2 (COSMOS + veilles), veille_catalogues (VizieR/Zenodo), zenodo_inspections (3 dépôts), essai_recoupement (0/6 rejouable), figure, journal"],
        ["data/tour15_*.json", "sondes d'accès, veille catalogues, inspections Zenodo, recoupement Essai"],
        ["data/ucs/ (re-téléchargé)", "UltracoolSheet v2.1.0 (Zenodo 10.5281/zenodo.15802304) pour la vérification 0/6"],
        ["data/externe/tour15_zenodo/", "catalogue dérivé + README + spectres regroupés d'Essai 2026 (CC BY 4.0, DOI cité — données brutes ESA non redistribuées par l'auteur ni par nous)"],
    ],
    [0.34, 0.66])
para(story,
     "<b>Limites inscrites au journal (recette de la prochaine session).</b> "
     "Dès qu'un environnement joignant IRSA sera disponible (machine de "
     "l'auteur comprise) : (1) rejouer tour14_empilement_euclid.py sur le MER "
     "Deep (10.26131/IRSA675) et le MER Wide (10.26131/IRSA673) pour les 62 "
     "candidates Q1 et les 3 086 — les 49 EDF-S et 10 EDF-F attendues depuis "
     "le 14ᵉ tour ; (2) empiler les époques unTimely 2010-2020 "
     "(10.26131/IRSA580) sur les 163 cibles prioritaires pour compléter la "
     "pile NEOWISE ; (3) re-valider les 12 Y0/Y1 sur les trames DR1+QR3 "
     "(10.26131/IRSA678, 10.26131/IRSA662) et contrôler la piste EDF-N de "
     "J181011 contre le SIR (euclid.objectid_spectrafile_association_dr1) ; "
     "(4) continuer la traque : catalogue Dominguez-Tagle+ 2026, miroir VizieR "
     "des catalogues Q2/DR1, grille ATMO2020 en tables. Ce que rien de tout "
     "cela ne remplacera : la spectroscopie — cap maintenu. <b>Réparation au "
     "passage du rapport</b> : les légendes des figures 16-18 affichaient "
     "depuis le 12ᵉ tour un double numérotage (« Figure 17 — Figure 16 — … »), "
     "le compteur automatique s'ajoutant aux préfixes manuels — corrigé sur "
     "le générateur (numéro affiché = préfixe du fichier PNG, celui de toutes "
     "les références croisées du projet) ; le rapport, restampé 15ᵉ session, "
     "passe à 38 pages avec le § 10.12 et la figure 19.")

doc = SimpleDocTemplate(OUT, pagesize=A4,
                        leftMargin=MARGIN, rightMargin=MARGIN,
                        topMargin=MARGIN + 0.35 * cm, bottomMargin=MARGIN,
                        title="Suites des empilements science gratuite — journal du 16/12/2026",
                        author='Alexis Lopez (analyse assistée Z.ai)', creator='Z.ai',
                        subject="Backyard Worlds: Planet 9 — re-sondage IRSA/Euclid ESA, veille Zenodo, recoupement Essai 2026")
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('OK :', OUT)
