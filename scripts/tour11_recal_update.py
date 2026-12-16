#!/usr/bin/env python3
"""Tour 11 — Mise à jour de data/recalibration_2026.json.

Le facteur recommandé pour le régime proche devient la valeur du tour 11
(x 1,27 [1,19-1,30], sous-échantillon propre + Lutz-Kelker + postérieur,
restreinte aux types calibrés L0-L3) ; la recalibration x 2 du régime
lointain est RETIRÉE (dominée par la sélection Gaia G <= 21 — simulation du
tour 11). Les valeurs brutes du tour 9 restent archivées pour la traçabilité
et le contrôle verify_stats (les médianes mesurées 0,89/0,50 ne changent pas).
"""
import json

ROOT = '/home/z/my-project'
sel = json.load(open(f'{ROOT}/data/tour11_selection.json', encoding='utf-8'))
rec = json.load(open(f'{ROOT}/data/recalibration_2026.json', encoding='utf-8'))

rec['tour9_archive'] = {
    'facteur_proche_echantillon_complet': rec['facteur_proche'],
    'facteur_proche_p16': rec['facteur_proche_p16'],
    'facteur_proche_p84': rec['facteur_proche_p84'],
    'note': 'x1,12 calculé sur les 102 ancrages proches complets (74 % drapeautés)',
}
rec['facteur_proche'] = sel['facteur_tete']['valeur']          # 1.27
rec['facteur_proche_p16'] = sel['facteur_tete']['ic68'][0]     # 1.19
rec['facteur_proche_p84'] = sel['facteur_tete']['ic68'][1]     # 1.30
rec['facteur_proche_origine'] = sel['facteur_tete']['origine']
rec['facteur_proche_restriction'] = sel['facteur_tete']['restriction']
rec['rapport_proches_propres'] = {
    'mediane': sel['gap_par_drapeau']['sans_drapeau']['rapport_median'],
    'ic68': sel['gap_par_drapeau']['sans_drapeau']['ic68'],
    'n': sel['gap_par_drapeau']['sans_drapeau']['n'],
}
rec['rapport_proches_drapeles'] = {
    'mediane': sel['gap_par_drapeau']['avec_drapeau']['rapport_median'],
    'n': sel['gap_par_drapeau']['avec_drapeau']['n'],
}
rec['facteur_lointain_statut'] = (
    'retire au 11e tour : la selection Gaia G <= 21 reproduit seule le rapport '
    '0,50 observe (simulation : %.2f [0,44-0,77] sans decalage intrinseque ; '
    'posterior prior+selection : %.2f). Aucune distance n est rescalee au-dela '
    'de 120 pc ; la spectroscopie seule tranche la nature des 18 ancrees '
    'lointaines.' % (sel['simulation_malmquist']['sigma_0.8']['lointain']['rapport_median'],
                     sel['posterior_h300']['lointain']['rapport_median'])
)
rec['tour11_selection_ref'] = 'data/tour11_selection.json'

with open(f'{ROOT}/data/recalibration_2026.json', 'w', encoding='utf-8') as f:
    json.dump(rec, f, indent=1, ensure_ascii=False)
print('facteur_proche -> x%.2f [%.2f-%.2f] (restriction L0-L3)' % (
    rec['facteur_proche'], rec['facteur_proche_p16'], rec['facteur_proche_p84']))
print('facteur_lointain_statut -> retire')
print('OK recalibration_2026.json mis a jour (tour 9 archive)')
