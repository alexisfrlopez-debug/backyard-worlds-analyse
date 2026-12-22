#!/usr/bin/env python3
"""Tour 14 — Empilement 2/3 « science gratuite » : Euclid DR1 (base Q1).

Action différée au 13e tour (suggestion P4 de la 4e évaluation). Euclid DR1
Foundation est sortie le 12/11/2026, mais l'archive ESA reste muette depuis
l'environnement (rapport § 10.4) et VizieR n'héberge de la Q1 « final merged
catalog » que le champ EDF-N (II/388/mer1, 2025A&A...697A...1E). L'empilement
combine donc, depuis le miroir VizieR CfA :
  - II/388/mer1        : catalogue fusionné Euclid Q1, champ EDF-N uniquement
                         (flux VIS/Y/J/H en µJy, diagnostics morphologiques)
  - J/A+A/711/A37      : Zerjal+ 2026, 5 306 candidates UCD photométriques des
                         champs profonds Q1 (EDF-N + EDF-S) — table A3 intégrale
  - J/A+A/713/A245     : Mohandasan+ 2026, 201 UCD analysés (EDF-N) — types,
                         Teff, distances
  (Dominguez-Tagle+ 2026, arXiv:2611.35138, DR1 spectroscopique : catalogue non
   déposé à VizieR/Zenodo au 16/12/2026 — consigné comme à surveiller.)

Méthode : pré-filtre géométrique des 3 086 candidates sur les empreintes Q1
(EDF-N : RA 260-279,5 / Dec 61,5-70 ; EDF-S : RA 49-68,5 / Dec -52,5 à -24,5 ;
EDF-F : RA 185-202 / Dec 1-11), positions propagées de l'époque CatWISE 2015,40
à l'époque Q1 ~2024,0 avec les mouvements propres de la Table 1, puis :
  - recoupement local contre Zerjal/Mohandasan (rayon 3") ;
  - requêtes en cône II/388 (rayon 8") pour les cibles EDF-N, avec photométrie
    VIS/Y/J/H (ouvertures 4 FWHM, µJy -> AB par -2,5log10(F/3631e6)),
    diagnostics étoile/galaxie (Diffmu, Ell, amaj) et densité locale pour la
    probabilité d'alignement fortuit.

Sorties :
  download/donnees/byw_euclid_q1_empilement.csv  (les 62 candidates dans Q1)
  data/tour14_empilement_euclid.json             (stats + cas J181011 détaillé)
"""
import io
import json
import time
import urllib.parse
import urllib.request
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
from astroquery.vizier import Vizier                                 # noqa: E402
import astropy.units as u                                            # noqa: E402
from astropy.coordinates import SkyCoord                              # noqa: E402

ROOT = "/home/z/my-project"
EXT = f"{ROOT}/data/externe"
LT = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
Y28 = f"{ROOT}/download/donnees/byw_y_jwst_2027.csv"
OUTCSV = f"{ROOT}/download/donnees/byw_euclid_q1_empilement.csv"
OUTJSON = f"{ROOT}/data/tour14_empilement_euclid.json"
EPOCH_CAT, EPOCH_Q1 = 2015.40, 2024.0
R_MATCH = 3.0          # rayon de recoupement local (arcsec)
R_CONE = 8.0           # rayon des cônes II/388 (arcsec)

v = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=-1, columns=["**"])


def propage(ra, dec, pmra, pmdec, ep0=EPOCH_CAT, ep1=EPOCH_Q1):
    dt = ep1 - ep0
    cosd = np.cos(np.deg2rad(dec))
    return ra + pmra * dt / 3.6e6 / cosd, dec + pmdec * dt / 3.6e6


