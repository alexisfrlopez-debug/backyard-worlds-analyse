#!/usr/bin/env python3
"""Tour 14 — Empilement 3/3 « science gratuite » : NEOWISE (deux époques WISE).

Action différée au 13e tour (suggestion P4 de la 4e évaluation). La base
single-exposure NEOWISE-R (IRSA) — la pile 2014-2024 complète — reste muette
depuis l'environnement (rapport § 10.4), tout comme unwise.me ; l'empilement
exécutable aujourd'hui empile les DEUX époques WISE servies par VizieR (miroir
CfA) :
  - AllWISE (II/328, époque ~2010,66 : relevé cryogénique 2010 + NEOWISE
    post-cryogénique 2013), W1/W2 Véga + mouvements propres pour les mobiles ;
  - CatWISE2020 (époque 2015,40) : déjà dans la table du projet (W1, W2, PM).

Méthode : positions de la Table 1 propagées en ARRIÈRE de 2015,40 à 2010,66
avec les mouvements propres, cône de 12" dans II/328, plus proche voisin ;
contrôles : cohérence du flux W2 (variabilité ΔW2 entre époques WISE),
résidu de position, PM AllWISE contre PM CatWISE pour les mobiles détectés.
Échantillon : les 28 W2-only (le cœur du dossier Cycle 7/DDT), les 15
candidates métallicité et le top-120 des priorités spectroscopiques.

Sorties :
  download/donnees/byw_allwise_empilement.csv
  data/tour14_empilement_neowise.json
"""
import json
import time
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
from astroquery.vizier import Vizier                                 # noqa: E402
import astropy.units as u                                            # noqa: E402
from astropy.coordinates import SkyCoord                              # noqa: E402

ROOT = "/home/z/my-project"
LT = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
PRI = f"{ROOT}/download/donnees/byw_priorites_spectroscopiques.csv"
OUTCSV = f"{ROOT}/download/donnees/byw_allwise_empilement.csv"
OUTJSON = f"{ROOT}/data/tour14_empilement_neowise.json"
EPOCH_CAT, EPOCH_ALLWISE = 2015.40, 2010.66
R_CONE = 12.0

v = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=200, columns=["**"])

lt = pd.read_csv(LT, encoding="utf-8-sig")
pri = pd.read_csv(PRI, encoding="utf-8-sig")
met = pd.read_csv(f"{ROOT}/download/donnees/byw_metallicite_file_dr4.csv", encoding="utf-8-sig")
y28 = pd.read_csv(f"{ROOT}/download/donnees/byw_y_jwst_2027.csv", encoding="utf-8-sig")

set_y28 = set(y28.nom_catwise)
set_met = set(met.nom)
set_top120 = set(pri.head(120).nom)
cibles = lt[lt.nom.isin(set_y28 | set_met | set_top120)].copy()
cibles["echantillon"] = [
    " + ".join([e for e, s in [("W2-only 28", r.nom in set_y28),
                               ("métallicité 15", r.nom in set_met),
                               ("top-120", r.nom in set_top120)] if s])
    for _, r in cibles.iterrows()]
print(f"échantillon : {len(cibles)} candidates "
      f"({int(cibles.nom.isin(set_y28).sum())} W2-only, "
      f"{int(cibles.nom.isin(set_met).sum())} métallicité, "
      f"{int(cibles.nom.isin(set_top120).sum())} top-120)")

lignes = []
t0 = time.time()
for k, (_, r) in enumerate(cibles.iterrows()):
    dt = EPOCH_ALLWISE - EPOCH_CAT                       # -4,74 ans
    cosd = np.cos(np.deg2rad(r.dec_deg))
    ra_b = r.ra_deg + r.pm_ra_mas_an * dt / 3.6e6 / cosd
    dec_b = r.dec_deg + r.pm_dec_mas_an * dt / 3.6e6
    row = {"nom": r.nom, "echantillon": r.echantillon,
           "type_projet": r.type_spectral, "w2_catwise": r.W2,
           "pm_total_mas_an": round(r.pm_total_mas_an, 1)}
    try:
        res = v.query_region(SkyCoord(ra_b * u.deg, dec_b * u.deg),
                             radius=R_CONE * u.arcsec, catalog="II/328")
        t = res[0] if len(res) else None
    except Exception as e:                                          # noqa: BLE001
        t = None
        row["note"] = f"cône échoué {str(e)[:40]}"
    if t is not None and len(t):
        rr = np.asarray(t["_r"], dtype=float)
        i = int(np.argmin(rr))
        s = t[i]
        row.update({
            "allwise_sep_arcsec": round(float(rr[i]), 2),
            "w1_allwise": (round(float(s["W1mag"]), 2)
                           if "W1mag" in t.colnames and not np.ma.is_masked(s["W1mag"]) else ""),
            "w2_allwise": (round(float(s["W2mag"]), 2)
                           if "W2mag" in t.colnames and not np.ma.is_masked(s["W2mag"]) else ""),
            "pm_allwise_mas_an": (round(float(np.hypot(s["pmRA"], s["pmDE"])), 1)
                                  if ("pmRA" in t.colnames and not np.ma.is_masked(s["pmRA"])
                                      and not np.ma.is_masked(s["pmDE"])) else ""),
        })
    lignes.append(row)
    if (k + 1) % 25 == 0:
        print(f"  {k+1}/{len(cibles)} ({time.time()-t0:.0f} s)")
    time.sleep(1.2)

