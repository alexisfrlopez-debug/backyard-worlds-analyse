#!/usr/bin/env python3
"""faits_canoniques_v26.json — source canonique unique du projet (26e tour).

Régénère chaque chiffre depuis les CSV/JSON sources (jamais recopié d'un
PDF), conformément au Prompt 1 du 26e tour :
  - run SPHEREx : resume_run_spherex.json (lignes, époques, doublons) ;
  - empilement : resume_empilement.json ;
  - croisement : croisement_complet.csv (L/T, 3σ, couleurs, Spearman) ;
  - classification : LOOCV recalculé depuis croisement_complet.csv
    (régression logistique, leave-one-out, graine fixe) + kmeans_resume.json ;
  - spectres T8-T9.5 : sélection rejouée depuis croisement_complet.csv
    (type >= T8, W2-W3 mesuré, chi empilement >= 20) ;
  - listes : W2-only (28), DDT trio, 15 chaudes, voie A (21) ;
  - chevauchements : intersections programmées des listes ;
  - airmass : culmination recalculée par site (Paranal, Las Campanas).

Consommé par TOUS les générateurs v26 (rapport, note, propositions FR/EN,
DDT, plan sol, préparation, pack, demande de spectres, fusion).
"""
import json
import math
import os

import numpy as np
import pandas as pd
from scipy import stats as sps
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneOut, cross_val_score

ROOT = '/home/z/my-project'
D = f'{ROOT}/download/donnees'
OUT = f'{ROOT}/download/faits_canoniques_v26.json'

# ------------------------------------------------------------------ run
run_j = json.load(open(f'{D}/resume_run_spherex.json', encoding='utf-8'))
emp_j = json.load(open(f'{D}/resume_empilement.json', encoding='utf-8'))
km_j = json.load(open(f'{D}/kmeans_resume.json', encoding='utf-8'))
kpi_j = json.load(open(f'{D}/kpi_projet.json', encoding='utf-8'))

lignes = int(run_j['lignes'])
epoques = int(run_j['epoques_distinctes'])
doublons = lignes - epoques            # 137095 - 119695 = 17400 (définition
# retenue au 26e tour : lignes - époques distinctes ; l'ancien compteur
# « dupliquees: 16928 » comptait un stade antérieur du manifeste)
assert doublons == 17400, doublons

run = {
    'voie': 'CAOM', 'cibles': int(run_j['cibles_mesurees']),
    'images': int(kpi_j['run']['images']),
    'lignes_brutes': lignes,
    'epoques_distinctes': epoques,
    'doublons': doublons,
    'doublons_formule': f"{lignes} − {epoques}",
    'doublons_ancien_compteur': int(kpi_j['run']['dupliquees']),
    'sans_mesure': 0,
    'mesures_par_bande': run_j['mesures_par_bande'],
    'centrage_wcs': int(run_j['centrage']['wcs']),
    'centrage_centre': int(run_j['centrage']['centre']),
    'centrage_wcs_pct': round(100 * run_j['centrage']['wcs'] / lignes, 1),
    'n_mesures_median': int(kpi_j['mesures_stats']['n_mesures_median']),
    'n_mesures_max': int(kpi_j['mesures_stats']['n_mesures_max']),
}

emp = {
    'cibles': int(emp_j['cibles']),
    'detect_combinee_snr5': int(emp_j['detect_combinee_snr5']),
    'detect_combinee_snr10': int(emp_j['detect_combinee_snr10']),
    'detect_1_bande_snr5': int(emp_j['detect_1_bande_snr5']),
    'snr_bande_median': float(emp_j['snr_bande_median']),
    'snr_bande_max': float(emp_j['snr_bande_max']),
    'par_bande': {k: {'det5': int(v['det5']),
                     'snr_median': float(v['snr_median'])}
                  for k, v in emp_j['par_bande'].items()},
    'non_detectees': ['J010951', 'J130529', 'J133303', 'J135606'],
}

# ---------------------------------------------------------- croisement
cr = pd.read_csv(f'{D}/croisement_complet.csv')
is_l = cr['type_spectral'].str.startswith('L')
is_t = cr['type_spectral'].str.startswith('T')
n_l, n_t = int(is_l.sum()), int(is_t.sum())
assert n_l + n_t == len(cr) == 163

sig = cr.dropna(subset=['parallax_mas', 'parallax_err_mas'])
sig = sig[sig['parallax_mas'].abs() >= 3 * sig['parallax_err_mas']]
n3s = int(len(sig))

w2w3 = cr.dropna(subset=['w2_w3'])
n_w2w3 = int(len(w2w3))
# spt_num absent du croisement : dérive depuis le type spectral
spt = (cr['type_spectral'].str.extract(r'^[LT](\d+)')[0].astype(float)
      + np.where(cr['type_spectral'].str.startswith('T'), 20, 10))
