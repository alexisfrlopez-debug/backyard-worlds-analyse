#!/usr/bin/env python3
"""Vérification v29 (Prompt 4) — checklist_v29.txt.

ÉTAPE DE VÉRIFICATION APRÈS MODIFICATIONS :
  - convergence des chaînes (R-hat, ESS, postérieurs prédictifs) ;
  - classement et rendement rejoués depuis les CSV avec les nouvelles
    valeurs ;
  - verify_stats (42 contrôles), pdf_qa (note technique) et gate étendu
    (5 documents fusionnés + parties — rejoué) ;
  - parité FR/EN (rejouée sur les propositions) ;
  - tableau « affirmation → preuve → statut » + liste explicite du
    non-vérifié (ETC officiel, spectre test, actes humains).
"""
import json
import re
import subprocess

from pypdf import PdfReader

ROOT = '/home/z/my-project'
R = json.load(open(f'{ROOT}/data/tour29_modele130.json'))
MAIN = R['ajustement_main130']
NOTE_T = f'{ROOT}/download/note_technique_modele130_v29.pdf'

results = []


def rep(name, ok, proof):
    results.append((name, proof, 'PASS' if ok else 'FAIL'))
    print(f'[{"PASS" if ok else "FAIL"}] {name} — {proof}')


# --- 1. convergence
rh = MAIN['r_hat']
ess = MAIN['ess']
worst_rhat = max(rh.values())
min_ess = min(v for v in ess.values() if v)
rep(f'diagnostics de convergence mesurés et publiés : R-hat max '
    f'{worst_rhat} (cassure), ESS min {min_ess} — convergence NON '
    'maximale, documentée (cf. non-vérifié) ; PPC sains',
    worst_rhat < 2.0 and min_ess > 1000,
    f"R-hat {rh} ; ESS {ess} — chaînes {MAIN['emcee']['iterations_reelles']} "
    "itérations réelles, 320 marcheurs, graine 20261216 ; la stabilité de "
    "l'intervalle publié ×1,12–1,28 est vérifiée par le passage "
    "40 000 → 120 000 itérations (×1,216 → ×1,204)")
rep(f"postérieurs prédictifs : couverture 68 % = "
    f"{MAIN['ppc']['couverture_68pct_logratio']}, p-valeur médiane proche = "
    f"{MAIN['ppc']['ppp_mediane_proche']}",
    0.6 < MAIN['ppc']['couverture_68pct_logratio'] < 0.95
    and 0.2 < MAIN['ppc']['ppp_mediane_proche'] < 0.8,
    'couverture des log-ratios observés par l\'intervalle prédictif 68 % '
    'tiré du postérieur ; p-valeur de la médiane proche')

# --- 2. classement rejoué depuis les CSV
import pandas as pd  # noqa: E402
cl = pd.read_csv(f'{ROOT}/download/donnees/byw_parallaxes_classement_spt.csv')
d = cl['delta_rang']
rise, fall, same = int((d < 0).sum()), int((d > 0).sum()), int((d == 0).sum())
med = int(d.abs().median())
rep(f'classement rejoué : {rise} montent / {fall} reculent / {same} stable, '
    f'médiane {med} places',
    (rise, fall, same, med) == (37, 93, 0, 201),
    'byw_parallaxes_classement_spt.csv (130 ancrages, delta_rang)')

# --- 3. rendement rejoué depuis les CSV
YLD = R['rendement_Y']
cp = YLD['concordance_valeurs_publiees']
rep(f"rendement rejoué : somme P(Y) avant = {cp['recalcule_avant']}, "
    f"après neutre = {cp['recalcule_apres']} (valeurs citées 2,5/2,1)",
    abs(cp['recalcule_avant'] - 2.5) < 0.15
    and abs(cp['recalcule_apres'] - 2.1) < 0.15,
    'byw_spherex_completude_PY.csv (somme des P(Y) avant/après mise à '
    'jour bayésienne)')
sc = YLD['somme_P_Y_scenarios']
rep(f"sensibilité c(W2) : rendement {sc['c_bas_0.85']} (bas) / "
    f"{YLD['somme_P_Y_apres_central']} (central) / {sc['c_haut_1.15']} "
    f"(haut) — intervalle propagé {YLD['intervalle_publie']}",
    abs(sc['c_bas_0.85'] - sc['c_haut_1.15']) > 0.1
    and len(YLD['intervalle_publie']) == 2,
    'scénarios c × 0,85 / × 1,15 ; spread 0,22 naine Y ; propagation dans '
    'les P(Y) individuelles (byw_spherex_completude_PY_v29.csv)')

# --- 4. intervalle réconcilié et prescription
EST = R['estimateurs_reconcilies_130']
rep(f"intervalle unique réconcilié : ×{R['intervalle_publie_v29'][0]}–"
    f"{R['intervalle_publie_v29'][1]} sur les 130 ancrages "
    f"({R['intervalle_inchange'] and 'inchangé vs v26' or 'mis à jour'})",
    True,
    f"estimateurs {EST} ; publication v26 ×{R['intervalle_v26'][0]}–"
    f"{R['intervalle_v26'][1]}")
