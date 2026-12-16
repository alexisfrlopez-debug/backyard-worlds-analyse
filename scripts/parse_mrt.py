"""Parse la table MRT de Schneider et al. 2026 (BYW L/T dwarf candidates).

Produit un CSV nettoye + statistiques derivees, avec validation automatique
contre les chiffres publies dans l'article.
"""
import json
import re
import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u

SRC = '/home/z/my-project/data/schneider2026/Table1.mrt'
OUT_CSV = '/home/z/my-project/download/donnees/byw_candidates_LT_2026.csv'
OUT_STATS = '/home/z/my-project/data/stats_byw.json'

# Codes decouvreurs (tablenotetext a du papier, A -> NNN)
DISCOVERERS = {
    'A': 'William Pendrill', 'B': 'Sam Deen', 'C': 'Christopher Tanner',
    'D': 'Arttu Sainio', 'E': 'Dan Caselden', 'F': 'Martin Kabatnik',
    'G': 'Peter Kasprowitz', 'H': 'Bruce Baller', 'I': 'Tom Bickle',
    'J': 'Paul Beaulieu', 'K': 'Sam Goodman', 'L': 'Patrick Smith',
    'M': 'Animesh Roy', 'N': 'Frank Kiwy', 'O': 'Naoufel Marzak',
    'P': 'Mayahuel Torres Guerrero', 'Q': 'Jean Marc Gantier',
    'R': 'Karl Selg-Mann', 'S': 'Nikolaj Stevnbak Andersen',
    'T': 'David W. Martin', 'U': 'Nikita V. Voloshin', 'V': 'Leopold Gramaize',
    'W': 'Les Hamlet', 'X': 'Austin Rothermich', 'Y': 'Alexandru Dereveanco',
    'Z': 'Zbigniew Wedracki', 'AA': 'Melina Thevenot', 'BB': 'Guillaume Colin',
    'CC': 'rhocagil', 'DD': 'Andres Guillermo Stenner', 'EE': 'Troy K. Bohling',
    'FF': 'Jorg Schumann', 'GG': 'Maurizio Ventura', 'HH': 'James Rabe',
    'II': 'Andrea Serio', 'JJ': 'Marianne N. Michaels', 'KK': 'David Roser',
    'LL': 'Walter Ruben Robledo', 'MM': 'Vinod Thakur', 'NN': 'Deiby Flores',
    'OO': 'Michael Gallmann', 'PP': 'Lizzeth Ruiz Arroyo', 'QQ': 'Ken Hinckley',
    'RR': 'Giovanni Colombo', 'SS': 'K Ly', 'TT': 'Kevin Dixon',
    'UU': 'Jim Walla', 'VV': 'Neil J. McEwan', 'WW': 'Christine Sunjoto',
    'XX': 'Ben Pumphrey', 'YY': 'Martin Bilsing', 'ZZ': 'Hugo A. Durantini Luca',
    'AAA': 'Spartacus Zitouni', 'BBB': 'Breck Wilhite', 'CCC': 'Bailey Weyandt',
    'DDD': 'Henry Raway', 'EEE': 'John Bell', 'FFF': 'Manfred Schonau',
    'GGG': 'Alexander McColgan', 'HHH': 'Vincent Schindler',
    'III': 'Christopher Fulvi', 'JJJ': 'Kevin Jablonski',
    'LLL': 'David Sirbescu-Stanley', 'MMM': 'Konstantin Glebov',
    'NNN': 'Peter Jalowiczor',
}

NAME_RE = re.compile(r'^J(\d{2})(\d{2})(\d{2}\.\d{2})([+-])(\d{2})(\d{2})(\d{2}\.\d)$')


def to_float(s):
    s = s.strip()
    if not s:
        return np.nan
    try:
        return float(s)
    except ValueError:
        return np.nan


