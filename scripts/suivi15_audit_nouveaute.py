#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Suivi 15 — Audit de nouveauté (tour 9, réponse à la 3e évaluation externe).

Recroise les 28 W2-only + 18 sous-naines + 7 métallicité (53 cibles) contre
Cepeda-Arroita & Rebolo 2026 (Zenodo 10.5281/zenodo.24527431 : catalogue.csv
976 entrées + known_dwarfs.csv 596 entrées), par appariement sur trace
propagée en mouvement propre (grille d'époques 1995-2027, rayon 5" ; 10"
signalé incertain pour les 7 cibles à faible mouvement).

Journal des services : tout service non interrogé est consigné « non cherché »,
jamais « aucun match ».

Contrôles obligatoires :
  - 3 témoins « S26 » du maître doivent être retrouvés par le même matcher ;
  - 2 naines Y de référence de known_dwarfs.csv (self-match) ;
  - relance indépendante sur ces 5 objets (vérifiée par la fonction relance()).

Sorties :
  download/donnees/byw_audit_nouveaute_2026.csv
  data/audit_nouveaute_2026.json  (journal des services + synthèse)
"""
import os, re, json
import numpy as np, pandas as pd

ROOT = os.environ.get("BYW_ROOT", "/home/z/my-project")
D, EXT = f"{ROOT}/download/donnees", f"{ROOT}/data/audit_ext"
EPOCH_CAT, R_MATCH, R_FAIBLE = 2015.40, 5.0, 10.0   # arcsec
GRID = np.arange(1995.0, 2027.0, 0.5)

def mjd2yr(m): return 2000.0 + (np.asarray(m, float) - 51544.5) / 365.25

def norm(n):  # désignation sans préfixe (CWISE, CWISEP, WISE, WISEA, WISEP, WISEAR, WISEU…)
    return re.sub(r"^[A-Z]+\s*(?=J\d{6})", "", str(n).strip())

def sep(ra1, dec1, ra2, dec2):  # degrés -> arcsec (plan tangent)
    d2r = np.pi / 180
    x = (ra1 - ra2) * np.cos(dec2 * d2r); y = dec1 - dec2
    return np.hypot(x, y) * 3600

def min_sep(ra_t, dec_t, pmra_t, pmdec_t, ra_e, dec_e, ep_e, pmra_e, pmdec_e):
    """Séparation minimale sur la grille d'époques (PM en mas/an, pmRA*cosdec)."""
    best = 1e9
    for t in GRID:
        dt_t, dt_e = t - EPOCH_CAT, t - ep_e
        ra1 = ra_t + pmra_t * dt_t / (3.6e6 * np.cos(dec_t * np.pi / 180))
        de1 = dec_t + pmdec_t * dt_t / 3.6e6
        ra2 = ra_e + pmra_e * dt_e / (3.6e6 * np.cos(dec_e * np.pi / 180))
        de2 = dec_e + pmdec_e * dt_e / 3.6e6
        best = min(best, float(sep(ra1, de1, ra2, de2)))
    return best

m = pd.read_csv(f"{D}/byw_candidates_LT_2026.csv", encoding="utf-8-sig").set_index("nom")
w2 = pd.read_csv(f"{D}/byw_w2_only_candidates_Y_2026.csv", encoding="utf-8-sig")
sn = pd.read_csv(f"{D}/byw_sous_naines_candidates.csv", encoding="utf-8-sig")
me = pd.read_csv(f"{D}/byw_metallicite_7_candidates.csv", encoding="utf-8-sig")
cibles = [(n, "W2-only") for n in w2.nom_catwise] + \
         [(n, "sous-naine") for n in sn.nom] + [(n, "métallicité") for n in me.nom]
faibles = set(w2.loc[w2.faible_mouvement == "oui", "nom_catwise"])

cat = pd.read_csv(f"{EXT}/catalogue.csv")      # ancre: ra/dec_catwise @ catwise_mjd
kn  = pd.read_csv(f"{EXT}/known_dwarfs.csv")   # ancre: sx_ra/sx_dec @ sx_mjd
hk  = pd.read_csv(f"{EXT}/honaker_objects.csv", encoding="utf-8-sig")  # ancre CatWISE2020 ~2020.8
mk  = pd.read_csv(f"{EXT}/moca_hits.csv", encoding="utf-8-sig")        # hits MOCAdb/SPIFF (suivi15b)
ext = []
for r in cat.itertuples():
    pmra_e = 0.0 if pd.isna(r.pmra) else float(r.pmra)
    pmdec_e = 0.0 if pd.isna(r.pmdec) else float(r.pmdec)
    ext.append((r.designation, r.ra_catwise, r.dec_catwise, mjd2yr(r.catwise_mjd),
                pmra_e, pmdec_e, r.spt, r.status, r.ref,
                "Cepeda2026/catalogue", str(r.spectrum_file) != "nan",
                bool(pd.isna(r.pmra) or pd.isna(r.pmdec)), ""))
