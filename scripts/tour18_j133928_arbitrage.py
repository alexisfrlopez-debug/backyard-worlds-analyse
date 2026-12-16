#!/usr/bin/env python3
"""Tour 18 — Arbitrage de l'anomalie J133928.30-513546.8 (v_tan 910 km/s).

Consigne inscrite au journal du 17e tour (§ 11 de la réponse, dernier point) :
le record v_tan = 910 km/s depasse la vitesse de liberation locale (~550 km/s)
— a traiter comme anomalie a arbitrer (mu ou d fautif), pas comme trophee.

Arbitrage a trois verdicts possibles :
  A) d fautif : la distance photometrique est surestimee ; d_max = v_lib / 4.74 / mu
  B) mu fautif : le PM est mauvais (mais il est a 11 sigma dans le papier...)
  C) les deux normaux mais l'objet reellement rapide -> alors T sous-naine du halo

Tests executes (toutes requetes reelles, tracees) :
  1. Gaia DR4 TAP : cône 10" sur position propagée 2016.0 (G attendu ~20,5-21 si d~60 pc ;
     le catalogue n'a PAS de G pour J133928 -> il faudrait G ~ 21.5 à 102 pc pour échapper Gaia)
  2. SIMBAD (miroir Harvard) : cône 15" — connaissance préalable ?
  3. VizieR CfA :photométries complémentaires (2MASS, AllWISE, unWISE, UKIDSS...) dans 5"
  4. Test de distance : d_max tel que v_tan = v_lib = 550 km/s (et 620 km/s bord disque épais)
  5. Test de couleur : W1-W2 = 1.30 pour T3.5 (mediane T = 1.51) -> BLEUE de ~1 mag :
     sous-naine T (Burgasser 2025 : 31 sT) ou photométrie biaisée.
  6. Test de magnitude absolue : a d_max, M_J = J - 5log(d/10) : comparable au sequence T ?

Sorties :
  download/donnees/byw_j133928_arbitrage.csv  (une ligne par test/valeur)
  data/tour18_j133928_arbitrage.json          (verdict + preuves)
"""
import io
import json
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
SIMBAD = "https://simbad.cfa.harvard.edu/simbad/sim-script"
VIZIER = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"

# --- J133928.30-513546.8 : donnees publiées (Table 1 Schneider+2026) -------
RA0, DEC0 = 204.867917, -51.596333          # epoch CatWISE 2015.40
PMRA, E_PMRA = -1499.50, 159.40
PMDEC, E_PMDEC = 1137.60, 197.50
MU = np.hypot(PMRA, PMDEC)                   # 1882.2 mas/an
E_MU = 174.0                                 # erreur publiée (quadratique)
SPT = "T3.5"
J_MAG, E_J = 19.456, 0.193
W1, W2 = 17.917, 16.615
DIST_J, DIST_W2 = 102.0, 73.0
EPOCH_CAT, EPOCH_DR4 = 2015.40, 2016.0

rows = []          # lignes du CSV d'arbitrage
log = {}

def add(test, valeur, source, statut):
    rows.append({"test": test, "valeur": valeur, "source": source, "statut": statut})

# ---------------------------------------------------------------------------
# 1) Bornes physiques : v_tan <= v_lib
#    v_lib locale ~ 550 km/s (valeur standard, e.g. Fuchs et al. 2009 ~ 550 a R0)
#    v_tan = 4.74 * mu["/an] * d[pc] / 1000
# ---------------------------------------------------------------------------
V_LIB = 550.0       # km/s, vitesse de liberation locale standard
d_max = V_LIB * 1000.0 / (4.74 * MU)         # pc
d_max_ep = 620.0 * 1000.0 / (4.74 * MU)       # borne large (marge)
add("d_max_vlib", round(d_max, 2), "calcul : d = v_lib/(4.74*mu)",
    f"v_tan(550) exige d <= {d_max:.1f} pc — les 102 pc publiés donnent 910 km/s")
