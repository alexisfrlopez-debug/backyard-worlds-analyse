#!/usr/bin/env python3
"""Livres v29 — posterieurs_resume_v29.json + prescription_mise_a_jour_v29.csv.

Produit les deux fichiers de données du zip byw_modele130_soumission_v29.zip
depuis data/tour29_modele130.json (consommé aussi par la note technique).
"""
import csv
import json

ROOT = '/home/z/my-project'
R = json.load(open(f'{ROOT}/data/tour29_modele130.json'))

# --------------------------------------------- posterieurs_resume_v29.json
resume = {
    'version': 'v29',
    'date': '2026-12-22',
    'specification': 'tour12_hierarchical.py : distances latentes, erreurs '
                      'DR4 propagées, cassure ajustée a priori U[60,200], '
                      'décalage des ancrages drapeautés, graine 20261216 ; '
                      '320 marcheurs, 40 000 itérations réelles, 5 000 '
                      'burn-in',
    'ajustements': {
        'main130': {
            'n_ancrages': R['ajustement_main130']['n_ancrages'],
            'facteur_proche': R['ajustement_main130'][
                'facteur_proche_hierarchique'],
            'cassure_pc': R['ajustement_main130']['cassure_db_pc'],
            'facteur_lointain': R['ajustement_main130'][
                'facteur_lointain_hierarchique'],
            'decalage_drapeaux': R['ajustement_main130']['decalage_drapeaux'],
            'dispersion_tau': R['ajustement_main130']['dispersion_tau'],
            'r_hat': R['ajustement_main130']['r_hat'],
            'ess': R['ajustement_main130']['ess'],
            'ppc': R['ajustement_main130']['ppc'],
            'emcee': R['ajustement_main130']['emcee'],
        },
        'sans_coupure_149': {
            'n_ancrages': R['variante_sans_coupure_149']['n_ancrages'],
            'facteur_proche': R['variante_sans_coupure_149'][
                'facteur_proche_hierarchique'],
            'cassure_pc': R['variante_sans_coupure_149']['cassure_db_pc'],
            'r_hat': R['variante_sans_coupure_149']['r_hat'],
            'ess': R['variante_sans_coupure_149']['ess'],
            'ppc': R['variante_sans_coupure_149']['ppc'],
        },
        'controle_croisement_133': {
            'n_ancrages': R['controle_croisement_133']['n_ancrages'],
            'facteur_proche': R['controle_croisement_133'][
                'facteur_proche_hierarchique'],
            'cassure_pc': R['controle_croisement_133']['cassure_db_pc'],
        },
    },
    'estimateurs_reconcilies_130': R['estimateurs_reconcilies_130'],
    'intervalle_publie': R['intervalle_publie_v29'],
    'intervalle_v26': R['intervalle_v26'],
    'intervalle_inchange': R['intervalle_inchange'],
    'binarite': R['binarite'],
    'rendement_Y': R['rendement_Y'],
}
out_j = f'{ROOT}/download/posterieurs_resume_v29.json'
with open(out_j, 'w', encoding='utf-8') as f:
    json.dump(resume, f, indent=1, ensure_ascii=False)
print('OK :', out_j)

# --------------------------------------------- prescription_mise_a_jour_v29.csv
mc = R['ajustement_main130']['facteur_proche_hierarchique']
dbm = R['ajustement_main130']['cassure_db_pc']
out_c = f'{ROOT}/download/prescription_mise_a_jour_v29.csv'
with open(out_c, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh)
    w.writerow(['regime', 'N', 'd_phot/d_Gaia_hierarchique_68CI_v29',
                'prescription', 'statut_vs_v26'])
    w.writerow([
        f'd < d_b = {dbm["mediane"]:.0f} pc [{dbm["ic68"][0]:.0f}-'
        f'{dbm["ic68"][1]:.0f}]', 112,
        f"1/{mc['mediane']:.2f} [{1/mc['ic68'][1]:.2f}-{1/mc['ic68'][0]:.2f}]"
        f" clean ; intervalle publie x{R['intervalle_publie_v29'][0]:.2f}"
        f"-{R['intervalle_publie_v29'][1]:.2f}",
        'rescale L0-L3 distances by the published interval',
        'inchangé dans les arrondis publiés' if R['intervalle_inchange']
        else 'mis à jour'])
    w.writerow([
        f"d >= d_b (fitted) [{dbm['ic68'][0]:.0f}-...]", 18,
        '0.50 — selection-dominated',
        'no rescaling - Gaia distances stand; spectra decide', 'inchangé'])
print('OK :', out_c)
