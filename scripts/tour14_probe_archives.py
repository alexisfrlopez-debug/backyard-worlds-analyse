#!/usr/bin/env python3
"""Tour 14 — Sonde d'accès aux archives pour les empilements « science gratuite ».

Action différée du 13e tour (suggestion P4 de la 4e evaluation) : avant de
recouper nos cibles dans SPHEREx DR1, NEOWISE et Euclid DR1, il faut savoir
quelles portes repondent depuis l'environnement d'analyse. Le rapport (§ 10.4)
documente deja qu'IRSA et le TAP VizieR de CDS restent muets ; Gaia ESA et le
miroir VizieR de CfA-Harvard repondent. Ce script verifie, le 16/12/2026 :

  1. IRSA TAP (porte d'entree officielle de SPHEREx DR1 et de NEOWISE)
  2. miroir VizieR CfA : catalogues SPHEREx, Euclid (Q1 + DR1-Foundation),
     ultrafroides (Cepeda, SUDA, Rustamkulov, Dominguez-Tagle)
  3. archive Euclid ESA (euclid.esac.esa.int, TAP)
  4. unwise.me — coadds epochaux WISE/NEOWISE (empilement d'images possible)
  5. API Zenodo — jeux de donnees derives SPHEREx DR1 / Euclid DR1
  6. archive MAST (micro-lentille : SPHEREx y est-il aussi ?)

Sortie : data/tour14_probe_archives.json + impressions console.
"""
import json
import time
import urllib.parse
import urllib.request

import warnings
warnings.filterwarnings("ignore")

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/data/tour14_probe_archives.json"
RESULTS = {"date": "2026-12-16", "but": "acces aux donnees des 3 empilements"}


def fetch(url, data=None, timeout=45, headers=None):
    """GET/POST simple -> (status, texte tronque)."""
    h = {"User-Agent": "byw-analyse/14 (mailto:alexis.fr.lopez@gmail.com)"}
    if headers:
        h.update(headers)
    try:
        req = urllib.request.Request(url, data=data, headers=h,
                                     method="POST" if data else "GET")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.getcode(), r.read()
    except urllib.error.HTTPError as e:
        return e.code, getattr(e, "read", lambda: b"")()
    except Exception as e:                        # noqa: BLE001
        return 0, str(e).encode()


def tap_sync(base, adql, timeout=60):
    """Requete ADQL synchrone -> (status, texte CSV/votable)."""
    data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL",
                                    "FORMAT": "csv", "QUERY": adql}).encode()
    return fetch(base, data=data, timeout=timeout)


# ------------------------------------------------------------------ 1. IRSA
st, body = tap_sync("https://irsa.ipac.caltech.edu/TAP/sync",
                    "SELECT TOP 3 table_name FROM TAP_SCHEMA.tables "
                    "WHERE table_name LIKE '%spherex%'", timeout=60)
RESULTS["irsa_tap"] = {"status": st,
                       "note": "porte officielle SPHEREx DR1 + NEOWISE"
                               + (" — MUET (confirme § 10.4)" if st == 0 else "")}
print(f"1. IRSA TAP            : status {st}"
      + (" (muet)" if st == 0 else f" — {body[:80]!r}"))

# ------------------------------------------------- 2. miroir VizieR CfA
from astroquery.vizier import Vizier                                # noqa: E402

viz_ok, viz_result = False, {}
try:
    v = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=50)
    for req in ["SPHEREx", "Euclid", "Euclid ultracool", "cold brown dwarfs",
                "ultracool dwarfs spectra"]:
        res = v.find_catalogs(req, include_obsolete=True)
        viz_result[req] = {k: (c.description or "").replace("\n", " ")[:100]
                           for k, c in list(res.items())[:25]}
        print(f"2. VizieR CfA '{req}'  : {len(res)} catalogue(s)")
        for k, d in list(viz_result[req].items())[:12]:
            print(f"     {k}  |  {d[:95]}")
    viz_ok = True
except Exception as e:                                            # noqa: BLE001
    print(f"2. VizieR CfA ECHEC : {type(e).__name__} {str(e)[:120]}")
RESULTS["vizier_cfa"] = {"ok": viz_ok, "requetes": viz_result}

# ------------------------------------------------- 3. archive Euclid ESA
st, body = fetch("https://euclid.esac.esa.int/tap-server/tap/sync", timeout=45)
if st == 0:
    st2, _ = fetch("https://euclid.esac.esa.int/", timeout=45)
    st = st2
RESULTS["euclid_esa"] = {"status": st}
print(f"3. Archive Euclid ESA : status {st}")

# ------------------------------------------------- 4. unwise.me (coadds)
for svc in ["https://unwise.me/", "https://unwise.me/neo/"]:
    st, body = fetch(svc, timeout=30)
    RESULTS[f"unwise_{svc.rstrip('/').split('/')[-1] or 'root'}"] = {
        "status": st, "octets": len(body)}
    print(f"4. {svc:34s}: status {st} ({len(body)} octets)")

# ------------------------------------------------- 5. API Zenodo
st, body = fetch("https://zenodo.org/api/records?q=SPHEREx+DR1&size=3", timeout=45)
ok5 = st == 200
n5 = 0
if ok5:
    try:
        hits = json.loads(body)["hits"]["hits"]
        n5 = len(hits)
        for h in hits:
            md = h["metadata"]
            print(f"5. Zenodo '{md.get('title', '?')[:70]}'"
                  f" doi={h.get('doi', '?')} (publication={md.get('publication_date')})")
    except Exception as e:                                        # noqa: BLE001
        ok5 = False
        print("5. Zenodo parse KO:", str(e)[:100])
else:
    print(f"5. Zenodo status {st}")
st, body = fetch("https://zenodo.org/api/records?q=Euclid+DR1+ultracool&size=3",
                 timeout=45)
if st == 200:
    try:
        for h in json.loads(body)["hits"]["hits"]:
            md = h["metadata"]
            print(f"5. Zenodo '{md.get('title', '?')[:70]}' doi={h.get('doi', '?')}")
    except Exception:                                             # noqa: BLE001
        pass
RESULTS["zenodo_api"] = {"ok": ok5, "hits_spherex": n5}

# ------------------------------------------------- 6. MAST (verification)
st, body = fetch("https://mast.stsci.edu/api/v0.1/datasets",
                 timeout=45)
RESULTS["mast"] = {"status": st}
print(f"6. MAST               : status {st}")

RESULTS["lecture"] = (
    "IRSA muet = SPHEREx DR1 et la base NEOWISE single-exposure inaccessibles "
    "en direct (contrainte connue, rapport § 10.4). Les empilements passent "
    "donc par : VizieR CfA (miroirs eventuels SPHEREx/Euclid), Zenodo (jeux "
    "derives Cepeda/SUDA/Rustamkulov), l'archive Euclid ESA si elle repond, "
    "et unwise.me pour les coadds epochaux NEOWISE.")
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(RESULTS, f, indent=1, ensure_ascii=False)
print("\nOK ->", OUT)