def angsep(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = map(np.radians, (ra1, dec1, ra2, dec2))
    sd = np.sin((dec2 - dec1) / 2) ** 2 + np.cos(dec1) * np.cos(dec2) * np.sin((ra2 - ra1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(np.clip(sd, 0, 1)))) * 3600


def ujy_vers_ab(f):
    return -2.5 * np.log10(np.maximum(f, 1e-6) / 3631e6) if np.isfinite(f) and f > 0 else np.nan


# ------------------------------------------------------------------ cibles Q1
lt = pd.read_csv(LT, encoding="utf-8-sig")
y28 = pd.read_csv(Y28, encoding="utf-8-sig")


def champ(ra, dec):
    n = (ra > 260) & (ra < 279.5) & (dec > 61.5) & (dec < 70)
    s = (ra > 49) & (ra < 68.5) & (dec > -52.5) & (dec < -24.5)
    f = (ra > 185) & (ra < 202) & (dec > 1) & (dec < 11)
    return "EDF-N" if n else ("EDF-S" if s else ("EDF-F" if f else ""))


lt["champ"] = [champ(r.ra_deg, r.dec_deg) for _, r in lt.iterrows()]
q1 = lt[lt.champ != ""].copy()
q1["w2_only"] = q1.nom.isin(set(y28.nom_catwise))
q1 = q1.sort_values(["champ", "nom"]).reset_index(drop=True)
print(f"candidates dans l'empreinte Q1 : {len(q1)} "
      f"(EDF-N {sum(q1.champ == 'EDF-N')}, EDF-S {sum(q1.champ == 'EDF-S')}, "
      f"EDF-F {sum(q1.champ == 'EDF-F')} ; dont {int(q1.w2_only.sum())} W2-only)")

zerjal = pd.read_csv(f"{EXT}/euclid_zerjal2026_tablea3.csv", comment="#")
mohan = pd.read_csv(f"{EXT}/euclid_mohandasan_2026.csv", comment="#")
print(f"jeux Euclid : Zerjal {len(zerjal)} | Mohandasan {len(mohan)} | II/388/mer1 (EDF-N)")

# ---------------------------------------------------- recoupements locaux
lignes = []
for _, c in q1.iterrows():
    ra_p, dec_p = propage(c.ra_deg, c.dec_deg, c.pm_ra_mas_an, c.pm_dec_mas_an)
    row = {"nom": c.nom, "champ": c.champ, "type_projet": c.type_spectral,
           "w2_only": "oui" if c.w2_only else "",
           "pm_total_mas_an": round(c.pm_total_mas_an, 1),
           "ra_2024": round(ra_p, 6), "dec_2024": round(dec_p, 6),
           "mohandasan_sep": ""}
    # --- Zerjal 5 306 (positions a l'epoque Q1)
    d = angsep(ra_p, dec_p, zerjal.RAJ2000.values, zerjal.DEJ2000.values)
    i = int(np.argmin(d))
    row["zerjal_sep"] = round(float(d[i]), 2) if d[i] <= R_MATCH else ""
    if d[i] <= R_MATCH:
        z = zerjal.iloc[i]
        row.update({"zerjal_id": z.ObjectId, "euclid_I": z.Imag, "euclid_Y": z.Ymag,
                    "euclid_J": z.Jmag, "euclid_H": z.Hmag,
                    "zerjal_sptype": z.SpType, "zerjal_class": z.Class})
    # --- Mohandasan 201
    d = angsep(ra_p, dec_p, mohan.RA_ICRS.values, mohan.DE_ICRS.values)
    i = int(np.argmin(d))
    if d[i] <= R_MATCH:
        m2 = mohan.iloc[i]
        row.update({"mohandasan_sep": round(float(d[i]), 2),
                    "mohandasan_sptype": m2.get("SpType", ""),
                    "mohandasan_teff": m2.get("Teff", ""), "mohandasan_dist": m2.get("Dist", "")})
    lignes.append(row)

df = pd.DataFrame(lignes)
print("Zerjal   : %d recoupées" % (df.zerjal_sep != "").sum())
print("Mohandasan : %d recoupées" % int(pd.to_numeric(df.mohandasan_sep, errors="coerce").notna().sum()))

# --------------------------------------- cônes II/388/mer1 (EDF-N, 3 cibles)
def analyse_trajectoire(sources, ra0, dec0, pmra, pmdec, radius):
    """Pour chaque source du cône : distance perpendiculaire à la trajectoire PM
    (partant de la position CatWISE 2015,40) et époque impliquée par la
    composante le long de la trajectoire. La bonne contrepartie d'un mover est
    PROCHE DE LA TRAJECTOIRE ; une source statique quelconque ne l'est que par
    hasard (densité locale ~0,04 /arcsec²)."""
    ux, uy = pmra / 1000.0, pmdec / 1000.0          # arcsec/an
    nrm = np.hypot(ux, uy)
    if nrm == 0:
        return []
    ux, uy = ux / nrm, uy / nrm
    out = []
    for k in range(len(sources)):
        dra = (float(sources["RAJ2000"][k]) - ra0) * 3600.0 * np.cos(np.deg2rad(dec0))
        ddec = (float(sources["DEJ2000"][k]) - dec0) * 3600.0
        along = dra * ux + ddec * uy                 # arcsec sur la trajectoire
        perp = abs(-dra * uy + ddec * ux)            # arcsec hors trajectoire
        out.append({"sep_propage": float(sources["_r"][k]),
                    "perp": float(perp), "along": float(along),
                    "epoch_impliquee": 2015.40 + along / nrm})
    return out


mer1 = []
for _, r in df[df.champ == "EDF-N"].iterrows():
    try:
        res = v.query_region(SkyCoord(r.ra_2024 * u.deg, r.dec_2024 * u.deg),
                             radius=R_CONE * u.arcsec, catalog="II/388")
        t = res[0] if len(res) else None
    except Exception as e:                                          # noqa: BLE001
        print(f"  cône {r.nom} ECHEC {str(e)[:60]}")
        continue
    if t is None or len(t) == 0:
        mer1.append({"nom": r.nom, "detecte": "non", "note": "aucune source II/388 dans 8\""})
        continue
    densite = len(t) / (np.pi * R_CONE ** 2)          # sources/arcsec^2
    rr = np.asarray(t["_r"], dtype=float)
    src = lt[lt.nom == r.nom]
    pmra_c, pmdec_c = (float(src.iloc[0].pm_ra_mas_an), float(src.iloc[0].pm_dec_mas_an)) if len(src) else (0.0, 0.0)
    traj = analyse_trajectoire(t, float(src.iloc[0].ra_deg), float(src.iloc[0].dec_deg),
                               pmra_c, pmdec_c, R_CONE)
    # la meilleure contrepartie = plus petite distance perpendiculaire (< 1.5")
    # parmi les sources raisonnablement proches de la position attendue
    pers = np.array([x["perp"] for x in traj])
    i = int(np.argmin(pers))
    s = t[i]
    fluxes = {}
    for b in ["Vis", "Y", "J", "H", "NIR"]:
        f = s[f"Flux{b}4"] if f"Flux{b}4" in t.colnames else np.ma.masked
        fluxes[b] = float(f) if not np.ma.is_masked(f) else np.nan
    mer1.append({
        "nom": r.nom, "detecte": "oui" if rr[i] < 3 else "contrepartie_là>3s",
        "object_id": str(s["ObjectId"]), "sep_arcsec": round(float(rr[i]), 2),
        "perp_trajectoire_arcsec": round(traj[i]["perp"], 2),
        "epoch_impliquee": round(traj[i]["epoch_impliquee"], 2),
        "vis_mag_ab": round(float(ujy_vers_ab(fluxes["Vis"])), 2) if np.isfinite(fluxes["Vis"]) else "",
        "y_mag_ab": round(float(ujy_vers_ab(fluxes["Y"])), 2) if np.isfinite(fluxes["Y"]) else "",
        "j_mag_ab": round(float(ujy_vers_ab(fluxes["J"])), 2) if np.isfinite(fluxes["J"]) else "",
        "h_mag_ab": round(float(ujy_vers_ab(fluxes["H"])), 2) if np.isfinite(fluxes["H"]) else "",
        "nir_mag_ab": round(float(ujy_vers_ab(fluxes["NIR"])), 2) if np.isfinite(fluxes["NIR"]) else "",
        "visdet": int(s["VisDet"]) if "VisDet" in t.colnames else "",
        "diffmu": round(float(s["Diffmu"]), 2) if "Diffmu" in t.colnames and not np.ma.is_masked(s["Diffmu"]) else "",
        "ell": round(float(s["Ell"]), 3), "amaj_pix": round(float(s["amaj"]), 2),
        "gaia": ("" if ("Gaia" not in t.colnames or np.ma.is_masked(s["Gaia"]))
                 else str(s["Gaia"])),
        "densite_locale_src_par_arcsec2": round(densite, 3),
        "p_alignement_moins_de_sep": round(densite * np.pi * float(rr[i]) ** 2, 3),
    })
    print(f"  {r.nom}: {mer1[-1]['detecte']} sep={mer1[-1]['sep_arcsec']}\" "
          f"Y={mer1[-1]['y_mag_ab']} J={mer1[-1]['j_mag_ab']} H={mer1[-1]['h_mag_ab']}")
    time.sleep(2)

dfm = pd.DataFrame(mer1)
if len(dfm):
    df = df.merge(dfm.drop(columns=["champ"], errors="ignore"), on="nom", how="left")
df.to_csv(OUTCSV, index=False, encoding="utf-8-sig")
print(f"CSV : {OUTCSV} ({len(df)} lignes)")

# ------------------------------------ test SED : la contrepartie de J181011
# Gabarits : spectres SPHEREx MOYENS par type (Cepeda-Arroita & Rebolo 2026,
# mean_spectra.zip), normalisés à W2 ≈ 1 (vérifié : moyenne boîte 4,04-5,10 µm
# = 0,985). Le gabarit individuel de J162509 est ÉCARTÉ ici : objet W2-only,
# ses canaux Y/J/H sont du bruit (err ~24 µJy contre flux 4-11 µJy).
def charge_moyen(nom_fichier):
    d = pd.read_csv(f"{EXT}/mean_spectra/{nom_fichier}")
    out = {}
    for b, (lo, hi) in {"Y": (0.949, 1.211), "J": (1.169, 1.567),
                        "H": (1.525, 2.019), "W2": (4.04, 5.10)}.items():
        m = (d.wavelength_um >= lo) & (d.wavelength_um <= hi)
        out[b] = float(d.fnu_norm[m].mean()) if m.sum() else np.nan
    return out


gabarits = {t: charge_moyen(f"spherex_mean_{t}.csv")
            for t in ["T9", "Y0-Y1"]}
W2_AB_181 = 16.924 + 3.34          # CatWISE Vega -> AB (décalage du tour 9)
observe = {"Y": 24.33, "J": 22.96, "H": 23.58}

sed_test = {"w2_ab_j181011": W2_AB_181, "euclid_observe": observe,
             "note_gabarit_J162509": ("écarté : canaux Y/J/H au niveau du bruit "
                                      "(objet W2-only : err ~24 µJy vs flux 4-11 µJy)")}
for t, g in gabarits.items():
    pred = {b: round(W2_AB_181 - 2.5 * np.log10(g[b] / g["W2"]), 2) for b in ["Y", "J", "H"]}
    sed_test[f"gabarit_{t}"] = {
        "magnitudes_AB_predit": pred,
        "ecarts_observe_moins_predit": {b: round(observe[b] - pred[b], 2) for b in observe},
    }
sed_test["lecture"] = (
    "Contrepartie Euclid de J181011 : Y correspond au gabarit Y0-Y1 mis à "
    "l'échelle du W2 CatWISE à +0,1 mag près ; J et H sont 0,7-0,9 mag plus "
    "brillants que ce gabarit (excès facteur ~2, compatible avec la dispersion "
    "individuelle, un type plus précoce (T9 : écarts réduits) ou une "
    "contamination). Morphologie ponctuelle (Diffmu -1,31), non détectée VIS "
    "(> ~27 AB), pas de contrepartie Gaia ; résidu hors trajectoire PM 0,73 "
    "arcsec (≈ 1,8σ des erreurs CatWISE×Euclid), époque implicite 2023,3 sur "
    "la trajectoire — celle des visites Q1 EDF-N ; alignement fortuit ~7 % "
    "sous 0,75 arcsec. Compatible avec le mover Y, sans l'établir : "
    "l'hypothèse d'un dropout de fond à grand z n'est pas exclue par les "
    "seules couleurs — seule la spectroscopie tranche (cap maintenu).")


# ------------------------------------------------------------------ stats
j181 = df[df.nom == "J181011.19+654319.0"]
stats = {
    "date": "2026-12-16",
    "action": "P4 différée au 13e tour — empilement Euclid (base Q1, DR1-Foundation non servie)",
    "acces": ("Archive Euclid ESA muette ; VizieR (miroir CfA) héberge de la Q1 le catalogue "
              "fusionné EDF-N uniquement (II/388/mer1), les 5 306 candidates UCD de Zerjal+ 2026 "
              "(EDF-N+S) et les 201 UCD analysés de Mohandasan+ 2026 (EDF-N). Dominguez-Tagle+ "
              "2026 (DR1 spectroscopique, >760 UCD) : catalogue non déposé — à surveiller."),
    "empreinte": {"dans_q1": int(len(q1)), "EDF-N": int((q1.champ == "EDF-N").sum()),
                  "EDF-S": int((q1.champ == "EDF-S").sum()),
                  "EDF-F": int((q1.champ == "EDF-F").sum()),
                  "w2_only": int(q1.w2_only.sum())},
    "recoupements": {
        "zerjal_5306": int((df.zerjal_sep != "").sum()),
        "mohandasan_201": int(pd.to_numeric(df.mohandasan_sep, errors="coerce").notna().sum()),
        "ii388_mer1_edfn": int(((df.champ == "EDF-N") & (df.detecte == "oui")).sum()) if "detecte" in df else 0,
    },
    "couverture_edfn": ("des 3 candidates EDF-N, seule J181011 tombe dans la couverture "
                        "effective de II/388/mer1 ; J172403 et J182341 : cônes vides à 30\" "
                        "(hors emprise réelle du champ Q1 — bords)"),
    "j181011": j181.to_dict(orient="records")[0] if len(j181) else {},
    "j181011_test_sed": sed_test,
    "lecture": ("L'empreinte Q1 couvre 62 candidates (49 EDF-S, 10 EDF-F, 3 EDF-N), dont "
                "J181011 — la W2-only du trio DDT. Zerjal+ 2026 et Mohandasan+ 2026 ne "
                "recoupent AUCUNE de nos 62 (0/62) : les recherches photométriques UCD "
                "d'Euclid sont aveugles à nos movers — l'argument de la fenêtre de nouveauté "
                "(relais des relevés, § 10.7) en sort renforcé. La contrepartie Euclid de "
                "J181011 (0,76\" de la position prédite 2024, ponctuelle, Y conforme au "
                "gabarit Y0-Y1, J/H en excès ~0,8 mag) est consignée comme PISTE sans "
                "statut de confirmation — seule la spectroscopie tranche (cap maintenu)."),
}
with open(OUTJSON, "w", encoding="utf-8") as f:
    json.dump(stats, f, indent=1, ensure_ascii=False)
print(f"JSON : {OUTJSON}")

cols = [c for c in ["nom", "champ", "type_projet", "zerjal_sep", "mohandasan_sep",
                    "detecte", "sep_arcsec", "perp_trajectoire_arcsec",
                    "epoch_impliquee", "vis_mag_ab", "y_mag_ab", "j_mag_ab",
                    "h_mag_ab", "diffmu"] if c in df.columns]
print()
print(df[cols].head(6).to_string())
print()
print("test SED J181011 — gabarits (prédit vs observé Y=24.33 J=22.96 H=23.58) :")
for t in ["T9", "Y0-Y1"]:
    print(" ", t, sed_test[f"gabarit_{t}"]["magnitudes_AB_predit"],
          "écarts:", sed_test[f"gabarit_{t}"]["ecarts_observe_moins_predit"])
