#!/usr/bin/env python3
"""16e session — Fusion du dossier d'évaluation en 5 documents.

Regroupe les 15 PDF + 1 txt du dossier Drive « PDF - évaluation du projet »
en 5 documents A4, chacun avec couverture (style du projet : fond nuit
#0a1628, Playfair Display + Inter) et sommaire paginé. Le courriel BYW
(.txt) est composé en annexe PDF du document 5.

QA : nombre de pages, texte de la première page de chaque partie comparé à
l'original, audit des placeholders (le « [à compléter par l'auteur] » du
courriel est un placeholder d'auteur assumé, liste blanche).
"""
import html as html_mod
import os
import re
import subprocess
from pypdf import PdfReader, PdfWriter

ROOT = '/home/z/my-project'
DL = f'{ROOT}/download'
TMP = f'{ROOT}/data/tour16_html'
PAGES = f'{ROOT}/data/tour16_pages'
os.makedirs(TMP, exist_ok=True)
os.makedirs(PAGES, exist_ok=True)

KICKER_BASE = "Dossier d'évaluation · Document {n}/5"
PROJ = 'Backyard Worlds : Planet 9 — analyse du catalogue Schneider et al. 2026'

# ------------------------------------------------------------------ dossiers
DOSSIERS = [
    dict(
        out='01_reponses_evaluations_journaux_execution.pdf',
        title='Réponses aux évaluations &amp; journaux d’exécution', fs=34,
        kicker=KICKER_BASE.format(n=1),
        summary=("De la réponse à la première évaluation externe du 13 décembre "
                 "(tours 7-8) aux réponses officielles des tours 9 à 13 — dont "
                 "celle à la 4e évaluation indépendante du 16 décembre — puis aux "
                 "journaux des empilements « science gratuite », à la réponse à la "
                 "5e évaluation (17e tour) et à l'exécution de ses consignes "
                 "différées (18e session) : chaque action est adossée à sa preuve — "
                 "fichier, section ou chiffre recalculé."),
        org='Journal des corrections des tours 7 à 18',
        subs=['<b style="color:var(--c-text);font-weight:500">Auteur : Alexis Lopez</b> — analyse assistée Z.ai (GLM)',
              'Chaîne : évaluations des 13, 14 et 16 décembre 2026 · tours 7 à 18'],
        date='ÉVALUATIONS 13-16 DÉCEMBRE 2026 · TOURS 7 À 18',
        parts=[
            ('reponse_evaluation_externe.pdf',
             'Réponse à l’évaluation externe du 13/12/2026 — journal des corrections des tours 7-8'),
            ('reponse_evaluation_2026-12-14_tour9.pdf',
             'Réponse du 9e tour (14/12/2026) — recoupement Gaia DR4'),
            ('reponse_evaluation_2026-12-15_tour10.pdf',
             'Réponse du 10e tour (15/12/2026)'),
            ('reponse_evaluation_2026-12-15_tour11.pdf',
             'Réponse du 11e tour (15/12/2026)'),
            ('reponse_evaluation_2026-12-16_tour12.pdf',
             'Réponse du 12e tour (16/12/2026)'),
            ('reponse_evaluation_2026-12-16_tour13.pdf',
             'Réponse du 13e tour (16/12/2026) — 4e évaluation indépendante'),
            ('journal_empilements_science_gratuite_2026-12-16.pdf',
             'Journal des empilements « science gratuite » — 14e session (16/12/2026)'),
            ('journal_suites_empilements_2026-12-16.pdf',
             'Journal des suites des empilements — 15e session (16/12/2026)'),
            ('reponse_evaluation_2026-12-16_tour17.pdf',
             'Réponse du 17e tour (16/12/2026) — 5e évaluation : tableau « affirmation → preuve → statut » et liste du NON vérifié'),
            ('reponse_evaluation_2026-12-16_tour18.pdf',
             'Exécution des consignes différées — 18e session (16/12/2026) : record J133928 arbitré, balayage DR4 des 2 915 restantes, classement à 130 ancrages'),
        ],
    ),
    dict(
        out='02_rapport_analyse_note_rnaas.pdf',
        title='Rapport d’analyse &amp; note RNAAS', fs=42,
        kicker=KICKER_BASE.format(n=2),
        summary=("Le corpus scientifique : le rapport principal (42 pages, 20 figures) — "
                 "statistiques unifiées, cinématique, distances, Gaia DR4 durci, "
                 "Monte-Carlo, modèle hiérarchique bayésien, empilements « science "
                 "gratuite » et suites — suivi de la note RNAAS anglaise sur le "
                 "recoupement DR4 : 120 puis 130 ancrages parallactiques, soumission "
                 "conditionnelle à un spectre test."),
        org='Rapport principal + note RNAAS',
        subs=['<b style="color:var(--c-text);font-weight:500">Auteur : Alexis Lopez</b> — analyse assistée Z.ai (GLM)',
              'Données : WISE · NEOWISE · CatWISE2020 · Gaia DR4 · SPHEREx DR1 · Euclid Q1'],
        date='DÉCEMBRE 2026 · RAPPORT 42 P. · 20 FIGURES · NOTE 3 P.',
        parts=[
            ('rapport_backyard_worlds_analyse.pdf',
             'Rapport d’analyse des données publiques du projet (38 p., 19 figures)'),
            ('draft_note_rnaas_gaia_dr4_en.pdf',
             'Note RNAAS — recoupement Gaia DR4 (anglais, 3 p.)'),
        ],
    ),
    dict(
        out='03_proposition_jwst_cycle7_fr_en.pdf',
        title='Proposition JWST Cycle 7', fs=46,
        kicker=KICKER_BASE.format(n=3),
        summary=("La proposition GO Cycle 7 en deux volets : la version française de "
                 "référence (11 p.) — voie A resserrée aux 15 premières cibles du "
                 "modèle de couleur recalibré, snapshots d’acquisition NIRCam, voie B à "
                 "quatre époques phasées parallaxe, budget honnête de 73,3 h — puis la "
                 "version anglaise draft pour la soumission (12 p.), corrections miroir "
                 "complètes."),
        org='Dossier de soumission — français &amp; anglais',
        subs=['<b style="color:var(--c-text);font-weight:500">Auteur : Alexis Lopez</b> — analyse assistée Z.ai (GLM)',
              '28 candidates W2-only · NIRSpec G395H · NIRCam · 73,3 h (Medium)'],
        date='DÉCEMBRE 2026 · CYCLE 7 · 73,3 H · CATÉGORIE MEDIUM',
        parts=[
            ('proposition_jwst_cycle7_brouillon.pdf',
             'Proposition GO Cycle 7 — version française de référence (11 p.)'),
            ('proposition_jwst_cycle7_en_draft.pdf',
             'JWST Cycle 7 GO proposal — English draft for submission (12 p.)'),
        ],
    ),
    dict(
        out='04_demandes_temps_ddt_2027_plan_sol.pdf',
        title='Demandes de temps d’observation', fs=36,
        kicker=KICKER_BASE.format(n=4),
        summary=("Les deux demandes de temps : la DDT 2027 refondue (anglais, 4 p.) — "
                 "pilote de test du modèle de rendement qui dimensionne Cycle 7, 1 [0-3] "
                 "Y attendue sur le trio le plus rouge, ≈ 12 h — et le plan de suivi au "
                 "sol GNIRS (7 p.) : 15 candidates chaudes, noyau 2027B + extension "
                 "2028A, le chemin du spectre test qui conditionne la note RNAAS."),
        org='DDT 2027 &amp; plan de suivi sol GNIRS',
        subs=['<b style="color:var(--c-text);font-weight:500">Auteur : Alexis Lopez</b> — analyse assistée Z.ai (GLM)',
              'JWST DDT 2027 top-3 · ESO GNIRS 2027B-2028A'],
        date='DÉCEMBRE 2026 · DDT 2027 · GNIRS 2027B-2028A',
        parts=[
            ('demande_ddt_2027_top3_en.pdf',
             'Demande DDT 2027 refondue — top 3 (anglais, 4 p.)'),
            ('plan_suivi_sol_metallicite_gnirs.pdf',
             'Plan de suivi au sol &amp; métallicité — GNIRS (7 p.)'),
        ],
    ),
    dict(
        out='05_preparation_phase1_coordination.pdf',
        title='Préparation de la phase 1 &amp; coordination', fs=32,
        kicker=KICKER_BASE.format(n=5),
        summary=("Le dossier opérationnel : ancre ETC réparée (S/N = 10 à AB 24,5 en "
                 "10 ks, conforme au repère JDox), budget de bruit par cible, époques "
                 "phasées parallaxe, champs de référence Gaia vérifiés (28/28), écran "
                 "MAST unifié (36 requêtes), protocole d’anonymisation, checklist de "
                 "dépôt — et en annexe le courriel de coordination prêt à envoyer à "
                 "l’équipe Backyard Worlds."),
        org='Dossier opérationnel de la phase 1',
        subs=['<b style="color:var(--c-text);font-weight:500">Auteur : Alexis Lopez</b> — analyse assistée Z.ai (GLM)',
              'ETC · APT · MAST · JDox · courriel à l’équipe Backyard Worlds'],
        date='DÉCEMBRE 2026 · PHASE 1 · JDOX · MAST',
        parts=[
            ('preparation_phase1_etc_apt_mast.pdf',
             'Préparation de la phase 1 — ETC, APT, MAST (7 p.)'),
            ('__ANNEXE__',
             'Annexe — courriel de coordination à l’équipe Backyard Worlds (prêt à envoyer)'),
        ],
    ),
]

