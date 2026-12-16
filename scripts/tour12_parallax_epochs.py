#!/usr/bin/env python3
"""Tour 12 — Plan d'époques à facteur de parallaxe pour la voie B (suggestion 5).

Réponse à la suggestion n°5 : « étoffer la voie B : ≥ 4-5 époques ; planifier
le facteur de parallaxe ; budgéter la réference/la distorsion. »

La voie B (7 candidates à mouvement propre faiblement significatif, < 3 sigma)
reçoit 4 époques NIRCam F444W (au lieu de 3) CHOISIES pour maximiser la
contrainte de parallaxe, plus l'ancre CatWISE 2015,40. Le plan :

  - éphéméride solaire USNO (fiche §5.8, contournement astropy) -> vecteur
    Terre barycentrique E(t) (au) ;
  - facteur de parallaxe par époque : f_alpha(t) = E(t)·e_alpha,
    f_delta(t) = E(t)·e_delta (au) ;
  - matrice de design du fit à 5 paramètres (x0, y0, mu_alpha, mu_delta, pi)
    sur 4 époques NIRCam (sigma = 15 mas, astrométrie référencée Gaia DR4,
    distorsion résolue par TweakReg) + ancre CatWISE (sigma = 200 mas,
    époque 2015,396) -> sigma_pi ;
  - grille bimensuelle 01/07/2028-30/06/2029 filtrée par élongation solaire
    85-135 deg (fenêtres du plan Cycle 7), espacement minimal 21 j ;
  - choix exhausif de la combinaison de 4 dates minimisant sigma_pi
    (5 dates aussi, pour l'option « 5e époque »).

Sorties :
  data/tour12_parallax_epochs.json
  download/donnees/byw_voieB_epoques_parallaxe.csv
"""
import itertools
import json
from datetime import date, timedelta

import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
CSV_PLAN = f"{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv"
OUT_JSON = f"{ROOT}/data/tour12_parallax_epochs.json"
OUT_CSV = f"{ROOT}/download/donnees/byw_voieB_epoques_parallaxe.csv"

EPS = np.radians(23.43928)
SIG_NIRCAM_MAS = 15.0     # par époque, référencée Gaia (10-20 mas réaliste)
SIG_ANCRE_MAS = 200.0     # CatWISE 2015,396 (150-250 mas)
EPOCH_ANCRE = 2015.396
N_EPOCHS = 4              # baseline (5 en option)
DMIN_J, ESPACEMENT_J = 85, 135   # élongation ; espacement min 21 j


def jd00(d):
    return d.toordinal() + 1721424.5


def sun_ecl_unit(jd):
    """Direction solaire géocentrique (unité, écliptique) — USNO 1990."""
    n = jd - 2451545.0
    g = np.radians((357.528 + 0.9856003 * n) % 360)
    lam = np.radians((280.460 + 0.9856474 * n
                      + 1.915 * np.sin(g) + 0.020 * np.sin(2 * g)) % 360)
    return np.array([np.cos(lam), np.sin(lam), 0.0]), g


def earth_equat(jd):
    """Position de la Terre (au, équatorial J2000) : -R(t)·S(t)."""
    s_ecl, g = sun_ecl_unit(jd)
    r_au = 1.00014 - 0.01671 * np.cos(g) - 0.00014 * np.cos(2 * g)
    e_ecl = -r_au * s_ecl
    x, y, z = e_ecl
    return np.array([x, y * np.cos(EPS) - z * np.sin(EPS),
                     y * np.sin(EPS) + z * np.cos(EPS)])


def sun_unit_equat(jd):
    s_ecl, _ = sun_ecl_unit(jd)
    x, y, z = s_ecl
    return np.array([x, y * np.cos(EPS) - z * np.sin(EPS),
                     y * np.sin(EPS) + z * np.cos(EPS)])


