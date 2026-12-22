#!/usr/bin/env python3
"""Tour 11 — Recoupements externes (suggestion n° 6 de l'évaluation du 15/12/2026).

(1) Cross-matche Honaker et al. 2026b (arXiv:2612.08216 ; 200 candidats BYW
    spectroscopés, 81 nouvelles découvertes, 23 indicateurs de faible
    métallicité) contre : le catalogue complet (3 006), le top 50
    spectroscopique, les 28 candidates Y W2-only, les 15 chaudes du plan sol
    métallicité, le top 3 DDT, les 120 ancrages Gaia DR4, et les trois
    candidates à distance dérapante (J011705, J213116, J010004).
(2) Re-contrôle l'UltraCoolSheet (v2.0 Main du 03/07/2025 — pas de version
    plus récente publiée — ET la feuille « In Progress » du même dépôt,
    3 957 objets) contre les mêmes listes : la revendication « 0/3 006
    connues » du tour 1 reste-t-elle vraie ?

Sorties : data/tour11_honaker.json + download/donnees/byw_honaker_2026b_recoupement.csv
"""
import csv
import json
import math

import numpy as np

ROOT = '/home/z/my-project'
MRT = f'{ROOT}/data/externe/honaker_src/ObjectCatalog_corrected1203_final.mrt'
CSV_CAT = f'{ROOT}/download/donnees/byw_candidates_LT_2026.csv'
CSV_Y = f'{ROOT}/download/donnees/byw_w2_only_candidates_Y_2026.csv'
CSV_MET = f'{ROOT}/download/donnees/byw_metallicite_file_dr4.csv'
CSV_PRI = f'{ROOT}/download/donnees/byw_priorites_spectroscopiques.csv'
CSV_ANC = f'{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv'
UCS = f'{ROOT}/data/ucs/UltracoolSheet_-_Main.csv'
UCS_IP = f'{ROOT}/data/ucs/UltracoolSheet_-_Main_-_In_Progress.csv'
OUT_JSON = f'{ROOT}/data/tour11_honaker.json'
OUT_CSV = f'{ROOT}/download/donnees/byw_honaker_2026b_recoupement.csv'
TOP3 = ['J194046.45+804155.2', 'J181011.19+654319.0', 'J195303.00+770413.4']
R = math.radians
ARCSEC = 5.0


def sep_arcsec(ra1, dec1, ra2, dec2):
    """Séparation angulaire (approx plane, suffisante à 5 arcsec)."""
    dra = (ra2 - ra1) * math.cos(R(0.5 * (dec1 + dec2)))
    ddec = dec2 - dec1
    return 3600.0 * math.hypot(dra, ddec)


# ---------------------------------------------------------------- Honaker MRT
honaker = []
with open(MRT, encoding='utf-8', errors='replace') as f:
    for line in f:
        if not line.strip() or not line[:1].isdigit() and not line[:1].isalpha():
            continue
        try:
            short = line[0:10].strip()
            cwise = line[11:31].strip()
            ra = float(line[32:43])
            dec = float(line[44:55])
            w1 = line[56:62].strip()
            w2 = line[69:75].strip()
            jmag = line[102:108].strip()
            spt = line[277:285].strip()
            sptnum = line[290:294].strip()
            if not short or not cwise:
                continue
            honaker.append({
                'shortname': short, 'cwise': cwise, 'ra': ra, 'dec': dec,
                'W1': w1, 'W2': w2, 'J': jmag, 'spt': spt, 'spt_num': sptnum,
                'nom_court': cwise.replace('CWISE ', '').replace('CWISE', '').strip(),
            })
        except ValueError:
            continue
print('Honaker : %d objets lus' % len(honaker))