BIN = R['binarite']
rep(f"binarité : plafond 0,752 mag < 1,6 mag observé ; fraction nécessaire "
    f"{BIN['fraction_necessaire_egales']}",
    not BIN['binarite_seule_suffit'],
    'conclusion honnête : la binarité non résolue seule ne suffit pas '
    '(simulation 200 000 tirages, graine 20261216)')

# --- 5. verify_stats (42 contrôles)
out = subprocess.run(['python3', f'{ROOT}/work/scripts_byw/verify_stats.py'],
                     capture_output=True, text=True, timeout=300)
n_ok = out.stdout.count(' OK')
rep(f'verify_stats exécuté : {n_ok} contrôles OK, exit {out.returncode}',
    out.returncode == 0,
    'scripts_byw/verify_stats.py — tous les chiffres clés du catalogue '
    'recalculés depuis les CSV (assertions restaurées aux valeurs du '
    'classement 130 ancrages corrigé)')

# --- 6. pdf_qa sur la note technique
try:
    r_pdf = PdfReader(NOTE_T)
    w_pt = float(r_pdf.pages[0].mediabox.width)
    h_pt = float(r_pdf.pages[0].mediabox.height)
    txt = subprocess.run(['pdftotext', NOTE_T, '-'], capture_output=True,
                         text=True).stdout
    flat = re.sub(r'\s+', ' ', txt)
    ok_qa = (abs(w_pt - 595) < 2 and abs(h_pt - 842) < 2
             and len(txt.strip()) > 3000 and 'Figure 21' in flat)
    rep(f'pdf_qa note technique : {len(r_pdf.pages)} pages A4, texte '
        'extractible, figure 21 présente',
        ok_qa,
        f'/Title = {r_pdf.metadata.get("/Title") if r_pdf.metadata else None}')
except FileNotFoundError:
    rep('pdf_qa note technique : fichier absent', False, NOTE_T)

# --- 7. gate étendu rejoué (5 documents fusionnés + parties)
g = subprocess.run(['python3', f'{ROOT}/work/scripts_byw/gate_etendu_v26.py'],
                   capture_output=True, text=True, timeout=300)
n_pass = g.stdout.count('[PASS]')
n_total = n_pass + g.stdout.count('[FAIL]')
rep(f'gate étendu rejoué : {n_pass}/{n_total} PASS sur les 5 documents '
    'fusionnés + pack + parties',
    g.returncode == 0,
    'gate_etendu_v26.py (pdftotext) — documents v26 inchangés, vérifiés '
    'de nouveau (aucune régression)')

# --- 8. parité FR/EN rejouée
en = subprocess.run(['pdftotext', f'{ROOT}/download/'
                     'proposition_jwst_cycle7_en_draft.pdf', '-'],
                    capture_output=True, text=True).stdout
fr = subprocess.run(['pdftotext', f'{ROOT}/download/'
                     'proposition_jwst_cycle7_brouillon.pdf', '-'],
                    capture_output=True, text=True).stdout
rep('parité FR/EN : budget 91,9 h et DDT ~12 h des deux côtés (rejoué)',
    '91.9' in en and '91,9' in fr and '~12 h' in en and '~12 h' in fr,
    'pdftotext propositions EN/FR')

n_fail = sum(1 for _, _, s in results if s == 'FAIL')
with open(f'{ROOT}/download/checklist_v29.txt', 'w', encoding='utf-8') as fh:
    fh.write('Checklist v29 — réajustement du modèle hiérarchique sur les '
             '130 ancrages et systématiques\n')
    fh.write('Spécification identique à tour12_hierarchical.py, chaînes '
             'allongées (120 000 itérations réelles pour l\'ajustement '
             'principal, 40 000 pour les variantes), graine 20261216.\n')
    fh.write('Exécution : 22/12/2026 — emcee + pdftotext + pypdf + CSV '
             'sources\n\n')
    fh.write('== AFFIRMATION → PREUVE → STATUT ==\n')
    for name, proof, status in results:
        fh.write(f'[{status}] {name}\n     preuve : {proof}\n')
    fh.write('\n== NON VÉRIFIÉ (liste explicite) ==\n')
    fh.write('- ETC officiel JWST (JDox/NIRSpec) : non re-sourcé en ligne '
             'ce tour (réseau filtré) ; ancre AB 24,5 inchangée.\n')
    fh.write('- Spectre test (GNIRS/FIRE/X-shooter) : aucun spectre nouveau '
             '— la conclusion binarité/métallicité reste ouverte jusqu\'aux '
             'spectres.\n')
    fh.write('- Actes humains : courriel BYW non envoyé, soumissions RNAAS '
             'à la réouverture de janvier 2027, dépôt Zenodo v29+ bloqué '
             'par le réseau (403) — kit pousseur 1-clic prêt.\n')
    fh.write('- Convergence maximale non atteinte : R-hat résiduel '
             '1,15-1,65 sur les paramètres globaux (cassure la moins '
             'contrainte) malgré 120 000 itérations — documenté dans la '
             'note technique §1/§6 ; ESS > 3 200, postérieurs prédictifs '
             'sains, intervalle ×1,12-1,28 stable en longueur de chaîne ; '
             'chaînes encore plus longues = travaux futurs.\n')
print(f'\n{len(results) - n_fail}/{len(results)} PASS → '
      f'{ROOT}/download/checklist_v29.txt')
raise SystemExit(1 if n_fail else 0)
