#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Suivi 15b — Requêtes MOCAdb/SPIFF (tour 9, audit de nouveauté).

Pour chacune des 53 cibles (28 W2-only + 18 sous-naines + 7 métallicité) :
boîte de ±0.02 deg autour de la position 2015.40 du maître sur
moca_objects (API SQL https://mocadb.ca/api/query), puis récupération des
PM adoptés (data_proper_motions, adopted=1) et types spectraux adoptés
(data_spectral_types, adopted=1) des objets trouvés.

MOCAdb intègre le SPIFF (Gagné et al. 2026, arXiv:2604.22012, moca_pid
« Gagn26 ») et le recensement Cepeda-Arroita & Rebolo 2026 (« Cepe26 »).

Sortie : data/audit_ext/moca_hits.csv (une ligne par objet MOCAdb touché,
avec PM/type adoptés). Les échecs de requête sont tracés, jamais silencieux.
"""
import json, time, urllib.request, urllib.parse
import pandas as pd

ROOT = "/home/z/my-project"
D = f"{ROOT}/download/donnees"
OUT = f"{ROOT}/data/audit_ext/moca_hits.csv"

API = "https://mocadb.ca/api/query"

def sql(query, limit=200):
    data = urllib.parse.urlencode({"query": query, "offset": 0,
                                   "limit": limit}).encode()
    req = urllib.request.Request(API, data=data)
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.load(r)

# époque d'ancrage estimée selon la source des positions moca_objects
def epoch_of(origin):
    o = str(origin or "")
    if "CatWISE" in o: return 2020.75
    if "GaiaDR2" in o or "Gaia DR2" in o: return 2016.0
    if "GaiaDR3" in o or "Gaia DR3" in o: return 2016.0
    if "2MASS" in o: return 2000.0
    if "AllWISE" in o or "WISE" in o: return 2010.0
    if "PS1" in o or "Pan" in o: return 2012.5
    if "UKIDSS" in o or "UHS" in o or "VHS" in o: return 2010.0
    return 2015.4

m = pd.read_csv(f"{D}/byw_candidates_LT_2026.csv", encoding="utf-8-sig").set_index("nom")
w2 = pd.read_csv(f"{D}/byw_w2_only_candidates_Y_2026.csv", encoding="utf-8-sig")
sn = pd.read_csv(f"{D}/byw_sous_naines_candidates.csv", encoding="utf-8-sig")
me = pd.read_csv(f"{D}/byw_metallicite_7_candidates.csv", encoding="utf-8-sig")
cibles = [("W2-only", n) for n in w2.nom_catwise] + \
         [("sous-naine", n) for n in sn.nom] + [("métallicité", n) for n in me.nom]

hits, echecs = [], []
for i, (file_, nom) in enumerate(cibles):
    r = m.loc[nom]
    dra = 0.02
    box = (f"SELECT o.moca_oid, o.designation, o.ra, o.dec, o.radec_origin "
           f"FROM moca_objects o WHERE o.ra BETWEEN {r.ra_deg - dra:.6f} AND "
           f"{r.ra_deg + dra:.6f} AND o.dec BETWEEN {r.dec_deg - dra:.6f} AND "
           f"{r.dec_deg + dra:.6f}")
    try:
        objs = sql(box)
    except Exception as e:
        echecs.append({"nom": nom, "etape": "boîte", "erreur": str(e)[:200]})
        time.sleep(2); continue
    if not isinstance(objs, list):
        echecs.append({"nom": nom, "etape": "boîte", "erreur": "réponse inattendue"})
        objs = []
    for o in objs[:50]:
        oid = o["moca_oid"]
        try:
            pm = sql(f"SELECT pmra_masyr, pmdec_masyr, epoch, moca_pid, "
                     f"mission_name FROM data_proper_motions WHERE moca_oid={oid} "
                     f"AND adopted=1", limit=5)
            pm = pm if isinstance(pm, list) else []
        except Exception as e:
            pm = []; echecs.append({"nom": nom, "etape": f"PM oid {oid}",
                                    "erreur": str(e)[:200]})
        try:
            spt = sql(f"SELECT spectral_type, moca_pid, photometric_estimate, "
                      f"subdwarf_like FROM data_spectral_types WHERE "
                      f"moca_oid={oid} AND adopted=1", limit=5)
            spt = spt if isinstance(spt, list) else []
        except Exception as e:
            spt = []; echecs.append({"nom": nom, "etape": f"spt oid {oid}",
                                      "erreur": str(e)[:200]})
        ep_pm = pm[0].get("epoch") if pm else None
        hits.append(dict(
            nom=nom, file=file_,
            moca_oid=oid, designation=o["designation"],
            ra_moca=o["ra"], dec_moca=o["dec"],
            radec_origin=o.get("radec_origin"),
            epoch_anchor=ep_pm if ep_pm else epoch_of(o.get("radec_origin")),
            pmra_moca=(pm[0].get("pmra_masyr") if pm else None),
            pmdec_moca=(pm[0].get("pmdec_masyr") if pm else None),
            pm_pid=(pm[0].get("moca_pid") if pm else None),
            spt_adopte=(spt[0].get("spectral_type") if spt else None),
            spt_pid=(spt[0].get("moca_pid") if spt else None),
            photometrique=(spt[0].get("photometric_estimate") if spt else None),
            subdwarf_like=(spt[0].get("subdwarf_like") if spt else None)))
    time.sleep(1.0)
    if (i + 1) % 10 == 0:
        print(f"  {i+1}/{len(cibles)} cibles traitées, {len(hits)} entrées…")

df = pd.DataFrame(hits)
df.to_csv(OUT, index=False, encoding="utf-8-sig")
print(f"\n{len(df)} entrées MOCAdb touchées -> {OUT}")
if echecs:
    json.dump(echecs, open(f"{ROOT}/data/audit_ext/moca_echecs.json", "w"),
              indent=2, ensure_ascii=False)
    print(f"{len(echecs)} échecs tracés -> data/audit_ext/moca_echecs.json")
print(df.head(10).to_string(index=False) if len(df) else "(aucune entrée)")