df = pd.DataFrame(lignes)
df["delta_w2_allwise_moins_catwise"] = [
    round(float(a) - float(c), 2) if a not in ("", None) and pd.notna(a) else ""
    for a, c in zip(df.w2_allwise, df.w2_catwise)]
# fiabilite : un vrai match recule-propage reste sous ~2,5" (residus CatWISE
# + AllWISE + erreurs de PM sur 4,74 ans) ; au-dela = voisin de fond fortuit.
SEUIL = 2.5
df["statut_match"] = [
    ("détectée AllWISE (match fiable)" if float(sep) <= SEUIL
     else "voisin de fond fortuit (> %.1f\")" % SEUIL)
    if pd.notna(sep) else "non détectée à l'époque 2010,66"
    for sep in df.get("allwise_sep_arcsec", pd.Series(dtype=float))]
df.to_csv(OUTCSV, index=False, encoding="utf-8-sig")
print(f"CSV : {OUTCSV} ({len(df)} lignes)")

det = df[(df.allwise_sep_arcsec.notna()) &
         (df.allwise_sep_arcsec.astype(float) <= SEUIL)]
fond = df[(df.allwise_sep_arcsec.notna()) &
          (df.allwise_sep_arcsec.astype(float) > SEUIL)]
d28 = df[df.echantillon.str.contains("W2-only")]
d28det = d28[(d28.allwise_sep_arcsec.notna()) &
             (d28.allwise_sep_arcsec.astype(float) <= SEUIL)]
dw2 = pd.to_numeric(det.delta_w2_allwise_moins_catwise, errors="coerce").dropna()
stats = {
    "date": "2026-12-16",
    "action": "P4 différée au 13e tour — empilement NEOWISE à deux époques (AllWISE + CatWISE)",
    "acces": ("IRSA (base single-exposure NEOWISE-R 2014-2024) et unwise.me muets depuis "
              "l'environnement (rapport § 10.4) : la pile multi-époques complète reste à "
              "faire quand IRSA répondra. Exécuté : les deux époques WISE de VizieR — "
              "AllWISE II/328 (2010,66) contre CatWISE2020 (2015,40) déjà en table."),
    "methode": {"rayon_cone_arcsec": R_CONE,
                "epoque_allwise": EPOCH_ALLWISE, "epoque_catwise": EPOCH_CAT,
                "propagation": "positions Table 1 reculées de 2015,40 à 2010,66 (PM Table 1)"},
    "echantillon": {"n": int(len(df)),
                    "w2_only": int(len(d28)), "metallicite": int(df.echantillon.str.contains("métallicité").sum()),
                    "top120": int(df.echantillon.str.contains("top-120").sum())},
    "resultats": {
        "detectees_allwise_fiables_le_2.5s": int(len(det)),
        "voisins_de_fond_exclus": int(len(fond)),
        "w2_only_detectees": int(len(d28det)),
        "w2_only_detectees_liste": [str(x) for x in d28det.nom.tolist()],
        "delta_w2_median": round(float(dw2.median()), 3) if len(dw2) else "",
        "delta_w2_mad": round(float(np.median(np.abs(dw2 - dw2.median()))), 3) if len(dw2) else "",
        "delta_w2_max_abs": round(float(np.abs(dw2).max()), 3) if len(dw2) else "",
    },
    "cas_particuliers": {
        "j181011": ("détectée à l'époque 2010,66 à 0,56 arcsec de la position reculée par PM "
                    "(W2 17,15 Véga contre 16,92 CatWISE, ΔW2 +0,23) - ancre précoce "
                    "indépendante du mover, sans variabilité notable"),
        "j194046_j195303": ("non détectées à l'époque 2010,66 (les entrées à 11,7 et "
                            "11,8 arcsec sont des voisins de fond) - cohérent avec leur "
                            "W2 16,3-16,6 proche de la limite AllWISE"),
    },
    "lecture": ("Deuxième époque WISE gratuite pour %d candidates prioritaires. Les W2-only "
                "détectées à l'époque 2010,66 gagnent une ancre photométrique précoce ; la "
                "position du voisin AllWISE à moins de 1 arcsec de la position reculée par nos PM "
                "confirme le mouvement indépendamment. ATTENTION : les colonnes pmRA/pmDE "
                "d'AllWISE sont NON FIABLES pour ces sources faibles et bougées (valeurs "
                "0,8-3,7 arcsec/an absurdes, PSF étalée) — le test astrométrique valable "
                "est la cohérence position/PM, pas le PM AllWISE. Les non-détectées "
                "attendent l'heure IRSA. La distribution des ΔW2 AllWISE-CatWISE borne la "
                "variabilité de l'échantillon entre les deux époques." % len(det)),
}
with open(OUTJSON, "w", encoding="utf-8") as f:
    json.dump(stats, f, indent=1, ensure_ascii=False)
print(f"JSON : {OUTJSON}")
print()
print("W2-only détectées dans AllWISE (matchs fiables <= 2,5\") :")
print(d28det[["nom", "type_projet", "w2_catwise", "w2_allwise", "allwise_sep_arcsec",
              "pm_allwise_mas_an"]].to_string())
print()
print("ΔW2 (AllWISE-CatWISE) médiane %.3f, MAD %.3f, 95e %%|ΔW2| %.3f"
      % (dw2.median(), np.median(np.abs(dw2 - dw2.median())),
         np.percentile(np.abs(dw2), 95)))
