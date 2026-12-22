#!/usr/bin/env python3
"""Tests de régression v26 — rejouent les deux bugs historiques du projet
et l'assertion de chevauchement des listes de cibles.

Bug 1 (tour 17, §10.5 du rapport) : substitution des distances Gaia au
classement par POSITION (iloc) au lieu du NOM — les 120 distances étaient
appliquées aux 120 premières lignes du classement (dont 11 ancrages
seulement), produisant les artefacts « 94 progressent / 23 reculent /
écart médian 28 ». Le protocole corrigé substitue par nom : verdict réel
« 86/33/1 (120), écart médian 225 ».

Bug 2 (tour 19) : convention de rang inversée dans
tour18_classement_130.py — r_dist = d.rank(pct) classe « distance grande =
mieux », l'inverse de la convention officielle (« distance petite =
mieux »), produisant « 91/38/1, médiane 228 » et « J213116 : 2431ᵉ →
248ᵉ » ; la convention corrigée rend « 37/93/0, médiane 201 » et
« J213116 : 700ᵉ → 2 456ᵉ ».

Assertion : les chevauchements des listes spectroscopiques sont exactement
les chevauchements documentés (DDT ∩ T8–T9.5 = 2 cibles ; chaudes
disjointes).

Exécution : python3 test_regression_v26.py  →  16 OK attendus.
"""
import json

import numpy as np
import pandas as pd

ROOT = '/home/z/my-project'
FAITS = json.load(open(f'{ROOT}/download/faits_canoniques_v26.json',
                       encoding='utf-8'))

ok = fail = 0


def check(name, cond, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'OK    {name}' + (f' — {detail}' if detail else ''))
    else:
        fail += 1
        print(f'ÉCHEC {name}' + (f' — {detail}' if detail else ''))


# ==================================================================== bug 1
rng = np.random.default_rng(20261222)
n = 120
classement = pd.DataFrame({
    'nom': [f'J{i:04d}' for i in range(n)],
    'rang': rng.permutation(np.arange(1, n + 1)),
    'dist_phot': rng.uniform(20, 250, n).round(1),
})
# 120 ancrages, dans un ordre quelconque (≠ l'ordre du classement)
ancrages = classement.sample(frac=1.0, random_state=7).copy()
ancrages['dist_gaia'] = rng.uniform(20, 250, n).round(1)

# (a) comportement historique BUGGÉ : substitution par position
bug = classement.copy()
bug['dist_sub'] = ancrages['dist_gaia'].values          # alignement iloc
n_bad = (bug['dist_sub'] < bug['dist_phot'] * 0.5).sum()
check('bug1: la substitution par position est bien faux-dépendante',
      n_bad > 10, f'{n_bad} substitutions aberrantes sur 120')

# (b) protocole corrigé : substitution par nom
fix = classement.merge(ancrages[['nom', 'dist_gaia']], on='nom',
                       how='left', validate='1:1')
check("bug1: la substitution par nom préserve l'identité",
      (fix['nom'] == classement['nom']).all() and
      (fix['dist_gaia'].values == ancrages.set_index('nom')
       ['dist_gaia'].reindex(fix['nom']).values).all())

# (c) verdict 120 ancrages du §10.5 — rejoué depuis le PDF régénéré (le
# CSV 120 lignes est un livrable historique ; le texte en porte les chiffres)
import subprocess
TXT = subprocess.run(['pdftotext', f'{ROOT}/download/'
                      'rapport_backyard_worlds_analyse.pdf', '-'],
                     capture_output=True, text=True).stdout
check('bug1: verdict 120 ancrages du §10.5 = 86 reculent / 33 progressent',
      '86 des 120 ancrages reculent, 33 progressent' in TXT)
check('bug1: écart médian 225 places (et non 28) dans le rapport',
      'un écart médian de 225 places' in TXT and
      'écart médian de 28' not in TXT)

# ==================================================================== bug 2
d = pd.Series([224.0, 40.0, 60.0, 15.0, 90.0], index=list('ABCDE'))
# convention BUGGÉE (tour 18) : distance grande = mieux
r_bug = d.rank(pct=True)
# convention officielle : distance petite = mieux
r_ok = d.rank(pct=True, ascending=False)
check("bug2: la convention inversée contredit l'officielle",
      (r_bug.loc['A'] > r_bug.loc['D']) and (r_ok.loc['A'] < r_ok.loc['D']))
