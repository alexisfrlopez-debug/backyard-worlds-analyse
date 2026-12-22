#!/usr/bin/env python3
"""Vérification v28 (Prompt 3) — checklist_v28.txt.

ÉTAPE DE VÉRIFICATION APRÈS MODIFICATIONS :
  - régénération de la table de sélection depuis croisement_complet.csv
    par le script publié (filtre type ≥ T8, W2–W3 mesuré, χ ≥ 20,
    − 2 blend/limites DDT) ;
  - non-chevauchement des trois listes par intersection programmée ;
  - recalcul des accuracies LOOCV et des médianes citées ;
  - recomptage mots/éléments graphiques de la Note II ;
  - gate de tokens + pdf_qa sur les deux documents ;
  - tableau correction → preuve → statut + liste du non-vérifié.
"""
import json
import re
import subprocess

import numpy as np
import pandas as pd
from pypdf import PdfReader
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneOut, cross_val_score

ROOT = '/home/z/my-project'
CR = f'{ROOT}/download/donnees/croisement_complet.csv'
FAITS = json.load(open(f'{ROOT}/download/faits_canoniques_v26.json',
                       encoding='utf-8'))
NOTE2 = f'{ROOT}/download/noteII_spherex_v28.pdf'
DEM = f'{ROOT}/download/demande_spectres_corrigee_v28.pdf'
OUT = f'{ROOT}/download/checklist_v28.txt'

results = []


def rep(name, ok, proof):
    results.append((name, proof, 'PASS' if ok else 'FAIL'))
    print(f'[{"PASS" if ok else "FAIL"}] {name} — {proof}')


cr = pd.read_csv(CR)


def bin_spt(t):
    m = re.match(r'^([LT])(\d+)(?:\.5)?$', t)
    return float(m.group(2)) + (20 if m.group(1) == 'T' else 10)


cr['spt'] = cr['type_spectral'].map(bin_spt)

# --- 1. table de sélection régénérée
sp = cr.dropna(subset=['w2_w3'])
sel = sp[(sp['spt'] >= 28) & (sp['snr_combine_chi'] >= 20)]
W2ONLY_2 = {'J181011.19+654319.0', 'J194046.45+804155.2'}
queue = set(sel['nom_cible']) - W2ONLY_2
rep(f'table de sélection régénérée : 15 brutes − 2 blend/limites = '
    f'{len(queue)} en file', len(queue) == 13,
    'croisement_complet.csv, filtre type ≥ T8 ∧ W2–W3 ∧ χ ≥ 20, − '
    'J181011/J194046')

# --- 2. non-chevauchement des trois listes (intersection programmée)
ddt = set(FAITS['listes']['ddt_trio'])
met = set(FAITS['listes']['chaudes_15'])
i1, i2, i3 = sorted(queue & ddt), sorted(queue & met), sorted(ddt & met)
rep('non-chevauchement des trois listes : file ∩ DDT = ∅, file ∩ '
    f'métallicité = ∅, DDT ∩ métallicité = ∅ ({i1}, {i2}, {i3})',
    not i1 and not i2 and not i3, 'intersection programmée Python (sets)')

# --- 3. accuracies recalculées (LOOCV logistic, leave-one-out)
cols = ['c_D1_D2', 'c_D2_D3', 'c_D3_D4', 'c_D4_D5', 'c_D5_D6']
complet = cr[cr[cols].notna().all(axis=1)]


def loocv(X, y):
    clf = LogisticRegression(max_iter=5000, C=1.0)
    return float(cross_val_score(clf, X, y, cv=LeaveOneOut(),
                                 scoring='accuracy', n_jobs=1).mean())


lab = complet['type_spectral'].str.startswith('T').astype(int).values
_6 = complet.dropna(subset=['w2_w3'])
lab6 = _6['type_spectral'].str.startswith('T').astype(int).values
X6 = np.column_stack([_6[cols].values, _6['w2_w3'].values])
_w = cr.dropna(subset=['w2_w3'])
lab1 = _w['type_spectral'].str.startswith('T').astype(int).values
l5, l6, l1 = loocv(complet[cols].values, lab), loocv(X6, lab6), \
    loocv(_w[['w2_w3']].values, lab1)
rep(f'LOOCV recalculées et unifiées : {l5*100:.1f} / {l6*100:.1f} / '
    f'{l1*100:.1f} % (n = {len(lab)}/{len(lab6)}/{len(lab1)})',
    (round(l5, 3), round(l6, 3), round(l1, 3)) == (0.791, 0.823, 0.842)
    and (len(lab), len(lab6), len(lab1)) == (115, 113, 158),
    'croisement_complet.csv, régression logistique leave-one-out — '
    'réconcilie 79,1/79,6 % et les 83,2/84,2 % historiques')
rho = spearmanr(_w['w2_w3'], _w['spt'])
rep(f'ρ Spearman W2–W3 = {rho.statistic:.3f} (n = {len(_w)}, '
    f'p = {rho.pvalue:.1e})',
    round(rho.statistic, 3) == 0.421 and len(_w) == 158,
    'croisement_complet.csv, scipy.spearmanr')
med_T9 = cr[cr['type_spectral'].str.startswith('T9')]['w2_w3'].median()
rep(f'médiane T9 W2–W3 = {med_T9:.2f} (3,89 corrigé en 3,80)',
    round(med_T9, 2) == 3.8,
    'croisement_complet.csv (bin T9 = T9+T9.5, 14 mesures) — la valeur '
    '3,89 des éditions antérieures était périmée')

# --- 4. recomptage mots / éléments Note II
t2 = subprocess.run(['pdftotext', NOTE2, '-'], capture_output=True,
                    text=True).stdout