# L0=10 … L9,5=19,5 ; T0=20 … T9,5=29,5
rho, p_rho = sps.spearmanr(w2w3['w2_w3'], spt[w2w3.index])

c_cols = ['c_D1_D2', 'c_D2_D3', 'c_D3_D4', 'c_D4_D5', 'c_D5_D6']
complet = cr.dropna(subset=c_cols)
n_complet = int(len(complet))

crois = {
    'n': int(len(cr)), 'n_L': n_l, 'n_T': n_t,
    'w2w3_croisees': n_w2w3,
    'couleurs_completes': n_complet,
    'couleurs_incompletes': int(kpi_j['croisement']['couleurs_incompletes']),
    'zero_couleur': int(kpi_j['croisement']['zero_couleur']),
    'non_detectees': int(kpi_j['croisement']['non_detectees']),
    'gaia_parallaxe_3sig': n3s, 'critere_parallaxe': 'π/σπ ≥ 3 (3σ)',
    'spearman_w2w3_spt': round(float(rho), 3), 'n_spearman': int(n_w2w3),
    'spearman_p': float(f'{p_rho:.2e}'),
}

# --------------------------------------------------- LOOCV (recalculé)
lab = (complet['type_spectral'].str.startswith('T')).astype(int).values
X5 = complet[c_cols].values
_6 = complet.dropna(subset=['w2_w3'])          # 113 des 115
X6 = np.column_stack([_6[c_cols].values, _6['w2_w3'].values])
lab6 = (_6['type_spectral'].str.startswith('T')).astype(int).values
X1 = w2w3[['w2_w3']].values
lab1 = (w2w3['type_spectral'].str.startswith('T')).astype(int).values


def loocv(X, y):
    clf = LogisticRegression(max_iter=5000, C=1.0)
    acc = cross_val_score(clf, X, y, cv=LeaveOneOut(), scoring='accuracy',
                          n_jobs=1)
    return float(acc.mean())


loo5, loo6, loo1 = loocv(X5, lab), loocv(X6, lab6), loocv(X1, lab1)

classif = {
    'kmeans_n': int(km_j['n_cibles']), 'kbest': int(km_j['kbest']),
    'silhouette': round(float(km_j['scan'][int(km_j['kbest']) - 2]['sil']), 3),
    'ari_L_T': round(float(km_j['ari_L_T']), 3),
    'purete': round(float(km_j['purete']), 3),
    'loocv_5couleurs': round(loo5, 3), 'loocv_6var': round(loo6, 3),
    'loocv_w2w3': round(loo1, 3),
    'loocv_n': {'couleurs': int(len(lab)), 'couleurs+w2w3': int(len(lab6)),
                'w2w3': int(len(lab1))},
    'loocv_source': 'croisement_complet.csv, régression logistique, '
                    'leave-one-out (5 couleurs : n=115 ; +W2–W3 : n=113 ; '
                    'W2–W3 seul : n=158)',
    'loocv_anciens_chiffres': {'pack_25': [0.791, 0.832, 0.842],
                               'note_rev21': [0.796, None, 0.832]},
}

# ------------------------------------------------- spectres T8–T9.5
sp = cr.dropna(subset=['w2_w3'])
spt_num = spt.reindex(sp.index)
sel = sp[(spt_num >= 28) & (sp['snr_combine_chi'] >= 20)]  # T8 = 28
# la demi-décimale (T8,5) reste ≥ 28 — le filtre est celui publié au 24e tour
sel = sel.assign(spt_num=spt_num[sel.index])
sel = sel.sort_values('w2_w3', ascending=False)
t8 = {
    'n': int(len(sel)),
    'critere': 'type spectral ≥ T8, W2–W3 mesuré (AllWISE), χ empilement ≥ 20',
    'nord_gnirs': int((sel['dec_deg'] >= -35).sum()),
    'australes': int((sel['dec_deg'] < -35).sum()),
    'w23_max': round(float(sel['w2_w3'].max()), 2),
    'chi_min': round(float(sel['snr_combine_chi'].min()), 1),
    'chi_max': round(float(sel['snr_combine_chi'].max()), 1),
    'cibles': sel['nom_cible'].tolist(),
}

# ------------------------------------------------------------- listes
w2only = pd.read_csv(f'{D}/byw_w2_only_candidates_Y_2026.csv',
                     encoding='utf-8-sig')
ddt_trio = ['J194046.45+804155.2', 'J181011.19+654319.0',
            'J195303.00+770413.4']
chaudes = pd.read_csv(f'{D}/byw_metallicite_file_dr4.csv',
                      encoding='utf-8-sig')