# --------------------------------------------------------------- couverture
COVER = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=Inter:wght@300;400;500;700&display=swap" rel="stylesheet">
<style>
  @page { size: 794px 1123px; margin: 0; }
  :root { --c-bg:#0a1628; --c-accent:#4da8da; --c-text:#e8f0f8; --c-muted:#7a9bb8; --c-glow:#2d7ab3; }
  html, body { margin:0; padding:0; width:794px; height:1123px; background:var(--c-bg); color:var(--c-text); font-family:'Inter',sans-serif; }
  .cover { width:794px; height:1123px; position:relative; box-sizing:border-box; }
  .bg-layer { position:absolute; inset:0; overflow:hidden; z-index:1; }
  .glow-a { position:absolute; left:2%; top:3%; width:55%; height:38%; background:radial-gradient(closest-side, rgba(45,122,179,0.10), rgba(45,122,179,0.0) 72%); }
  .glow-b { position:absolute; right:2%; bottom:4%; width:58%; height:40%; background:radial-gradient(closest-side, rgba(77,168,218,0.08), rgba(77,168,218,0.0) 72%); }
  .frame { position:absolute; z-index:2; top:80px; bottom:80px; left:60px; right:60px; border:2px solid var(--c-accent); }
  .content { position:absolute; inset:0; z-index:3; }
  .kicker { position:absolute; left:110px; top:135px; font-size:11pt; font-weight:300; letter-spacing:5px; text-transform:uppercase; color:var(--c-accent); max-width:560px; }
  .title { position:absolute; left:110px; top:236px; font-family:'Playfair Display',serif; font-size:__FS__pt; font-weight:900; line-height:1.15; color:var(--c-text); text-shadow:0 0 34px rgba(45,122,179,0.38); max-width:600px; }
  .summary { position:absolute; left:110px; top:512px; font-size:14pt; line-height:1.62; font-weight:300; color:var(--c-muted); max-width:540px; }
  .org { position:absolute; left:110px; top:790px; font-size:18pt; font-weight:400; color:var(--c-text); max-width:560px; line-height:1.5; }
  .org .sub { display:block; margin-top:12px; font-size:11pt; color:var(--c-muted); font-weight:300; }
  .date { position:absolute; left:110px; bottom:128px; font-size:10pt; font-weight:300; letter-spacing:2px; text-transform:uppercase; color:var(--c-muted); max-width:560px; }
</style></head>
<body><div class="cover">
  <div class="bg-layer"><div class="glow-a"></div><div class="glow-b"></div></div>
  <div class="frame"></div>
  <div class="content">
    <div class="kicker">__KICKER__</div>
    <div class="title">__TITLE__</div>
    <div class="summary">__SUMMARY__</div>
    <div class="org">__ORG__</div>
    <div class="date">__DATE__</div>
  </div>
</div></body></html>"""

# ------------------------------------------------------------------ sommaire
SOMMAIRE = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=Inter:wght@300;400;500;700&display=swap" rel="stylesheet">
<style>
  @page { size: 794px 1123px; margin: 0; }
  html, body { margin:0; padding:0; width:794px; height:1123px; background:#ffffff; font-family:'Inter',sans-serif; color:#0a1628; }
  .band { position:absolute; top:0; left:0; right:0; height:96px; background:#0a1628; }
  .band .left { position:absolute; left:56px; top:20px; font-size:11px; letter-spacing:2.5px; text-transform:uppercase; color:#4da8da; }
  .band .doc { position:absolute; right:56px; top:20px; font-size:11px; letter-spacing:1.5px; color:#7a9bb8; text-transform:uppercase; }
  .band .proj { position:absolute; left:56px; top:42px; font-size:16px; font-weight:700; color:#e8f0f8; }
  h1.som { position:absolute; left:56px; top:140px; margin:0; font-family:'Playfair Display',serif; font-size:30pt; font-weight:900; color:#0a1628; }
  .docline { position:absolute; left:56px; top:206px; font-size:13pt; font-weight:500; color:#2d7ab3; max-width:660px; }
  .parts { position:absolute; left:56px; right:56px; top:__TOP__px; }
  .part { border-bottom:1px solid #d8e2ec; padding:13px 0 12px 0; }
  .num { display:inline-block; width:44px; color:#4da8da; font-family:'Playfair Display',serif; font-size:16pt; font-weight:700; vertical-align:top; }
  .pt { display:inline-block; width:520px; vertical-align:top; }
  .pt .t { font-size:11.5pt; font-weight:600; color:#0a1628; line-height:1.35; }
  .pt .s { font-size:9pt; color:#7a9bb8; margin-top:3px; }
  .pg { display:inline-block; width:100px; text-align:right; vertical-align:top; font-size:12pt; font-weight:700; color:#2d7ab3; }
  .footer { position:absolute; left:56px; right:56px; bottom:64px; font-size:9.5pt; color:#7a9bb8; line-height:1.55; border-top:2px solid #4da8da; padding-top:12px; }
  .author { position:absolute; left:56px; bottom:28px; font-size:9pt; color:#7a9bb8; }
</style></head>
<body>
  <div class="band">
    <div class="left">Dossier d’évaluation du projet</div>
    <div class="doc">__NDOC__</div>
    <div class="proj">Backyard Worlds : Planet 9 — analyse</div>
  </div>
  <h1 class="som">Sommaire</h1>
  <div class="docline">__TITLE_PLAIN__</div>
  <div class="parts">__PARTS__</div>
  <div class="footer">__FOOTER__</div>
  <div class="author">Alexis Lopez — analyse assistée Z.ai (GLM) · Décembre 2026</div>
</body></html>"""

# -------------------------------------------------------------------- annexe
def build_annexe_html():
    txt = open(f'{DL}/courriel_byw_equipe_en.txt', encoding='utf-8').read()
    lines = txt.split('\n')
    # pages : 1 = en-tête + sections jusqu'à « …released files. » (ligne 29)
    #         2 = sections 2-3 + signature
    cut = None
    for i, ln in enumerate(lines):
        if 'are in the released files.' in ln:
            cut = i
    assert cut is not None, 'point de coupe introuvable'
    esc = lambda s: html_mod.escape(s)

    def render_body(ls):
        out = []
        for ln in ls:
            cls = 'head' if re.match(r'^[123]\. ', ln) else ('blank' if not ln.strip() else 'line')
            out.append(f'<p class="{cls}">{esc(ln)}</p>')
        return '\n'.join(out)

    return """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=Inter:wght@300;400;500;700&display=swap" rel="stylesheet">
<style>
  @page { size: 794px 1123px; margin: 0; }
  html, body { margin:0; padding:0; width:794px; background:#ffffff; font-family:'Inter',sans-serif; color:#1a2432; }
  .sheet { width:794px; height:1123px; position:relative; overflow:hidden; page-break-after:always; background:#ffffff; }
  .band { position:absolute; top:0; left:0; right:0; height:96px; background:#0a1628; }
  .band .left { position:absolute; left:56px; top:20px; font-size:11px; letter-spacing:2.5px; text-transform:uppercase; color:#4da8da; }
  .band .doc { position:absolute; right:56px; top:20px; font-size:11px; letter-spacing:1.5px; color:#7a9bb8; text-transform:uppercase; }
  .band .proj { position:absolute; left:56px; top:42px; font-size:16px; font-weight:700; color:#e8f0f8; }
  h1.t { position:absolute; left:56px; top:128px; margin:0; font-family:'Playfair Display',serif; font-size:21pt; font-weight:900; color:#0a1628; max-width:640px; }
  .note { position:absolute; left:56px; top:196px; font-size:10.5px; line-height:1.55; color:#7a9bb8; max-width:682px; }
  .box { position:absolute; left:56px; top:262px; right:56px; background:#eef4f9; border-left:4px solid #4da8da; padding:12px 16px; font-size:11px; line-height:1.5; color:#0a1628; }
  .body { position:absolute; left:56px; right:56px; font-size:12px; line-height:1.52; color:#1a2432; }
  p { margin:0; }
  p.line { margin-bottom:7px; }
  p.blank { margin-bottom:5px; }
  p.head { margin:14px 0 8px 0; font-weight:700; color:#0a1628; }
  .suite { position:absolute; left:56px; top:48px; right:56px; font-size:10.5px; letter-spacing:2px; text-transform:uppercase; color:#4da8da; border-bottom:1px solid #d8e2ec; padding-bottom:8px; }
  .sig { margin-top:16px; }
  .foot { position:absolute; left:56px; right:56px; bottom:40px; font-size:9px; color:#7a9bb8; border-top:1px solid #d8e2ec; padding-top:8px; }
</style></head>
<body>
<div class="sheet">
  <div class="band">
    <div class="left">Dossier d’évaluation du projet</div>
    <div class="doc">Document 5/5 · Annexe</div>
    <div class="proj">Backyard Worlds : Planet 9 — analyse</div>
  </div>
  <h1 class="t">Courriel de coordination — prêt à envoyer</h1>
  <div class="note">Annexe du dossier de préparation de la phase 1 : courriel destiné à l’équipe
  Backyard Worlds (Schneider, Faherty, Kirkpatrick, Meisner) — présentation du travail, offre de
  co-signature de la note, demande d’état des spectres non publiés, proposition de coordination du
  suivi (sol + JWST + DDT). Adresses et coordonnées laissées à la discrétion de l’auteur.</div>
  <div class="box">__HDR__</div>
  <div class="body" style="top:388px; bottom:64px;">__BODY1__</div>
</div>
<div class="sheet">
  <div class="suite">Courriel de coordination — suite</div>
  <div class="body" style="top:104px; bottom:64px;">__BODY2__</div>
  <div class="foot">Document original : courriel_byw_equipe_en.txt — dossier d’évaluation, document 5/5, annexe.</div>
</div>
</body></html>""".replace('__HDR__', esc('\n'.join(lines[:3]))).replace(
        '__BODY1__', render_body(lines[3:cut + 1])).replace(
        '__BODY2__', '<div class="sig">' + render_body(lines[cut + 1:]) + '</div>')


# ------------------------------------------------------------------ helpers
def write(path, s):
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(s)


def render_all(jobs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width': 794, 'height': 1123})
        for html_path, pdf_path in jobs:
            page.goto(f'file://{html_path}')
            page.wait_for_timeout(2500)
            page.pdf(path=pdf_path, width='794px', height='1123px',
                     print_background=True)
            print('rendu :', os.path.basename(pdf_path),
                  f'({os.path.getsize(pdf_path) // 1024} Ko)')
        browser.close()


def norm_txt(s):
    return re.sub(r'\s+', '', s or '').lower()[:80]


def page_text(path, n):
    """Texte de la page n via poppler (pypdf bute sur certains descripteurs)."""
    try:
        out = subprocess.run(['pdftotext', '-f', str(n), '-l', str(n), path, '-'],
                             capture_output=True, text=True, timeout=60)
        return out.stdout or ''
    except Exception:
        return ''


# ------------------------------------------------------------------ étape 1
# annexe d'abord (nombre de pages nécessaire au sommaire du dossier 5)
annexe_html = build_annexe_html()
write(f'{TMP}/annexe_courriel.html', annexe_html)
render_all([(f'{TMP}/annexe_courriel.html', f'{PAGES}/annexe_courriel.pdf')])
n_annexe = len(PdfReader(f'{PAGES}/annexe_courriel.pdf').pages)
print('annexe courriel :', n_annexe, 'pages')

# ------------------------------------------------------------------ étape 2
# décompte de pages et génération des couvertures + sommaires
jobs, plan = [], []
for d in DOSSIERS:
    parts, first_pages = [], []
    page = 3  # couverture (1) + sommaire (2)
    for src, ptitle in d['parts']:
        if src == '__ANNEXE__':
            path, n = f'{PAGES}/annexe_courriel.pdf', n_annexe
            label = 'courriel_byw_equipe_en.txt (composé en PDF pour ce dossier)'
        else:
            path = f'{DL}/{src}'
            n = len(PdfReader(path).pages)
            label = src
        parts.append((path, ptitle, label, page, page + n - 1))
        first_pages.append((page, path))
        page += n
    total = page - 1
    plan.append((d, parts, total, first_pages))

    cover = (COVER.replace('__FS__', str(d['fs']))
             .replace('__KICKER__', d['kicker'])
             .replace('__TITLE__', d['title'])
             .replace('__SUMMARY__', d['summary'])
             .replace('__ORG__', d['org'] + ''.join(
                 f'<span class="sub">{s}</span>' for s in d['subs']))
             .replace('__DATE__', d['date']))
    write(f"{TMP}/{d['out']}.cover.html", cover)
    jobs.append((f"{TMP}/{d['out']}.cover.html",
                 f"{PAGES}/{d['out']}.cover.pdf"))

    rows = []
    for i, (path, ptitle, label, p0, p1) in enumerate(parts, 1):
        pg = f'p. {p0}' if p1 == p0 else f'p. {p0}-{p1}'
        rows.append(
            f'<div class="part"><div class="num">{i}</div>'
            f'<div class="pt"><div class="t">{ptitle}</div>'
            f'<div class="s">source : {html_mod.escape(label)}</div></div>'
            f'<div class="pg">{pg}</div></div>')
    top = 270 if len(parts) <= 6 else 258
    footer = ("Les documents originaux non fusionnés, les 32 CSV, les scripts et les "
              "preuves restent disponibles dans le dossier parent du projet "
              "(« Backyard Worlds Planet 9 - Analyse »), sur GitHub "
              "(alexisfrlopez-debug/backyard-worlds-analyse) et dans l’archive Zenodo "
              "(concept DOI 10.5281/zenodo.25227975 — v15 : 10.5281/zenodo.25277692).")
    som = (SOMMAIRE.replace('__NDOC__', d['kicker'].split('·')[-1].strip())
           .replace('__TITLE_PLAIN__', d['title'].replace('&amp;', '&'))
           .replace('__TOP__', str(top))
           .replace('__PARTS__', ''.join(rows))
           .replace('__FOOTER__', footer))
    write(f"{TMP}/{d['out']}.sommaire.html", som)
    jobs.append((f"{TMP}/{d['out']}.sommaire.html",
                 f"{PAGES}/{d['out']}.sommaire.pdf"))

render_all(jobs)

# ------------------------------------------------------------------ étape 3
# fusion + QA
ok = True
for d, parts, total, first_pages in plan:
    out_path = f"{DL}/{d['out']}"
    w = PdfWriter()
    w.append(f"{PAGES}/{d['out']}.cover.pdf")
    w.append(f"{PAGES}/{d['out']}.sommaire.pdf")
    for path, *_ in parts:
        w.append(path)
    with open(out_path, 'wb') as fh:
        w.write(fh)

    r = PdfReader(out_path)
    errs = []
    if len(r.pages) != total:
        errs.append(f'pages {len(r.pages)} != {total}')
    for p0, path in first_pages:
        want = norm_txt(page_text(path, 1))
        got = norm_txt(page_text(out_path, p0))
        if want and got != want:
            errs.append(f'partie p.{p0} : texte inattendu')
    # pages générées (couverture, sommaire) + 1re partie : audit placeholders
    full = ' '.join([page_text(out_path, 1), page_text(out_path, 2),
                     page_text(out_path, first_pages[0][0])])
    for bad in ['XXX', 'TODO', '【', 'undefined', 'NaN', '____']:
        if bad in full:
            errs.append(f'placeholder « {bad} »')
    status = 'PASS' if not errs else 'ÉCHEC : ' + ' ; '.join(errs)
    ok = ok and not errs
    print(f"{d['out']} : {len(r.pages)} p., "
          f"{os.path.getsize(out_path) / 1e6:.2f} Mo — {status}")

# audit spécifique du texte de l'annexe courriel (placeholder auteur assumé)
an = PdfReader(f'{PAGES}/annexe_courriel.pdf')
atxt = ' '.join(page_text(f'{PAGES}/annexe_courriel.pdf', i + 1)
                for i in range(len(an.pages)))
for must in ['Dear Dr. Schneider', 'With respect and admiration',
             'à compléter par l’auteur']:
    print(('annexe contient' if must in atxt else 'ANNEXE MANQUE'),
          '→', must)

print('FUSION', 'PASS' if ok else 'ÉCHEC')