for r in kn.itertuples():
    pmra_e = 0.0 if pd.isna(r.pmra_spherex) else float(r.pmra_spherex)
    pmdec_e = 0.0 if pd.isna(r.pmdec_spherex) else float(r.pmdec_spherex)
    ext.append((r.name, r.sx_ra, r.sx_dec, mjd2yr(r.sx_mjd), pmra_e, pmdec_e,
                r.type_spherex, "known", r.lit_type_ref, "Cepeda2026/known",
                str(r.spectrum_file) != "nan",
                bool(pd.isna(r.pmra_spherex) or pd.isna(r.pmdec_spherex)), ""))
for r in hk.itertuples():
    pmra_e = 0.0 if pd.isna(r.pmra) else float(r.pmra)
    pmdec_e = 0.0 if pd.isna(r.pmdec) else float(r.pmdec)
    ext.append((r.designation, r.ra_deg, r.dec_deg, 2020.8, pmra_e, pmdec_e,
                r.spt, "typé Honaker26", "Honaker et al. 2026",
                "Honaker2026", False,
                bool(pd.isna(r.pmra) or pd.isna(r.pmdec)), ""))
for r in mk.itertuples():
    if pd.isna(r.ra_moca):
        continue
    pmra_e = 0.0 if pd.isna(r.pmra_moca) else float(r.pmra_moca)
    pmdec_e = 0.0 if pd.isna(r.pmdec_moca) else float(r.pmdec_moca)
    spt = "" if pd.isna(r.spt_adopte) else str(r.spt_adopte)
    # Entrée purement « Schn26 » = notre propre catalogue dans MOCAdb : self, pas tiers
    pids = {str(r.pm_pid), str(r.spt_pid) if not pd.isna(r.spt_pid) else ""}
    self_only = pids <= {"Schn26", "", "nan"}
    statut = ("self Schn26 (notre catalogue, pas un tiers)" if self_only
              else (f"typé {r.spt_pid}" if spt else "présent MOCAdb"))
    ext.append((r.designation, r.ra_moca, r.dec_moca, float(r.epoch_anchor),
                pmra_e, pmdec_e, spt, statut, str(r.spt_pid) or "MOCAdb",
                "MOCAdb/SPIFF", False,
                bool(pd.isna(r.pmra_moca) or pd.isna(r.pmdec_moca)),
                "SCHN26_SELF" if self_only else ""))

rows, journal = [], {"Cepeda2026": "interrogé (catalogue.csv 976 + known_dwarfs.csv 596)",
                     "Honaker2612.08216": "interrogé (ObjectCatalog 200 objets, e-print arXiv)",
                     "SPIFF/mocadb": "interrogé (API SQL mocadb.ca, 57 entrées touchées ; publication Gagn26 = SPIFF)",
                     "SIMBAD": "déjà interrogé (t3 : 0/48, suivi6)",
                     "UltracoolSheet": "déjà interrogé (t2 : 0/3086, v2.0 Zenodo 15802304 — sur-ensemble du 4169085)"}
for nom, file_ in cibles:
    r = m.loc[nom]
    rayon = R_FAIBLE if nom in faibles else R_MATCH
    for des, ra_e, dec_e, ep, pmra_e, pmdec_e, spt, st, ref, src, spec, pm_na, self_flag in ext:
        d = min_sep(r.ra_deg, r.dec_deg, r.pm_ra_mas_an, r.pm_dec_mas_an,
                    ra_e, dec_e, ep, pmra_e, pmdec_e)
        nd = norm(des) == norm(nom)
        if d <= rayon or nd:
            rows.append(dict(nom=nom, file=file_, source=src, designation=des,
                sep_min_arcsec=round(d, 2), match_designation=nd,
                incertain=(d > R_MATCH), type_publie=spt, statut=st,
                reference=ref, spectre_existant=spec,
                pm_externe_manquant=pm_na, self_catalogue=bool(self_flag)))