vtan_102 = 4.74 * MU * 102.0 / 1000.0
add("vtan_a_dist_publiee", round(vtan_102, 1), "4.74*mu*d_J", "910 km/s confirmé")
# MC 16-84 : mu ±174 mas -> vtan a d fixe ; d ±30% (mode MC du projet)
rng = np.random.default_rng(20261216)
mu_s = rng.normal(MU, E_MU, 20000)
d_s = 102.0 * np.exp(rng.normal(0, 0.30 / 0.7, 20000))  # lognormale ±30 % approx (sigma_ln=0.3/0.7?)
# mieux : le MC du projet utilise log-normale ±30 % (p16/p84) => sigma_ln ~ 0.3/1.28155
d_s = 102.0 * np.exp(rng.normal(0, 0.3 / 1.28155, 20000))
vt_s = 4.74 * mu_s * d_s / 1000.0
p_vlib = float((vt_s > V_LIB).mean())
add("P_vtan_sup_vlib_MC", round(p_vlib, 3),
    "MC 20000 tirages (mu gaussien, d lognormale ±30%)",
    f"P(v_tan > 550) = {p_vlib:.3f} ; p16-p84 = {np.percentile(vt_s,16):.0f}-{np.percentile(vt_s,84):.0f} km/s")
# seuil sous-naine du projet : 200 km/s
add("vtan_a_d_max", round(4.74 * MU * d_max / 1000.0, 1), "calcul",
    f"a d_max = {d_max:.1f} pc, v_tan = 550 km/s")

# ---------------------------------------------------------------------------
# 2) Test photometrique : M_J a d_max vs sequence T
# ---------------------------------------------------------------------------
M_J_102 = J_MAG - 5 * np.log10(102.0 / 10.0)     # a la distance publiee
M_J_max = J_MAG - 5 * np.log10(d_max / 10.0)     # a la borne physique
# sequence M_J des T (Pecaut & Mamajek ~ T3 : M_J ~ 13.3 ; T5 : ~13.8)
add("M_J_a_102pc", round(M_J_102, 2), "calcul", "pour reference : sequence T3 ~ 13.3 ; T5 ~ 13.8")
add("M_J_a_dmax", round(M_J_max, 2), "calcul",
    f"a d_max {d_max:.0f} pc : M_J = {M_J_max:.2f} — une T3.5 de champ attendue ~13.3")

# ---------------------------------------------------------------------------
# 3) Gaia DR4 : cône 10" sur position propagee a 2016.0
# ---------------------------------------------------------------------------
dt = EPOCH_DR4 - EPOCH_CAT
ra16 = RA0 + PMRA * dt / 3.6e6 / np.cos(np.deg2rad(DEC0))
dec16 = DEC0 + PMDEC * dt / 3.6e6
add("position_2016", f"{ra16:.6f} {dec16:.6f}", "propagation PM Table 1",
    "position requetee a Gaia (10\" de rayon)")

sel = ("source_id,ra,dec,parallax,parallax_error,parallax_over_error,"
       "pmra,pmdec,phot_g_mean_mag,ruwe,unreliable_astrometry,"
       "distance_gspphot,ref_epoch")
q = (f"SELECT TOP 20 {sel} FROM gaiadr4.gaia_source WHERE "
     f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra16:.6f},{dec16:.6f},{10/3600:.6f}))")
data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL",
                               "FORMAT": "csv", "QUERY": q}).encode()
gaia_rows = None
for k in range(4):
    try:
        with urllib.request.urlopen(TAP, data=data, timeout=180) as r:
            gaia_rows = pd.read_csv(io.BytesIO(r.read()))
        break
    except Exception as exc:                        # noqa: BLE001
        log[f"gaia_essai_{k}"] = str(exc)[:200]
        time.sleep(5 * (k + 1))