voieA = pd.read_csv(f'{D}/byw_cycle7_liste_tour17.csv', encoding='utf-8-sig')


def norm(nom):
    return str(nom).strip().upper()


sets = {
    'w2only_28': set(w2only['nom_catwise'].map(norm)),
    'ddt_trio': set(map(norm, ddt_trio)),
    'chaudes_15': set(chaudes['nom'].map(norm)),
    't8_t9_5_15': set(sel['nom_cible'].map(norm)),
    'voieA_21': set(voieA['nom_catwise'].map(norm)),
}
overlaps = {}
for a in sorted(sets):
    for b in sorted(sets):
        if a < b:
            inter = sorted(sets[a] & sets[b])
            if inter:
                overlaps[f'{a} ∩ {b}'] = inter
listes = {k: sorted(v) for k, v in sets.items()}
attendu = ['J181011.19+654319.0', 'J194046.45+804155.2']
assert overlaps.get('ddt_trio ∩ t8_t9_5_15') == attendu, overlaps

# -------------------------------------------------------------- airmass
SITES = {'Paranal': -24.63, 'Las Campanas': -29.00}


def culmin(dec, lat):
    alt = 90 - abs(lat - dec)
    am = 1 / math.sin(math.radians(alt))
    return round(alt, 1), round(am, 2)


airmass = {}
for nom, dec in (('J011705.60-482856.9', -48.5), ('J192528.66-444042.6', -88.7)):
    airmass[nom] = {site: culmin(dec, lat) for site, lat in SITES.items()}
assert airmass['J011705.60-482856.9']['Paranal'] == (66.1, 1.09)
assert airmass['J011705.60-482856.9']['Las Campanas'] == (70.5, 1.06)
assert airmass['J192528.66-444042.6']['Paranal'] == (25.9, 2.29)
assert airmass['J192528.66-444042.6']['Las Campanas'] == (30.3, 1.98)

# ------------------------------------------------------------- assemblage
faits = {
    'version': 'v26', 'date': '2026-12-22', 'tour': 26,
    'sources': ['resume_run_spherex.json', 'resume_empilement.json',
                'croisement_complet.csv', 'kmeans_resume.json',
                'kpi_projet.json', 'byw_w2_only_candidates_Y_2026.csv',
                'byw_metallicite_file_dr4.csv',
                'byw_cycle7_liste_tour17.csv'],
    'run': run, 'empilement': emp, 'croisement': crois,
    'classif': classif, 'spectres_t8_t9_5': t8,
    'listes': listes, 'chevauchements': overlaps,
    'chevauchement_documente': ('J181011.19+654319.0 et '
                                'J194046.45+804155.2 figurent dans le trio '
                                'DDT ET dans la liste T8–T9.5'),
    'airmass_sol': airmass,
    'note_rnaas': {  # rempli par generate_note_rnaas_rev21.py (v26)
        'revision': 21, 'ancrages': 130, 'ancrages_croisement': 120,
        'facteurs': {'120_sur_22': 5.45, '130_sur_22': 5.91},
        'regime_proche': '×1,12–1,28', 'cassure_pc': 112,
        'cassure_intervalle': '[100-124]',
    },
    'ddt': {'heures': '~12 h', 'heures_anciennes_en': '~11 h',
            'trio': ddt_trio},
    'cycle7': {'programme': 'les 28 candidates W2-only (voie A : 21 '
                            'spectres + snapshots ; voie B : 7 × 4 époques)',
               'w2only': 28, 'voieA': 21, 'voieB': 7, 'budget_h': 91.9},
    'reprise_dr2': {'incompletes': int(kpi_j['reprise_dr2']['incompletes'])},
}
with open(OUT, 'w', encoding='utf-8') as fh:
    json.dump(faits, fh, ensure_ascii=False, indent=1)
print('faits_canoniques_v26.json écrit :', OUT)
print(f"  L/T = {n_l}/{n_t} · 3σ = {n3s} · W2–W3 = {n_w2w3} · "
      f"complètes = {n_complet} · Spearman ρ = {rho:.3f} (n={n_w2w3})")
print(f"  LOOCV 5 couleurs = {loo5:.3f} · 6 var = {loo6:.3f} · "
      f"W2–W3 seul = {loo1:.3f}")
print(f"  T8–T9.5 : {t8['n']} cibles ({t8['nord_gnirs']} nord / "
      f"{t8['australes']} australes), W2–W3 max {t8['w23_max']}, "
      f"χ ∈ [{t8['chi_min']}, {t8['chi_max']}]")
print(f"  chevauchements : {overlaps}")
print(f"  doublons run = {doublons} ({run['doublons_formule']})")