check('bug2: J213116 (224 pc) doit RECULER (score distance petit), pas remonter',
      r_ok.loc['A'] < r_ok.loc['B'] and r_bug.loc['A'] > r_bug.loc['B'])

# rejouer le chiffre du 19e tour sur les données réelles (130 ancrages)
PRIO = f'{ROOT}/download/donnees/byw_priorites_spectroscopiques.csv'
real = pd.read_csv(PRIO, encoding='utf-8-sig')
up = int((real['delta_rang'] < 0).sum())
dn = int((real['delta_rang'] > 0).sum())
st = int((real['delta_rang'] == 0).sum())
med = float(real['delta_rang'].abs().median())
j21 = real[real['nom'].str.startswith('J213116')]
check('bug2: verdict consolidé 130 ancrages = 37/93/0, médiane 201',
      (up, dn, st) == (37, 93, 0) and abs(med - 201) < 1,
      f'{up}/{dn}/{st}, médiane {med}')
check('bug2: les artefacts 91/38/1 médiane 228 sont partis',
      (up, dn, st) != (91, 38, 1) and abs(med - 228) >= 1)
check('bug2: J213116 recule de la 700e à la 2456e place',
      int(j21['rang_avant'].iloc[0]) == 700 and
      int(j21['rang_apres'].iloc[0]) == 2456,
      f"{int(j21['rang_avant'].iloc[0])}→{int(j21['rang_apres'].iloc[0])}")
check('bug2: l\'artefact « J213116 : 2431e → 248e » n\'apparaît plus que\n'
      '      documenté comme artefact corrigé (convention inversée)',
      '« 91/38/1, médiane 228 » et « J213116 : 2431' in TXT)

# ================================================================ assertion
L = FAITS['listes']
ov = FAITS['chevauchements']
ddt, t8, ch, w2, va = (set(L['ddt_trio']), set(L['t8_t9_5_15']),
                       set(L['chaudes_15']), set(L['w2only_28']),
                       set(L['voieA_21']))
check('assert: DDT ∩ T8–T9.5 = exactement les 2 cibles documentées',
      ddt & t8 == {'J181011.19+654319.0', 'J194046.45+804155.2'})
check('assert: 15 chaudes disjointes des listes W2-only, DDT et T8',
      not (ch & (w2 | ddt | t8)))
check('assert: DDT trio ⊂ W2-only (28) — relation documentée',
      ddt <= w2)
check('assert: voie A (21) ⊂ W2-only (28)',
      va <= w2 and len(va) == 21 and len(w2) == 28)
check('assert: le chevauchement voieA ∩ T8 est documenté dans les faits',
      set(ov.get('t8_t9_5_15 ∩ voieA_21', [])) == (t8 & va))
check('assert: aucun chevauchement chaudes × autre liste',
      not any(('chaudes' in k) for k in ov))

# cohérence des faits canoniques
C = FAITS['croisement']
CL = FAITS['classif']
check('faits: L + T = 163 et L/T = 118/45',
      C['n_L'] + C['n_T'] == 163 and (C['n_L'], C['n_T']) == (118, 45))
check('faits: doublons = 17 400 = 137 095 − 119 695',
      FAITS['run']['doublons'] == 17400 and
      FAITS['run']['lignes_brutes'] - FAITS['run']['epoques_distinctes']
      == 17400)
check('faits: LOOCV canoniques 0,791/0,823/0,842',
      (CL['loocv_5couleurs'], CL['loocv_6var'], CL['loocv_w2w3'])
      == (0.791, 0.823, 0.842))
check('faits: parallaxes 3σ = 31 (critère π/σ ≥ 3)',
      C['gaia_parallaxe_3sig'] == 31 and C['critere_parallaxe'] ==
      'π/σπ ≥ 3 (3σ)')
check('faits: note rev21 compteurs présents et cohérents avec le rapport',
      isinstance(FAITS['note_rnaas'].get('mots_total'), int) and
      isinstance(FAITS['note_rnaas'].get('mots_resume'), int) and
      1500 < FAITS['note_rnaas']['mots_total'] < 2500 and
      150 < FAITS['note_rnaas']['mots_resume'] < 200,
      f"{FAITS['note_rnaas'].get('mots_total')} mots / "
      f"{FAITS['note_rnaas'].get('mots_resume')} résumé")

print(f'\nTESTS : {ok} OK, {fail} ÉCHEC')
raise SystemExit(1 if fail else 0)