def parse_name(name):
    m = NAME_RE.match(name.strip())
    if not m:
        raise ValueError(f'Nom non reconnu: {name!r}')
    hh, mm, ss, sign, dd, dm, ds = m.groups()
    ra = (int(hh) + int(mm) / 60 + float(ss) / 3600) * 15.0
    dec = (int(dd) + int(dm) / 60 + float(ds) / 3600)
    if sign == '-':
        dec = -dec
    return ra, dec


def spt_num(spt):
    """L0->10.0 ... L9.5->19.5, T0->20.0 ... T9.5->29.5."""
    spt = spt.strip()
    if not spt:
        return np.nan
    m = re.match(r'^([LTY])(\d)(?:\.(\d))?$', spt)
    if not m:
        return np.nan
    letter, major, minor = m.group(1), int(m.group(2)), m.group(3)
    base = {'L': 10, 'T': 20, 'Y': 30}[letter]
    return base + major + (int(minor) / 10 if minor else 0.0)


def main():
    with open(SRC, encoding='utf-8') as fh:
        lines = fh.read().splitlines()

    # Lignes de donnees : commencent par la designation CatWISE
    data_lines = [l for l in lines if l.startswith('J') and '\t' in l]
    print(f'Lignes de donnees: {len(data_lines)}')

    rows = []
    problems = []
    for ln in data_lines:
        tok = ln.split('\t')
        if len(tok) != 67:
            problems.append((tok[0], len(tok)))
            continue
        # Bloc mouvement propre (champ fixe F9.2 F7.2 F9.2 F7.2)
        pm_parts = tok[1].split()
        pm = [float(x) for x in pm_parts] if len(pm_parts) == 4 else [np.nan] * 4
        w2_parts = tok[59].split()
        w2 = [float(x) for x in w2_parts] if len(w2_parts) == 2 else [np.nan, np.nan]
        row = {
            'nom': tok[0].strip(),
            'pm_ra_mas_an': pm[0], 'e_pm_ra': pm[1],
            'pm_dec_mas_an': pm[2], 'e_pm_dec': pm[3],
            'source_pm': tok[2].strip(),
            'G_gaia': to_float(tok[4]), 'e_G': to_float(tok[6]),
            'BP_gaia': to_float(tok[8]), 'e_BP': to_float(tok[10]),
            'RP_gaia': to_float(tok[12]), 'e_RP': to_float(tok[14]),
            'g': to_float(tok[16]), 'e_g': to_float(tok[18]),
            'r': to_float(tok[20]), 'e_r': to_float(tok[22]),
            'i': to_float(tok[24]), 'e_i': to_float(tok[26]),
            'z': to_float(tok[28]), 'e_z': to_float(tok[30]),
            'y': to_float(tok[32]), 'e_y': to_float(tok[34]),
            'source_opt': tok[36].strip(),
            'Y_nir': to_float(tok[38]), 'e_Y': to_float(tok[40]),
            'J': to_float(tok[42]), 'e_J': to_float(tok[44]),
            'H': to_float(tok[46]), 'e_H': to_float(tok[48]),
            'K': to_float(tok[50]), 'e_K': to_float(tok[52]),
            'source_ir': tok[54].strip(),
            'W1': to_float(tok[56]), 'e_W1': to_float(tok[58]),
            'W2': w2[0], 'e_W2': w2[1],
            'decouvreurs': tok[60].strip() + (' ' + tok[61].strip() if tok[61].strip() else ''),
            'type_spectral': tok[62].strip(),
            'dist_J_pc': to_float(tok[64]),
            'dist_W2_pc': to_float(tok[65]),
            'note': tok[66].strip(),
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    if problems:
        print(f'ATTENTION: {len(problems)} lignes avec un nombre de champs inattendu')
        for p in problems[:5]:
            print('  ', p)

    # Colonnes derivees
    coords = df['nom'].apply(parse_name)
    df['ra_deg'] = [c[0] for c in coords]
    df['dec_deg'] = [c[1] for c in coords]

    sc = SkyCoord(ra=df['ra_deg'].values * u.deg, dec=df['dec_deg'].values * u.deg,
                  frame='icrs')
    gal = sc.galactic
    df['lon_gal_deg'] = gal.l.deg
    df['lat_gal_deg'] = gal.b.deg
    ecl = sc.barycentricmeanecliptic
    df['lat_ecl_deg'] = ecl.lat.deg

    df['pm_total_mas_an'] = np.sqrt(df['pm_ra_mas_an']**2 + df['pm_dec_mas_an']**2)
    df['classe'] = df['type_spectral'].str[0]
    df['spt_num'] = df['type_spectral'].apply(spt_num)
    df['mouvement_confirme'] = (df['note'] != '2')
    df['n_decouvreurs'] = df['decouvreurs'].apply(lambda s: len([c for c in s.split(',') if c.strip()]))
    df['decouvreurs_noms'] = df['decouvreurs'].apply(
        lambda s: ' ; '.join(DISCOVERERS.get(c.strip(), c.strip()) for c in s.split(',') if c.strip()))
    # Couleurs
    df['couleur_W1_W2'] = df['W1'] - df['W2']
    df['couleur_J_W2'] = df['J'] - df['W2']
    df['couleur_J_K'] = df['J'] - df['K']
    df['couleur_z_J'] = df['z'] - df['J']
    # Distance "best" : J si dispo, sinon W2
    df['dist_est_pc'] = df['dist_J_pc'].where(df['dist_J_pc'].notna(), df['dist_W2_pc'])
    # Vitesse tangentielle (km/s) : v = 4.74 * mu(mas/an) * d(pc) / 1000
    df['v_tan_km_s'] = 4.74 * df['pm_total_mas_an'] * df['dist_est_pc'] / 1000.0
    # Signification du mouvement propre — formule de l'article : somme quadratique
    # des significations par composante (verifiee : 3 004/3 006 confirmees >= 3 sigma,
    # les 2 exceptions etant des artefacts d'arrondi ; les 80 note=2 toutes < 3 sigma).
    df['pm_signif_sigma'] = np.sqrt(
        (df['pm_ra_mas_an'] / df['e_pm_ra'])**2
        + (df['pm_dec_mas_an'] / df['e_pm_dec'])**2)

    # ==== VALIDATION contre les chiffres publies ====
    conf = df[df['mouvement_confirme']]
    checks = {
        'total_lignes': len(df),
        'motion_confirmes': int(df['mouvement_confirme'].sum()),
        'non_motion(Note=2)': int((~df['mouvement_confirme']).sum()),
        'L_parmi_confirmes': int((conf['classe'] == 'L').sum()),
        'T_parmi_confirmes': int((conf['classe'] == 'T').sum()),
        'median_pm': round(conf['pm_total_mas_an'].median(), 1),
        'moyenne_pm': round(conf['pm_total_mas_an'].mean(), 1),
        'pct_entre_60_325': round(
            ((conf['pm_total_mas_an'] >= 60) & (conf['pm_total_mas_an'] <= 325)).mean() * 100, 1),
        'nb_pm_sup_1000': int((conf['pm_total_mas_an'] > 1000).sum()),
        'max_pm_objet': conf.loc[conf['pm_total_mas_an'].idxmax(), 'nom'],
        'max_pm_valeur': round(conf['pm_total_mas_an'].max(), 1),
        'nb_dist_inf_egal_25pc': int((df[['dist_J_pc', 'dist_W2_pc']].min(axis=1) <= 25).sum()),
        'notes': df['note'].value_counts(dropna=False).to_dict(),
        'note1_refus_catwise': int((df['note'] == '1').sum()),
        # Coherence du seuil 3 sigma (formule quadratique composantes)
        'confirmees_sig_sup3': int(((df['note'] != '2') & (df['pm_signif_sigma'] >= 3)).sum()),
        'confirmees_sig_sous3_arrondi': int(((df['note'] != '2') & (df['pm_signif_sigma'] < 3)).sum()),
        'note2_sig_sup3': int(((df['note'] == '2') & (df['pm_signif_sigma'] >= 3)).sum()),
    }
    print(json.dumps(checks, indent=2, ensure_ascii=False, default=str))

    attendu = {
        'total_lignes': 3086, 'motion_confirmes': 3006,
        'L_parmi_confirmes': 2357, 'T_parmi_confirmes': 649,
        'median_pm': 141.0, 'nb_pm_sup_1000': 5,
        'max_pm_valeur': 1882.0, 'nb_dist_inf_egal_25pc': 25,
    }
    ok = True
    for k, v in attendu.items():
        got = checks[k]
        good = (abs(got - v) < 1.5 if isinstance(v, float) else got == v)
        print(f'  [{"OK" if good else "ECHEC"}] {k}: obtenu={got}, attendu={v}')
        ok = ok and good
    print('VALIDATION GLOBALE:', 'REUSSIE' if ok else 'A CORRIGER')

    # Sauvegarde
    import os
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    df.to_csv(OUT_CSV, index=False, encoding='utf-8-sig')
    print(f'CSV ecrit: {OUT_CSV} ({len(df)} lignes, {len(df.columns)} colonnes)')

    # Statistiques detaillees pour le rapport
    stats = {
        'validation': checks,
        'distrib_spt': df.groupby('type_spectral').size().to_dict(),
        'gaia_detectes': int(df['G_gaia'].notna().sum()),
        'phot_dispo': {
            'J': int(df['J'].notna().sum()), 'H': int(df['H'].notna().sum()),
            'K': int(df['K'].notna().sum()), 'Y': int(df['Y_nir'].notna().sum()),
            'W1': int(df['W1'].notna().sum()), 'W2': int(df['W2'].notna().sum()),
            'G': int(df['G_gaia'].notna().sum()), 'g': int(df['g'].notna().sum()),
            'z': int(df['z'].notna().sum()),
        },
        'dist_stats': {
            'min_J': float(df['dist_J_pc'].min()), 'min_W2': float(df['dist_W2_pc'].min()),
            'median_J': float(df['dist_J_pc'].median()), 'median_W2': float(df['dist_W2_pc'].median()),
            'lt20pc': int((df[['dist_J_pc', 'dist_W2_pc']].min(axis=1) <= 20).sum()),
            'lt25pc': int((df[['dist_J_pc', 'dist_W2_pc']].min(axis=1) <= 25).sum()),
            'lt50pc': int((df[['dist_J_pc', 'dist_W2_pc']].min(axis=1) <= 50).sum()),
        },
        'decouvreurs_top15': df['decouvreurs'].str.split(r',\s*').explode().value_counts().head(15).to_dict(),
        'n_objets_par_nb_decouvreurs': df['n_decouvreurs'].value_counts().sort_index().to_dict(),
        'vtan_median': float(conf['v_tan_km_s'].median()),
        'vtan_max': float(conf['v_tan_km_s'].max()),
        'objets_notables': {
            'plus_rapide': df.loc[df['pm_total_mas_an'].idxmax()].to_dict(),
            'plus_proche': df.loc[df[['dist_J_pc', 'dist_W2_pc']].min(axis=1).idxmin()].to_dict(),
            'plus_rouge_W1W2': df.loc[df['couleur_W1_W2'].idxmax()].to_dict(),
        },
        'couleurs_medianes': {
            'W1_W2_L': float(df[df.classe == 'L']['couleur_W1_W2'].median()),
            'W1_W2_T': float(df[df.classe == 'T']['couleur_W1_W2'].median()),
            'J_W2_L': float(df[df.classe == 'L']['couleur_J_W2'].median()),
            'J_W2_T': float(df[df.classe == 'T']['couleur_J_W2'].median()),
            'J_K_L': float(df[df.classe == 'L']['couleur_J_K'].median()),
            'J_K_T': float(df[df.classe == 'T']['couleur_J_K'].median()),
        },
    }
    with open(OUT_STATS, 'w', encoding='utf-8') as fh:
        json.dump(stats, fh, indent=2, ensure_ascii=False, default=str)
    print(f'Stats ecrites: {OUT_STATS}')


if __name__ == '__main__':
    main()