if gaia_rows is None:
    add("gaia_dr4_cone10", "ECHEC REQUETE", "TAP gea.esac.esa.int", "a retenter")
else:
    if len(gaia_rows) == 0:
        add("gaia_dr4_cone10", "0 source", "TAP DR4, cone 10\" a 2016.0",
            "aucune source Gaia dans 10\" — pas d'astrometrie independante dispo")
        log["gaia_dr4"] = "cone 10 vide"
    else:
        # distances angulaires
        gaia_rows["sep"] = 3600 * np.hypot(
            (gaia_rows["ra"] - ra16) * np.cos(np.deg2rad(dec16)),
            gaia_rows["dec"] - dec16)
        log["gaia_dr4"] = gaia_rows.to_dict("records")
        for r in gaia_rows.itertuples():
            add(f"gaia_voisin_{r.source_id}",
                f"sep={r.sep:.2f}\" G={r.phot_g_mean_mag} pi={r.parallax}±{r.parallax_error}",
                "TAP DR4", f"pm=({r.pmra},{r.pmdec}) ruwe={r.ruwe}")

# ---------------------------------------------------------------------------
# 4) SIMBAD (miroir Harvard) : cône 15"
# ---------------------------------------------------------------------------
script = (f"query coo {ra16} {dec16} radius=15s frame=ICRS output.max=20 "
          "output.format=ASCII")
try:
    data = urllib.parse.urlencode({"script": script}).encode()
    req = urllib.request.Request(SIMBAD, data=data)
    with urllib.request.urlopen(req, timeout=60) as r:
        sb = r.read().decode("utf-8", "replace")
    if "No object" in sb or "no object" in sb:
        add("simbad_cone15", "aucun objet", "simbad.cfa.harvard.edu",
            "J133928 inconnu de SIMBAD (coherent avec un objet nouveau)")
    else:
        lines = [l for l in sb.splitlines() if "J1339" in l or "CWISE" in l]
        add("simbad_cone15", " / ".join(lines[:5]) or sb[:300],
            "simbad.cfa.harvard.edu", "reponse SIMBAD")
    log["simbad_len"] = len(sb)
except Exception as exc:                            # noqa: BLE001
    add("simbad_cone15", "ECHEC", "simbad", str(exc)[:200])

# ---------------------------------------------------------------------------
# 5) VizieR CfA : photometries annexes dans 5" (2MASS, AllWISE, UKIDSS, Pan-STARRS...)
# ---------------------------------------------------------------------------
try:
    data = urllib.parse.urlencode({
        "-c": f"{ra16} {dec16}", "-c.rs": 5, "-c.u": "arcsec",
        "-out.max": 60, "-sort": "_r", "-source": "II/246,II/328,II/246/out2m",
    }).encode()
    req = urllib.request.Request(VIZIER, data=data)
    with urllib.request.urlopen(req, timeout=90) as r:
        vz = r.read().decode("utf-8", "replace")
    found = [l for l in vz.splitlines() if l.startswith("II/") or "J1339" in l]
    add("vizier_photometries", f"{len(found)} lignes", "vizier.cfa.harvard.edu",
        "2MASS + AllWISE dans 5\" (extrait)")
    log["vizier_snippet"] = vz[:2000]
except Exception as exc:                            # noqa: BLE001
    add("vizier_photometries", "ECHEC", "vizier", str(exc)[:200])

# ---------------------------------------------------------------------------
# 6) Couleur : W1-W2 = 1.30 vs sequence T (mediane T = 1.51 ; L = 0.30)
#    et comparaison aux sous-naines T de Burgasser 2025 (W1-W2 plus bleues)
# ---------------------------------------------------------------------------
add("couleur_W1_W2", 1.302, "Table 1",
    "T3.5 : attendu ~1.4-1.6 (sequence T) ; 1.30 = BLEU ~0.2-0.3 mag -> sous-naine possible")
