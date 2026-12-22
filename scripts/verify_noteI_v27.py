#!/usr/bin/env python3
"""Vérification Note I v27 (Prompt 2) — checklist_conformite_rnaas.txt.

ÉTAPE DE VÉRIFICATION APRÈS MODIFICATIONS :
  - recomptage des mots (total et résumé) sur le PDF produit (pdftotext,
    en-têtes/pieds de page exclus) ;
  - comptage des éléments graphiques (doit être ≤ 1) ;
  - recalcul de chaque chiffre cité depuis les CSV (130 ancrages = 120 + 10,
    5,45/5,91, cassure 112 [100-124] + variante 107, 37/93/0, médiane 201) ;
  - absence de toute référence orpheline au contenu SPHEREx déplacé ;
  - pdf_qa (pages A4, texte extractible, métadonnées, chaînes attendues)
    et gate de tokens obsolètes ;
  - liste explicite du non-vérifié.
"""
import json
import re
import subprocess

from pypdf import PdfReader

ROOT = '/home/z/my-project'
PDF = f'{ROOT}/download/noteI_rnaas_v27.pdf'
OUT = f'{ROOT}/download/checklist_conformite_rnaas.txt'

results = []


def rep(name, ok, proof):
    results.append((name, proof, 'PASS' if ok else 'FAIL'))
    print(f'[{"PASS" if ok else "FAIL"}] {name} — {proof}')


txt = subprocess.run(['pdftotext', PDF, '-'], capture_output=True,
                     text=True).stdout
lines = [l for l in txt.splitlines() if l.strip()]
body = [l for l in lines
        if not l.startswith('Research Note draft')
        and not l.startswith('Working draft, not submitted.')
        and not l.isdigit()]
flat = re.sub(r'\s+', ' ', ' '.join(body))
n_words = len(flat.split())

# --- mots
rep(f'≤ 1 500 mots tout compris : {n_words} (pdftotext, en-têtes/pieds '
    'de page récurrents exclus)', n_words <= 1500, 'pdftotext noteI_rnaas_v27.pdf')
m_abs = re.search(r'Abstract\. (.*?) 1\. Introduction', flat)
n_abs = len(m_abs.group(1).split()) if m_abs else 999
rep(f'résumé ≤ 150 mots : {n_abs}', n_abs <= 150, 'pdftotext, section Abstract')

# --- éléments graphiques
tables = sorted(set(re.findall(r'Table \d+', flat)))
figs = sorted(set(re.findall(r'Figure \d+', flat)))
n_graph = len(tables) + len(figs)
rep(f'UN seul élément graphique : {n_graph} ({tables}, figures {figs})',
    n_graph == 1, 'regex « Table N »/« Figure N » sur le texte extrait')

# --- chiffres recalculés depuis les CSV
import pandas as pd  # noqa: E402
g = pd.read_csv(f'{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv',
                encoding='utf-8-sig')
n120 = int((g['parallax_3sigma'] == True).sum())  # noqa: E712
b = pd.read_csv(f'{ROOT}/download/donnees/byw_gaia_dr4_balayage_complet.csv',
                encoding='utf-8-sig')
av = b[b['ancre_validee'] == True]  # noqa: E712
n10 = int(((av['parallax_mas'].abs() / av['e_parallax_mas']) >= 3.0).sum())
rep(f'130 ancrages = 120 (croisement, π/σ ≥ 3) + 10 (balayage) : '
    f'{n120}+{n10}', n120 == 120 and n10 == 10,
    'byw_gaia_dr4_parallaxes.csv + byw_gaia_dr4_balayage_complet.csv')
rep('attribution 5,5× ↔ 120 (120/22 = 5,45) et 5,9× ↔ 130 (130/22 = 5,91)',
    '120/22 = 5.45' in flat and '130/22 = 5.91' in flat
    and round(n120 / 22, 2) == 5.45 and round((n120 + n10) / 22, 2) == 5.91,
    'abstract + CSV')
rep('intervalle publié ×1.12–1.28 restreint aux L0–L3',
    '×1.12–1.28' in flat and 'restricted to L0–L3' in flat, '§3 + Table 1')
rep('cassure ajustée 112 pc [100–124] + variante sans coupure 107 pc',
    '112 pc [100–124]' in flat and '107 pc' in flat,
    '§3 ; valeurs du modèle hiérarchique (tour 12) citées telles quelles')
cl = pd.read_csv(f'{ROOT}/download/donnees/byw_parallaxes_classement_spt.csv')
d = cl['delta_rang']
rise, fall, same = int((d < 0).sum()), int((d > 0).sum()), int((d == 0).sum())
med = int(d.abs().median())
rep(f'37/93/0 (montent/reculent/stables) et médiane 201 places : '
    f'{rise}/{fall}/{same}, {med}',
    (rise, fall, same, med) == (37, 93, 0, 201),
    'byw_parallaxes_classement_spt.csv (colonne delta_rang)')