def parallax_factors(ra_rad, dec_rad, jd):
    """(f_alpha, f_delta) en au pour une cible, à l'époque jd."""
    E = earth_equat(jd)
    e_alpha = np.array([-np.sin(ra_rad), np.cos(ra_rad), 0.0])
    e_delta = np.array([-np.sin(dec_rad) * np.cos(ra_rad),
                        -np.sin(dec_rad) * np.sin(ra_rad), np.cos(dec_rad)])
    return float(E @ e_alpha), float(E @ e_delta)


def sigma_pi(ra_rad, dec_rad, jds):
    """sigma_pi (mas) du fit 5 paramètres : 4+ époques NIRCam + ancre CatWISE."""
    t_ref = jds[0]
    rows, sig, t_yrs = [], [], []
    for jd in jds:
        fa, fd = parallax_factors(ra_rad, dec_rad, jd)
        rows += [[1, 0, jd - t_ref, 0, -fa],
                 [0, 1, 0, jd - t_ref, -fd]]
        sig += [SIG_NIRCAM_MAS, SIG_NIRCAM_MAS]
    # ancre CatWISE
    jd_a = 2451545.0 + (EPOCH_ANCRE - 2000.0) * 365.25
    fa, fd = parallax_factors(ra_rad, dec_rad, jd_a)
    rows += [[1, 0, jd_a - t_ref, 0, -fa],
             [0, 1, 0, jd_a - t_ref, -fd]]
    sig += [SIG_ANCRE_MAS, SIG_ANCRE_MAS]
    A = np.array(rows)
    W = np.diag(1.0 / np.array(sig) ** 2)
    cov = np.linalg.inv(A.T @ W @ A)
    return float(np.sqrt(cov[4, 4]))


# ------------------------------------------------------------------ cibles
plan = pd.read_csv(CSV_PLAN, encoding="utf-8-sig")
voieB = plan[plan["voie"] == "B"].copy()
assert len(voieB) == 7, len(voieB)

# grille bimestrielle de la fenêtre GO Cycle 7 (01/07/2028 - 30/06/2029)
d0, d1 = date(2028, 7, 1), date(2029, 6, 30)
grid = [d0 + timedelta(days=k) for k in range(0, (d1 - d0).days + 1, 14)]
print(f"grille : {len(grid)} dates bimensuelles de {grid[0]} à {grid[-1]}")

# contrôle de l'éphéméride (le Soleil doit balayer la déclinaison ±23,4 deg)
_dec_sun = [np.degrees(np.arcsin(sun_unit_equat(jd00(d))[2])) for d in grid[:13]]
assert min(_dec_sun) < -15 and max(_dec_sun) > 15, "éphéméride incohérente"
print(f"contrôle solaire : dec balaye {min(_dec_sun):.1f} à {max(_dec_sun):.1f} deg (OK)")