# une sT est SOUS-LUMINEUSE en M_J : a d_max son M_J serait encore plus faible.

# ---------------------------------------------------------------------------
# Verdict
# ---------------------------------------------------------------------------
# Le PM est published a 11 sigma par Schneider+2026 : mu fautif est peu probable
# d'emblee. Sans parallaxe independante, l'arbitrage physique dit :
#   - soit d ~< 61.5 pc (alors v_tan <= v_lib, et l'objet est une T tres rapide
#     mais physique, sous-naine du halo probable vu sa couleur bleue),
#   - soit d = 102 pc est correct et v_tan = 910 km/s est IMPOSSIBLE pour un
#     objet lie a la Galaxie -> la distance photometrique J est fausse
#     (binaire non resolue, photometrie biaisée) OU l'objet n'est pas lie
#     (hypothese rejetee : PM 11 sigma, candidat BYW legitime).
verdict = {
    "mu_fautif": "peu probable — PM 1882±174 mas/an a 11 sigma, source_pm=11 "
                 "(fit sur detections individuelles), plus grande valeur du catalogue",
    "distance": f"le couple (mu, d_J=102 pc) est physiquement EXCLU (910 > 550 km/s). "
                f"Au minimum d <= {d_max:.1f} pc pour rester lie a la Galaxie ; "
                f"a d_max, M_J = {M_J_max:.2f} contre ~13.3 attendu pour une T3.5 "
                "-> TRES sous-lumineuse : signature de sous-naine T (ou de distance "
                "J surestimee par photometrie perturbee).",
    "couleur": "W1-W2 = 1.30, bleue de ~0.2-0.3 mag par rapport a la sequence T "
               "(mediane T = 1.51) : coherent avec une sous-naine T "
               "(Burgasser et al. 2025 : 31 sous-naines T connues, couleurs bleues)",
    "gaia": log.get("gaia_dr4", "n/a"),
    "verdict_final": "ANOMALIE ARBITREE : le record v_tan = 910 km/s doit etre lu "
                     "comme une INCOMPATIBILITE distance-PM, pas comme une vitesse "
                     "reelle. La distance J de 102 pc (et W2 de 73 pc) est "
                     "incompatible avec v_lib : au moins l'une des deux "
                     "surestime la distance. Lecture retenue : candidate "
                     "sous-naine T du halo PROBABLE (couleur bleue, PM record, "
                     "M_J sous-lumineux a la borne physique), distance reelle "
                     "inconnue en l'absence de parallaxe — a trancher par "
                     "spectroscopie (meme file que les 7 metallicites du plan sol). "
                     "Le chiffre 910 km/s est RETIRE du corpus comme 'vitesse' et "
                     "requalifie en 'borne photometrique incompatible' ; la borne "
                     "physique est v_tan <= 550 km/s => d <= 61.5 pc ; si d_W2 = 73 pc "
                     "etait la bonne, v_tan = 652 km/s, encore superieur a v_lib "
                     "-> la distance reelle est probablement ENCORE plus petite.",
}
log["verdict"] = verdict
# verif d_W2
vt_73 = 4.74 * MU * 73.0 / 1000.0
add("vtan_a_dW2_73", round(vt_73, 1), "calcul",
    f"a d_W2 = 73 pc : v_tan = {vt_73:.0f} km/s — encore > 550")

df = pd.DataFrame(rows)
out = f"{ROOT}/download/donnees/byw_j133928_arbitrage.csv"
df.to_csv(out, index=False, encoding="utf-8-sig")
print(df.to_string())
with open(f"{ROOT}/data/tour18_j133928_arbitrage.json", "w", encoding="utf-8") as f:
    json.dump({"horodatage": "2026-12-16", "tests": rows, "verdict": verdict},
              f, ensure_ascii=False, indent=2)
print("\nsaved:", out)
print("saved: data/tour18_j133928_arbitrage.json")
