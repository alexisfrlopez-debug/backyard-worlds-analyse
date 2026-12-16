"""Tour 10 — Durcissement du résultat Gaia DR4 (suggestion n°3 de l'évaluation
du 15/12/2026) : systématiques du « décalage de 12 % » et du « facteur 2 ».

1. Intervalles bootstrap (statistique seule) — reproduit le tableau du tour 9.
2. Sous-échantillon « propre » (sans drapeau DR4 « unreliable astrometry ») :
   le facteur 2 lointain survit-il ? Le décalage proche survit-il ?
3. Biais de Lutz–Kelker : Monte-Carlo bayésien par ancre, densité spatiale
   uniforme p(d) ∝ d², vraisemblance gaussienne sur la parallaxe.
4. Point zéro : décalage systématique ±0,02 mas propagé aux médianes.
5. Sélection : les 171 ancrages sont-ils représentatifs du catalogue ?

Sortie : data/tour10_systematiques.json (consommé par les générateurs).
Graine fixe 20261215 (convention du projet).
"""
import csv
import json

import numpy as np

ROOT = '/home/z/my-project'
CSV = f'{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv'
CATALOG = f'{ROOT}/download/donnees/byw_candidates_LT_2026.csv'
OUT = f'{ROOT}/data/tour10_systematiques.json'
SEED = 20261215
N_BOOT = 10000
ZP_SIG = 0.02          # mas, incertitude systématique du point zéro DR4
LK_DRAWS = 4000        # tirages LK par ancre


def fl(x, default=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def med(x, axis=None):
    return float(np.median(x, axis=axis)) if axis is not None else float(np.median(x))


def boot_med(x, n=N_BOOT, seed=SEED):
    """Médiane bootstrap + IC 68/90 %."""
    x = np.asarray(x, dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n, len(x)))
    draws = np.median(x[idx], axis=1)
    return med(x), float(np.percentile(draws, 16)), float(np.percentile(draws, 84)), \
        float(np.percentile(draws, 5)), float(np.percentile(draws, 95))


def lk_ratio(r, n_draws=LK_DRAWS, seed=SEED):
    """Ratio corrigé Lutz–Kelker pour une ancre : p(d | parallaxe, erreur) avec
    densité spatiale uniforme p(d) ∝ d². Retourne la médiane de d_LK / d_phot."""
    rng = np.random.default_rng(seed + int(r['nom'].split('+')[-1][:2] == 'J'))
    plx = fl(r['parallax_corr_mas'])
    e = fl(r['e_parallax_mas'])
    dphot = fl(r['dist_est_pc'])
    if not plx or not e or e <= 0:
        return fl(r['rapport_dist_phot_gaia'])
    # échantillonnage par rejet : vraisemblance × prior
    d = np.linspace(max(1.0, 1000.0 / (plx + 5 * e)), min(2000.0, 1000.0 / max(plx - 5 * e, 1e-6)), 20000)
    logl = -0.5 * ((1000.0 / d - plx) / e) ** 2 + 2.0 * np.log(d)
    p = np.exp(logl - logl.max())
    p /= p.sum()
    ds = rng.choice(d, size=n_draws, p=p)
    return float(np.median(ds) / dphot) if dphot else None