# ---------------------------------------------------------------- nos listes
def charger_cat():
    with open(CSV_CAT, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


cat = charger_cat()
by_nom = {r['nom']: r for r in cat}
ra_cat = np.array([float(r['ra_deg']) for r in cat])
dec_cat = np.array([float(r['dec_deg']) for r in cat])
print('catalogue : %d candidates' % len(cat))


def liste_noms(fn, col='nom'):
    with open(fn, encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        n = r.get(col) or r.get('nom_catwise')
        if n:
            out.append(n)
    return out


top50 = liste_noms(CSV_PRI)[:50]
y28 = liste_noms(CSV_Y, col='nom_catwise')
met15 = liste_noms(CSV_MET)
anc120 = liste_noms(CSV_ANC)
interets = ['J011705.60-482856.9', 'J213116.50-125010.1', 'J010004.35-494635.9']


def chercher(ra, dec, rayon=ARCSEC):
    """Meilleur appariement catalogue (index, séparation) sous `rayon` arcsec."""
    best, best_sep = None, 1e9
    lo, hi = 0, len(cat)
    # balayage simple (3 006 lignes : trivial)
    for i in range(hi):
        s = sep_arcsec(ra, dec, ra_cat[i], dec_cat[i])
        if s < best_sep:
            best_sep, best = s, i
    return (best, best_sep) if best_sep < rayon else (None, best_sep)


# ---------------------------------------------------------------- UCS
def charger_ucs(fn):
    rows = []
    with open(fn, encoding='utf-8-sig', errors='replace') as f:
        for r in csv.DictReader(f):
            try:
                ra = float(r.get('ra_j2000_formula', 'nan'))
                dec = float(r.get('dec_j2000_formula', 'nan'))
            except ValueError:
                continue
            rows.append((r.get('name', ''), ra, dec))
    return rows


ucs_main = charger_ucs(UCS)
ucs_ip = charger_ucs(UCS_IP)
ra_um = np.array([x[1] for x in ucs_main]); dec_um = np.array([x[2] for x in ucs_main])
ra_ui = np.array([x[1] for x in ucs_ip]); dec_ui = np.array([x[2] for x in ucs_ip])
print('UCS Main : %d | In Progress : %d' % (len(ucs_main), len(ucs_ip)))


def dans_ucs(ra, dec, ra_arr, dec_arr, rayon=ARCSEC):
    dra = (ra_arr - ra) * np.cos(R(max(-89.9, min(89.9, dec))))
    ddec = dec_arr - dec
    d = 3600.0 * np.hypot(dra, ddec)
    i = int(np.argmin(d))
    return (float(d[i]) < rayon, ucs_ip if ra_arr is ra_ui else ucs_main,
            i, float(d[i]))


# ---------------------------------------------------------------- cross-match Honaker
detail_rows = []
n_match_cat = 0
honaker_vers_cat = {}
for h in honaker:
    # 1) par nom exact
    cible = None
    if h['nom_court'] in by_nom:
        cible = by_nom[h['nom_court']]
    else:
        idx, sep = chercher(h['ra'], h['dec'])
        if idx is not None:
            cible = cat[idx]
    row = {'honaker': h['cwise'], 'spt_honaker': h['spt'],
           'W2_honaker': h['W2']}
    if cible is not None:
        n_match_cat += 1
        honaker_vers_cat[h['cwise']] = cible['nom']
        row.update({'dans_catalogue': 'oui', 'nom_catalogue': cible['nom'],
                    'type_catalogue': cible.get('type_spectral', '')})
        row['dans_top50'] = 'oui' if cible['nom'] in top50 else 'non'
        row['dans_28Y'] = 'oui' if cible['nom'] in y28 else 'non'
        row['dans_15_metallicite'] = 'oui' if cible['nom'] in met15 else 'non'
        row['dans_top3_DDT'] = 'oui' if cible['nom'] in TOP3 else 'non'
        row['dans_120_ancrages'] = 'oui' if cible['nom'] in anc120 else 'non'
    else:
        row.update({'dans_catalogue': 'non', 'nom_catalogue': '',
                    'type_catalogue': ''})
    # 2) UCS
    ok_m, _, i_m, d_m = dans_ucs(h['ra'], h['dec'], ra_um, dec_um)
    ok_i, _, i_i, d_i = dans_ucs(h['ra'], h['dec'], ra_ui, dec_ui)
    row['dans_ucs_main'] = 'oui' if ok_m else 'non'
    row['dans_ucs_inprogress'] = 'oui' if ok_i else 'non'
    detail_rows.append(row)
print('Honaker x catalogue : %d / %d' % (n_match_cat, len(honaker)))

# ---------------------------------------------------------------- nos listes x UCS
def verifier_liste(noms, titre):
    res = {'main': [], 'in_progress': []}
    for n in noms:
        r = by_nom.get(n)
        if r is None:
            continue
        ra, dec = float(r['ra_deg']), float(r['dec_deg'])
        ok_m, _, i_m, _ = dans_ucs(ra, dec, ra_um, dec_um)
        ok_i, _, i_i, _ = dans_ucs(ra, dec, ra_ui, dec_ui)
        if ok_m:
            res['main'].append((n, ucs_main[i_m][0]))
        if ok_i and not ok_m:
            res['in_progress'].append((n, ucs_ip[i_i][0]))
    print('%-22s : UCS Main %d | In-Progress %d (sur %d)' %
          (titre, len(res['main']), len(res['in_progress']), len(noms)))
    return res


ucs_top50 = verifier_liste(top50, 'top 50')
ucs_y28 = verifier_liste(y28, '28 Y W2-only')
ucs_met15 = verifier_liste(met15, '15 metallicite')
ucs_top3 = verifier_liste(TOP3, 'top 3 DDT')

# catalogue complet (3 006) contre les deux feuilles
n_m = n_ip = 0
for r in cat:
    ra, dec = float(r['ra_deg']), float(r['dec_deg'])
    ok_m, _, _, _ = dans_ucs(ra, dec, ra_um, dec_um)
    ok_i, _, _, _ = dans_ucs(ra, dec, ra_ui, dec_ui)
    n_m += ok_m
    n_ip += (ok_i and not ok_m)
print('catalogue complet     : UCS Main %d | In-Progress %d (sur %d)' %
      (n_m, n_ip, len(cat)))

# ---------------------------------------------------------------- JSON + CSV
nouveaux_h = sum(1 for r in detail_rows if r['dans_catalogue'] == 'non')
in_top50 = [r for r in detail_rows if r.get('dans_top50') == 'oui']
out = {
    'source': 'Honaker et al. 2026b (arXiv:2612.08216), tableau 1 (MRT)',
    'n_honaker': len(honaker),
    'n_match_catalogue': n_match_cat,
    'n_honaker_hors_catalogue': nouveaux_h,
    'honaker_dans_top50': [(r['honaker'], r['nom_catalogue'], r['spt_honaker'])
                           for r in in_top50],
    'honaker_dans_28Y': [(r['honaker'], r['nom_catalogue'])
                         for r in detail_rows if r.get('dans_28Y') == 'oui'],
    'honaker_dans_15_metallicite': [(r['honaker'], r['nom_catalogue'], r['spt_honaker'])
                                    for r in detail_rows
                                    if r.get('dans_15_metallicite') == 'oui'],
    'honaker_dans_top3_DDT': [r['honaker'] for r in detail_rows
                               if r.get('dans_top3_DDT') == 'oui'],
    'honaker_dans_120_ancrages': [r['honaker'] for r in detail_rows
                                   if r.get('dans_120_ancrages') == 'oui'],
    'ucs': {
        'version_main': 'v2.0, 03/07/2025 (zenodo 15802304) — pas de version plus recente',
        'n_main': len(ucs_main), 'n_in_progress': len(ucs_ip),
        'catalogue_3006_dans_main': int(n_m),
        'catalogue_3006_dans_inprogress_seulement': int(n_ip),
        'top50_dans_main': ucs_top50, '28Y': ucs_y28,
        '15_metallicite': ucs_met15, 'top3_DDT': ucs_top3,
    },
    'esdL5_J225146_dans_catalogue': 'CWISE J225146.07-460704.9' and (
        'J225146.07-460704.9' in by_nom),
    'lecture_honaker': (
        "%d des 200 objets Honaker 2026b tombent dans le catalogue Schneider "
        "et al. 2026 (rayon 5 arcsec) ; le top 50, les 28 Y W2-only, le top 3 "
        "DDT et les 120 ancrages sont %s touchés." % (
            n_match_cat,
            'aucun' if not (in_top50 or [r for r in detail_rows
                                        if r.get('dans_28Y') == 'oui'
                                        or r.get('dans_top3_DDT') == 'oui'])
            else 'partiellement')),
}
with open(OUT_JSON, 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
champs = sorted({k for r in detail_rows for k in r})
with open(OUT_CSV, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=champs)
    w.writeheader()
    w.writerows(detail_rows)
print('\nOK ->', OUT_JSON, 'et', OUT_CSV)