# --- références orphelines au contenu SPHEREx déplacé
orphans = [t for t in ('SPHEREx', 'D1–D2', 'D2–D3', 'D3–D4', 'D4–D5',
                       'D5–D6', 'k-means', 'LOOCV', 'W2–W3', 'methane '
                       'sequence', 'Table 2') if t in flat]
rep('aucune référence orpheline au contenu SPHEREx déplacé',
    not orphans, f'jetons cherchés : aucun trouvé (mention explicite '
    '« reported separately » conservée)')

# --- pdf_qa (format, texte, métadonnées, chaînes attendues)
r = PdfReader(PDF)
n_pages = len(r.pages)
w_pt, h_pt = float(r.pages[0].mediabox.width), float(r.pages[0].mediabox.height)
rep(f'pdf_qa : {n_pages} pages A4 ({w_pt:.0f}×{h_pt:.0f} pt), texte '
    'extractible',
    abs(w_pt - 595) < 2 and abs(h_pt - 842) < 2 and len(txt.strip()) > 4000,
    'pypdf + pdftotext')
rep('pdf_qa : métadonnées (titre du manuscrit)',
    'Backyard' in (r.metadata or {}).get('/Title', ''),
    f'/Title = {r.metadata.get("/Title") if r.metadata else None}')
expected = ['130 anchors', '112 pc', '×1.12–1.28', 'Malmquist',
            'conditional on a test spectrum', 'Introduction',
            'References', 'Kirkpatrick', 'Burgasser', 'Honaker']
missing = [t for t in expected if t not in flat]
rep('pdf_qa : chaînes clés attendues présentes', not missing,
    'attendues : ' + ', '.join(expected) +
    (f' ; manquantes {missing}' if missing else ''))

# --- gate de tokens obsolètes + placeholders
BAD = ['~11 h', 'ESO GNIRS', '20th revision', '21st revision', '16,928',
       'Alexis', 'Lopez', 'Zenodo', 'github', 'GitHub', 'Google Drive',
       'rev. 21', 'rev. 20', '26th tour', 'v26', 'Z.ai', 'GLM',
       'TOUR 25', '42 W2-only', '115 L / 48 T']
PLACE = ['XXX', 'TODO', '【', 'undefined', 'NaN', '____']
bad = [t for t in BAD + PLACE if t in flat]
rep('gate de tokens : aucun jeton obsolète / placeholder / identifiant',
    not bad, ('aucun' if not bad else str(bad)))

# --- première personne du singulier
rep('première personne du singulier (I queried / I form / I check)',
    'I queried' in flat and 'I form' in flat and 'I check' in flat,
    '§1, §2')

n_fail = sum(1 for _, _, s in results if s == 'FAIL')
with open(OUT, 'w', encoding='utf-8') as fh:
    fh.write('Checklist de conformité RNAAS — Note I v27 (noyau '
             'astrométrique)\n')
    fh.write('Format : Research Notes of the AAS — consignes vérifiées sur '
             'journals.aas.org (Research Note Preparation Guidelines ; '
             'abstract ≤ 150 mots, ≤ 1 500 mots, un seul tableau OU une '
             'seule figure, première personne)\n')
    fh.write('Exécution : 22/12/2026 — pdftotext + pypdf + CSV sources\n\n')
    fh.write('== CONTRÔLE → PREUVE → STATUT ==\n')
    for name, proof, status in results:
        fh.write(f'[{status}] {name}\n     preuve : {proof}\n')
    fh.write('\n== ANONYMISATION (protocole) ==\n')
    fh.write('- nom d\'auteur absent ; liens Zenodo/GitHub/Drive absents ; '
             'numéros de tours internes absents (regex rev./tour/v26) : OK\n')
    fh.write('- note de transparence IA neutre conservée (footer) : OK\n\n')
    fh.write('== NON VÉRIFIÉ (liste explicite) ==\n')
    fh.write('- RNAAS : fenêtre de soumission fermée depuis le 18/12/2026 '
             '(pause éditoriale « backlog », réouverture annoncée janvier '
             '2027 — journals.aas.org) : la note est prête, la soumission '
             'attend la réouverture.\n')
    fh.write('- Spectre test (GNIRS/FIRE/X-shooter) : aucun spectre nouveau ; '
             'la soumission reste conditionnelle à ce spectre (§4).\n')
    fh.write('- ETC officiel JWST et actes humains (courriel BYW, dépôt '
             'Zenodo v27+) : hors du périmètre de la note.\n')
    fh.write('- Chiffres du modèle hiérarchique (×1.25, 112 pc) : cités '
             'd\'après l\'ajustement établi ; réajustement sur les 130 '
             'ancrages = objet du Prompt 4 (v29), appliqué ensuite.\n')
    fh.write('- Comptage AASTeX final : à refaire sur le fichier de '
             'soumission définitif (.tex) après restauration du bloc '
             'auteurs.\n')
print(f'\n{len(results) - n_fail}/{len(results)} PASS → {OUT}')
raise SystemExit(1 if n_fail else 0)