res, rows_csv = {}, []
for _, t in voieB.iterrows():
    ra, dec = np.deg2rad(t["ra_deg"]), np.deg2rad(t["dec_deg"])
    n_target = np.array([np.cos(dec) * np.cos(ra),
                         np.cos(dec) * np.sin(ra), np.sin(dec)])
    # dates visibles (élongation 85-135 deg)
    vis = []
    for d in grid:
        s = sun_unit_equat(jd00(d))
        el = np.degrees(np.arccos(np.clip(float(s @ n_target), -1, 1)))
        if DMIN_J <= el <= 135:
            vis.append(d)
    jds_vis = [jd00(d) for d in vis]
    # combinaisons de 4 (et 5) dates minimisant sigma_pi
    best4, best5 = None, None
    for k, esp in ((N_EPOCHS, 21), (N_EPOCHS + 1, 14)):
        cands = []
        for combo in itertools.combinations(range(len(vis)), k):
            dd = [vis[i] for i in combo]
            if any((dd[i + 1] - dd[i]).days < esp for i in range(len(dd) - 1)):
                continue
            sp = sigma_pi(ra, dec, [jd00(d) for d in dd])
            cands.append((sp, dd))
        if cands:
            cands.sort(key=lambda x: x[0])
            if k == 4:
                best4 = cands[0]
            else:
                best5 = cands[0]
    if best4 is None:  # sécurité : sans contrainte d'espacement
        cands = sorted((sigma_pi(ra, dec, [jd00(d) for d in dd]), dd)
                       for dd in itertools.combinations(vis, N_EPOCHS))
        best4 = cands[0]
    sp4, dd4 = best4
    sp5, dd5 = best5 if best5 else (float("nan"), [])
    # balancement parallaxe p2p (mas pour pi = 100 mas)
    fa = np.array([parallax_factors(ra, dec, jd00(d))[0] for d in dd4])
    fd = np.array([parallax_factors(ra, dec, jd00(d))[1] for d in dd4])
    swing = 100.0 * float(np.hypot(fa.max() - fa.min(), fd.max() - fd.min()))
    res[t["nom_catwise"]] = {
        "lat_ecl_deg": round(float(t["lat_ecl_deg"]), 1),
        "dates_visibles": len(vis),
        "epoques_optimales": [d.isoformat() for d in dd4],
        "sigma_pi_4ep_mas": round(sp4, 2),
        "sigma_pi_5ep_mas": round(sp5, 2) if np.isfinite(sp5) else None,
        "gain_5e_epoque_pct": round(100 * (1 - sp5 / sp4), 1) if np.isfinite(sp5) else None,
        "balancement_p2p_mas_pour_pi100": round(swing, 1),
        "signif_pi_d20pc": round(50.0 / sp4, 1),
        "signif_pi_d30pc": round(33.3 / sp4, 1),
    }
    rows_csv.append({
        "nom_catwise": t["nom_catwise"],
        "voie": "B",
        "ra_deg": t["ra_deg"], "dec_deg": t["dec_deg"],
        "lat_ecl_deg": round(float(t["lat_ecl_deg"]), 1),
        "epoque_1": dd4[0].isoformat(), "epoque_2": dd4[1].isoformat(),
        "epoque_3": dd4[2].isoformat(), "epoque_4": dd4[3].isoformat(),
        "sigma_pi_4ep_mas": round(sp4, 2),
        "sigma_pi_5ep_option_mas": round(sp5, 2) if np.isfinite(sp5) else None,
        "pi_signif_a_20pc": round(50.0 / sp4, 1),
        "pi_signif_a_30pc": round(33.3 / sp4, 1),
        "balancement_p2p_mas_pi100": round(swing, 1),
        "dates_visibles_grille": len(vis),
    })
    print(f"{t['nom_catwise']}: {len(vis)} dates visibles, "
          f"4 époques {dd4[0]}..{dd4[3]}, sigma_pi = {sp4:.1f} mas "
          f"(5 ép. {sp5:.1f}"
          + (f", gain {100*(1-sp5/sp4):.0f}%" if np.isfinite(sp5) else "") + ")")

# méta
res["_meta"] = {
    "sigma_nircam_mas": SIG_NIRCAM_MAS,
    "sigma_ancre_catwise_mas": SIG_ANCRE_MAS,
    "epoque_ancre": EPOCH_ANCRE,
    "hypotheses": ("4 époques NIRCam F444W à sigma 15 mas (référence Gaia DR4, "
                   "distorsion TweakReg) + ancre CatWISE 2015,40 à 200 mas ; "
                   "fit 5 paramètres (position, PM, parallaxe) ; grille "
                   "bimensuelle contrainte par l'élongation 85-135 deg ; "
                   "sigma_pi minimisé par choix exhaustif."),
    "dof": "10 mesures (4 époques x 2 + ancre x 2) - 5 paramètres = 5 ddl",
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
pd.DataFrame(rows_csv).to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
sp_med = float(np.median([v["sigma_pi_4ep_mas"] for k, v in res.items()
                          if not k.startswith("_")]))
print(f"\nmédiane sigma_pi (4 époques) = {sp_med:.1f} mas ; "
      f"parallaxe >= 5 sigma pour toute cible à d <= {50.0/sp_med*5:.0f} pc "
      f"(pi >= {5*sp_med:.0f} mas)")
print("OK :", OUT_CSV)