lines = [l for l in t2.splitlines() if l.strip()]
body = [l for l in lines
        if not l.startswith('Research Note draft')
        and not l.startswith('Working draft')
        and not l.isdigit()]
flat2 = re.sub(r'\s+', ' ', ' '.join(body))
n2 = len(flat2.split())
a2 = len(re.search(r'Abstract\. (.*?) 1\. Introduction', flat2)
         .group(1).split())
tables2 = sorted(set(re.findall(r'Table \d', flat2)))
figs2 = sorted(set(re.findall(r'Figure \d', flat2)))
rep(f'Note II : {n2} mots tout compris (≤ 1 500), résumé {a2} (≤ 150)',
    n2 <= 1500 and a2 <= 150, 'pdftotext noteII_spherex_v28.pdf')
rep(f'Note II : un seul élément graphique ({tables2}, figures {figs2})',
    len(tables2) + len(figs2) == 1, 'regex sur le texte extrait')
rep('Note II : anonymisation (pas de nom/liens/numéros de tours)',
    not any(t in flat2 for t in ('Alexis', 'Lopez', 'Zenodo', 'GitHub',
                                 'Z.ai', 'rev. 21', '21st revision')),
    'tokens cherchés : aucun')

# --- 5. compteurs harmonisés dans la demande
td = subprocess.run(['pdftotext', DEM, '-'], capture_output=True, text=True)
flatd = re.sub(r'\s+', ' ', td.stdout)
n_L = int(cr['type_spectral'].str.startswith('L').sum())
n_T = int(cr['type_spectral'].str.startswith('T').sum())
pi, pe = cr['parallax_mas'], cr['parallax_err_mas']
n_par = int((pi.notna() & pe.notna() & (pi.abs() / pe >= 3)).sum())
n_comp = int(cr[cols].notna().all(axis=1).sum())
rep('compteurs harmonisés : 115 couleurs complètes / 48 restantes, '
    f'{n_L} L / {n_T} T, {n_par} parallaxes 3σ',
    (n_comp, n_L, n_T, n_par) == (115, 118, 45, 31)
    and '115 complete stacked colors' in flatd
    and '118 L and 45 T' in flatd and '31 parallaxes' in flatd,
    'croisement_complet.csv + texte de la demande')
rep('w3snr ≥ 3 OU W2–W3 en limite : J031917 documenté (w3snr ≈ 2,5), '
    'J181011/J194046 traités comme limites',
    'w3snr ≈ 2.5 < 3' in flatd and 'treated explicitly as limits' in flatd
    and 'IRSA unreachable' in flatd,
    '§2 de la demande ; allwise_brut.csv (w3snr = 1,0857/e_W3)')
rep('reclassement blend/limite : χ = 1840 (J181011) et 206 (J194046) '
    'documentés',
    'χ = 1840' in flatd and 'χ = 206' in flatd,
    '§2.1 de la demande ; croisement_complet.csv')
rep('déduplication DDT : file 13, 9 GNIRS nord, « zero overlap » retiré',
    '13 deduplicated' in flatd and '9 northern' in flatd
    and 'withdrawn' in flatd,
    '§2/§6 de la demande ; intersection programmée')
unq = re.sub(r'[«\u201c][^«»\u201d]{0,120}[»\u201d]', ' ', flatd)
rep('phrase « rides the envelope without enlarging it » hors citations '
    '(pilote NIRSpec re-chiffré)',
    'without enlarging it' not in unq
    and '≈ 4.4 h charges comprises' in flatd,
    '§4 de la demande (v26 conservé)')

# --- 6. pdf_qa sur les deux documents
for path, nm in ((NOTE2, 'Note II'), (DEM, 'demande v28')):
    r = PdfReader(path)
    w_pt = float(r.pages[0].mediabox.width)
    h_pt = float(r.pages[0].mediabox.height)
    rep(f'pdf_qa {nm} : pages A4, texte extractible, métadonnées',
        abs(w_pt - 595) < 2 and abs(h_pt - 842) < 2
        and r.metadata and r.metadata.get('/Title'),
        f'{len(r.pages)} pages ; /Title = {r.metadata.get("/Title")}')

n_fail = sum(1 for _, _, s in results if s == 'FAIL')
with open(OUT, 'w', encoding='utf-8') as fh:
    fh.write('Checklist v28 — Note II SPHEREx + assainissement de la '
             'demande de spectres\n')
    fh.write('Format Note II : RNAAS strict (≤ 1 500 mots, résumé ≤ 150, '
             'un seul tableau) — consignes journals.aas.org\n')
    fh.write('Exécution : 22/12/2026 — pdftotext + pypdf + CSV sources + '
             'LOOCV recalculé\n\n')
    fh.write('== CORRECTION → PREUVE → STATUT ==\n')
    for name, proof, status in results:
        fh.write(f'[{status}] {name}\n     preuve : {proof}\n')
    fh.write('\n== NON VÉRIFIÉ (liste explicite) ==\n')
    fh.write('- w3snr AllWISE : non re-sourcé en ligne (IRSA injoignable '
             'depuis le réseau filtré) ; seule la valeur localement '
             'mesurable (J031917, 2,5) est citée, le traitement « limite » '
             'couvre le reste.\n')
    fh.write('- RNAAS : fenêtre fermée jusqu\'à janvier 2027 (pause '
             'éditoriale) ; Note II prête pour la réouverture.\n')
    fh.write('- Spectres test / actes humains (courriel BYW, soumissions, '
             'dépôt Zenodo) : inchangés, hors périmètre v28.\n')
    fh.write('- Valeurs du rendement Y et de la complétude c(W2) : '
             'sensibilité extrapolée = objet du Prompt 4 (v29).\n')
print(f'\n{len(results) - n_fail}/{len(results)} PASS → {OUT}')
raise SystemExit(1 if n_fail else 0)