def main():
    with open(CSV, encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    a3 = [r for r in rows if r['parallax_3sigma'] == 'True']
    near = [r for r in a3 if fl(r['dist_gaia_pc']) <= 120]
    far = [r for r in a3 if fl(r['dist_gaia_pc']) > 120]
    clean = [r for r in a3 if r['unreliable_astrometry'] == 'False']
    clean_near = [r for r in clean if fl(r['dist_gaia_pc']) <= 120]
    clean_far = [r for r in clean if fl(r['dist_gaia_pc']) > 120]

    rn = [fl(r['rapport_dist_phot_gaia']) for r in near]
    rf = [fl(r['rapport_dist_phot_gaia']) for r in far]
    m, c16, c84, p5, p95 = boot_med(rn)
    res = {
        'graine': SEED,
        'n_ancres': len(a3),
        'proche': {'n': len(near), 'median': m, 'ci68': [c16, c84],
                   'ic90': [p5, p95]},
        'lointain': {'n': len(far),
                     'median': boot_med(rf)[0],
                     'ci68': [boot_med(rf)[1], boot_med(rf)[2]],
                     'ic90': [boot_med(rf)[3], boot_med(rf)[4]]},
        'propre': {'n': len(clean), 'n_proche': len(clean_near),
                   'n_lointain': len(clean_far),
                   'toutes_lointaines_drapelees': len(clean_far) == 0},
    }

    # sous-échantillon propre proche : médiane + bootstrap
    rcn = [fl(r['rapport_dist_phot_gaia']) for r in clean_near]
    m, c16, c84, p5, p95 = boot_med(rcn, seed=SEED + 1)
    res['propre']['proche_median'] = m
    res['propre']['proche_ci68'] = [c16, c84]
    res['propre']['proche_ic90'] = [p5, p95]
    res['propre']['exclut_1'] = bool(p5 > 1.0 or p95 < 1.0)

    # propre proche, chaudes (vtan > 100) vs froides
    hot_cn = [r for r in clean_near if (fl(r['vtan_gaia_km_s']) or 0) > 100]
    cold_cn = [r for r in clean_near if (fl(r['vtan_gaia_km_s']) or 0) <= 100]
    rh = [fl(r['rapport_dist_phot_gaia']) for r in hot_cn]
    rc = [fl(r['rapport_dist_phot_gaia']) for r in cold_cn]
    mh, h16, h84, h5, h95 = boot_med(rh, seed=SEED + 2) if rh else (None,) * 5
    mc_, c16_, c84_, c5_, c95_ = boot_med(rc, seed=SEED + 3) if rc else (None,) * 5
    res['propre']['proches_chaudes'] = {'n': len(hot_cn), 'median': mh,
                                        'ci68': [h16, h84], 'ic90': [h5, h95],
                                        'exclut_1': bool(h5 > 1.0 or h95 < 1.0) if rh else None}
    res['propre']['proches_froides'] = {'n': len(cold_cn), 'median': mc_,
                                        'ci68': [c16_, c84_], 'ic90': [c5_, c95_],
                                        'exclut_1': bool(c5_ > 1.0 or c95_ < 1.0) if rc else None}

    # Lutz–Kelker sur les proches propres (les lointaines propres n'existent pas)
    ratios_lk = [lk_ratio(r) for r in clean_near]
    ratios_lk = [x for x in ratios_lk if x]
    m, c16, c84, p5, p95 = boot_med(ratios_lk, seed=SEED + 4)
    res['lutz_kelker'] = {'n': len(ratios_lk), 'median': m,
                          'ci68': [c16, c84], 'ic90': [p5, p95],
                          'note': 'p(d) ∝ d² (densité uniforme), parallaxe DR4 corrigée du biais'}

    # Lutz–Kelker sur l'échantillon proche complet
    ratios_lk_all = [x for x in (lk_ratio(r) for r in near) if x]
    m2, c16a, c84a, p5a, p95a = boot_med(ratios_lk_all, seed=SEED + 5)
    res['lutz_kelker_toutes_proches'] = {'n': len(ratios_lk_all), 'median': m2,
                                         'ci68': [c16a, c84a], 'ic90': [p5a, p95a]}

    # point zéro ±0,02 mas : effet sur la médiane proche
    for sgn, key in ((+1, 'zp_plus'), (-1, 'zp_moins')):
        rr = []
        for r in near:
            plx = fl(r['parallax_corr_mas']) + sgn * ZP_SIG
            e = fl(r['e_parallax_mas'])
            rr.append(fl(r['dist_est_pc']) / (1000.0 / plx))
        res[key] = {'proche_median': med(rr),
                    'delta_vs_nominal': med(rr) - med(rn),
                    'zp_mas': sgn * ZP_SIG}

    # sélection : types spectraux
    with open(CATALOG, encoding='utf-8-sig') as f:
        cat = list(csv.DictReader(f))
    cat_types = [fl(r.get('spt_num') or r.get('spt') or 'nan') for r in cat]
    cat_types = [t for t in cat_types if t is not None and not np.isnan(t)]
    anc_types = [fl(r['spt_num']) for r in a3 if fl(r['spt_num']) is not None]
    res['selection'] = {
        'n_catalogue': len(cat_types),
        'types_ancres_l0_l3': int(sum(1 for t in anc_types if t <= 13.5)),
        'pct_ancres_l0_l3': round(100 * sum(1 for t in anc_types if t <= 13.5) / len(anc_types), 1),
        'pct_catalogue_l0_l3': round(100 * sum(1 for t in cat_types if t <= 13.5) / len(cat_types), 1),
        'G_min': float(min(fl(r['G_gaia']) for r in a3 if fl(r['G_gaia']))),
        'G_max': float(max(fl(r['G_gaia']) for r in a3 if fl(r['G_gaia']))),
        'note': 'ancres = sous-ensemble L précoces optiquement brillants détectés par Gaia ; '
                'les T/Y du catalogue ne sont pas testées',
    }

    # sous-échantillon propre lointain : médiane + bootstrap
    rcf = [fl(r['rapport_dist_phot_gaia']) for r in clean_far]
    if rcf:
        mf, f16, f84, f5, f95 = boot_med(rcf, seed=SEED + 6)
        res['propre']['lointain_median'] = mf
        res['propre']['lointain_ci68'] = [f16, f84]
        res['propre']['lointain_ic90'] = [f5, f95]
        res['propre']['lointain_exclut_1'] = bool(f5 > 1.0 or f95 < 1.0)
        res['propre']['lointain_noms'] = [r['nom'] for r in clean_far]
        # Lutz–Kelker sur les lointaines propres (parallaxes 4-8 mas, SNR modéré)
        lkf = [x for x in (lk_ratio(r) for r in clean_far) if x]
        mlf, lf16, lf84, lf5, lf95 = boot_med(lkf, seed=SEED + 7)
        res['lutz_kelker_lointaines_propres'] = {
            'n': len(lkf), 'ratio_dphot_dLK_median': 1.0 / mlf if mlf else None,
            'ci68_ratio': [1.0 / lf84 if lf84 else None, 1.0 / lf16 if lf16 else None],
            'ratio_dLK_dphot_median': mlf,
        }

    # déciles du ratio proche pour le texte
    res['proche']['deciles'] = [float(np.percentile(rn, q)) for q in (10, 25, 50, 75, 90)]

    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