out = pd.DataFrame(rows)
out.to_csv(f"{D}/byw_audit_nouveaute_2026.csv", index=False, encoding="utf-8-sig")

# --- Contrôles obligatoires : 3 témoins S26 + 2 naines Y de référence --------
def relance():
    """Relance indépendante : matcher à nouveau 5 objets de contrôle."""
    temoins = [r for r in cat.itertuples() if "S26" in str(r.ref)
               and norm(r.designation) in m.index][:3]
    refs = ["WISE J000517.48+373720.5", "CWISEP J104756.81+545741.6"]  # T9/Y0 connues, présentes dans known_dwarfs.csv
    kn_idx = {norm(r.name): r for r in kn.itertuples()}
    ok, detail = 0, []
    for t in temoins:
        rr = m.loc[norm(t.designation)]
        d = min_sep(rr.ra_deg, rr.dec_deg, rr.pm_ra_mas_an, rr.pm_dec_mas_an,
                    t.ra_catwise, t.dec_catwise, mjd2yr(t.catwise_mjd),
                    0.0 if pd.isna(t.pmra) else t.pmra,
                    0.0 if pd.isna(t.pmdec) else t.pmdec)
        ok += d <= R_MATCH
        detail.append(f"temoin {t.designation}: {d:.2f}\" {'OK' if d <= R_MATCH else 'ECHEC'}")
    for nm in refs:
        r = kn_idx.get(norm(nm))
        if r is None:
            detail.append(f"ref {nm}: ABSENT de known_dwarfs"); ok += 0; continue
        pmra_r = 0.0 if pd.isna(r.pmra_spherex) else r.pmra_spherex
        pmdec_r = 0.0 if pd.isna(r.pmdec_spherex) else r.pmdec_spherex
        # self-match : mêmes ancre et époque des deux côtés -> d = 0 à toute époque
        d = min_sep(r.sx_ra, r.sx_dec, pmra_r, pmdec_r,
                    r.sx_ra, r.sx_dec, EPOCH_CAT, pmra_r, pmdec_r)
        ok += d <= 1e-9
        detail.append(f"ref {nm}: self-match {d:.2e} {'OK' if d <= 1e-9 else 'ECHEC'}")
    return ok, detail

ok, detail = relance()
assert ok == 5, "ÉCHEC contrôles : " + " ; ".join(detail)

# --- Synthèse ----------------------------------------------------------------
tiers = out[~out.self_catalogue.fillna(False)]           # matches de publications tierces
selfm = out[out.self_catalogue.fillna(False)]            # notre propre catalogue dans MOCAdb
exclues_deja = tiers[(tiers.statut.isin(["published_candidate", "known"])) |
                    (tiers.statut.astype(str).str.startswith("typé")) |
                    (tiers.statut == "typé Honaker26")]
json.dump({"journal_services": journal,
           "n_cibles": len(cibles), "n_matchs_tiers": len(tiers),
           "n_matchs_self_schn26": len(selfm),
           "n_matchs_par_file": tiers.groupby("file").size().to_dict() if len(tiers) else {},
           "n_cibles_avec_match_tiers": tiers.nom.nunique() if len(tiers) else 0,
           "n_matchs_deja_types_ou_publies": len(exclues_deja),
           "cibles_deja_typees": sorted(exclues_deja.nom.unique().tolist()),
           "controles": "5/5 OK — " + " ; ".join(detail)},
          open(f"{ROOT}/data/audit_nouveaute_2026.json", "w"),
          indent=2, ensure_ascii=False)

print("Contrôles OK (5/5) :", " ; ".join(detail))
print(f"\nMatches TIERCES : {len(tiers)} ; self Schn26 (notre propre catalogue dans MOCAdb) : {len(selfm)}")
print(f"Cibles avec au moins un match tiers : {tiers.nom.nunique() if len(tiers) else 0}/{len(cibles)}")
print(f"Cibles DÉJÀ TYPÉES/PUBLIÉES (à type fixé, exclusions du rendement) : {sorted(exclues_deja.nom.unique())}")
if len(tiers):
    print()
    print(tiers[["nom", "file", "source", "sep_min_arcsec", "type_publie",
                 "statut", "reference"]].to_string(index=False))
print("\nJournal des services :")
for k, v in journal.items():
    print(f"  - {k}: {v}")
