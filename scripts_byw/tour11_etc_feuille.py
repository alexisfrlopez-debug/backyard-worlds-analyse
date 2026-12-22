#!/usr/bin/env python3
"""Tour 11 — Feuille de saisie ETC JDox machine-actionnable (suggestion n° 8).

Une ligne par calcul à créer dans l'ETC officiel du STScI une fois l'appel
Cycle 7 publié :
  - 21 lignes « NIRSpec Fixed Slit » (voie A, spectre G395H/F290LP, fente
    S200A1) — une par candidate à mouvement confirmé ;
  - 21 lignes « NIRCam Imaging » (voie B : 7 candidates × 3 époques de
    confirmation de mouvement/parallaxe).
Chaque ligne porte les valeurs à saisir (fond, trame, temps, densité de flux)
et le S/N PLANCHER du modèle interne (~2 mag conservateur, contrôle de
cohérence du tour 10) — l'ETC officiel ne peut que les relever.

Sortie : download/donnees/byw_etc_jdox_saisie.csv
"""
import csv

ROOT = '/home/z/my-project'
SRC = f'{ROOT}/download/donnees/byw_y_jwst_etc_apt.csv'
OUT = f'{ROOT}/download/donnees/byw_etc_jdox_saisie.csv'

with open(SRC, encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))

entetes = [
    'n_calcul', 'classeur_etc', 'cible', 'ra_deg', 'dec_deg',
    'configuration', 'fente_filtre', 'type_source', 'spectre_source',
    'densite_flux_uJy_444W', 'mag_AB_F444W', 'fond', 'trame',
    'temps_total_demande', 'snr_plancher_modele', 'temps_budget_sur_source',
    'observation_associee', 'notes',
]
out = []
n = 0
for r in rows:
    voie = r['voie'].strip().upper()
    nom = r['nom_catwise']
    flux = float(r['flux_444W_uJy'])
    mab = float(r['F444W_AB_estime'])
    if voie == 'A':
        n += 1
        out.append([
            '%02d' % n, 'NIRSpec Fixed Slit', nom,
            '%.4f' % float(r['ra_deg']), '%.4f' % float(r['dec_deg']),
            'G395H/F290LP (R ~ 2 700)', 'S200A1', 'ponctuelle',
            'continu plat en F_nu', '%.1f' % flux, '%.2f' % mab,
            '1,2 x zodiacal minimal', 'NRSIRS2', '~10 ks (recette benchmark)',
            'S/N ~ %s / element de resolution a 4,0 um apres 2 h (plancher)'
            % r['SNR_spec_2h_par_element'].strip('0').rstrip('.'),
            '2 h sur source', 'O2-spectro',
            'voie A (mouvement >= 3 sigma ; PM total %s mas/an ; '
            'WATA sur la source, pas de contrepartie optique)'
            % r['pm_total_mas_an'],
        ])
for i_ep in range(3):
    for r in rows:
        voie = r['voie'].strip().upper()
        if voie != 'B':
            continue
        nom = r['nom_catwise']
        n += 1
        out.append([
            '%02d' % n, 'NIRCam Imaging', nom,
            '%.4f' % float(r['ra_deg']), '%.4f' % float(r['dec_deg']),
            'F444W (trame complete)', 'F444W', 'ponctuelle',
            'continu plat en F_nu', '%.1f' % float(r['flux_444W_uJy']),
            '%.2f' % float(r['F444W_AB_estime']),
            'zodiacal minimal', 'FULL', 'pose pure ~%s s (S/N 300 attendu)'
            % r['t_img_SNR300_s'].strip('0').rstrip('.'),
            'S/N > 300 en pose pure (plancher)',
            '~0,6 h par epoque (acquisition + pointage)',
            'O1-imagerie epoque %d' % (i_ep + 1),
            'voie B (mouvement < 3 sigma ; 3 epoques pour parallaxe ; '
            'contamination à verifier sur l ecran MAST 34/35)',
        ])

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(entetes)
    w.writerows(out)
print('%d lignes de saisie ETC -> %s' % (len(out), OUT))
print('(21 spectroscopie voie A + 21 imagerie voie B = 42 calculs JDox)')
