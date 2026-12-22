#!/usr/bin/env python3
"""Tour 15 — Suite du re-sondage : COSMOS (nouvelle porte Euclid), VizieR CfA,
Zenodo, MAST."""
import json
import urllib.parse
import urllib.request

import warnings
warnings.filterwarnings("ignore")

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/data/tour15_probe_archives2.json"
RESULTS = {"date": "2026-12-16", "tour": 15, "but": "COSMOS + veille catalogues"}
UA = {"User-Agent": "byw-analyse/15 (mailto:alexis.fr.lopez@gmail.com)"}


def fetch(url, data=None, timeout=25, headers=None, method=None):
    h = dict(UA)
    if headers:
        h.update(headers)
    if method is None:
        method = "POST" if data is not None else "GET"
    try:
        req = urllib.request.Request(url, data=data, headers=h, method=method)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.getcode(), r.read()
    except urllib.error.HTTPError as e:
        return e.code, getattr(e, "read", lambda: b"")()
    except Exception as e:                        # noqa: BLE001
        return 0, f"{type(e).__name__}: {e}".encode()


def tap_sync(base, adql, timeout=40):
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
         "QUERY": adql}).encode()
    return fetch(base, data=data, timeout=timeout)


print("[A] Portail COSMOS (nouvelle porte Euclid)")
for url, key in [
        ("https://cosmos.esa.int/web/euclid/home", "cosmos_euclid_home"),
        ("https://cosmos.esa.int/web/euclid", "cosmos_euclid_root"),
        ("https://cosmos.esa.int/", "cosmos_root")]:
    st, body = fetch(url, timeout=25)
    RESULTS[key] = {"status": st, "octets": len(body)}
    print(f"  {key:26s}: status {st} ({len(body)} octets)")

print("\n[B] TAP COSMOS / Euclid — essais de points d'accès")
for base, key in [
        ("https://cosmos.esa.int/tap-server/tap/sync", "cosmos_tap_sync"),
        ("https://cosmos.esa.int/tap/sync", "cosmos_tap2"),
        ("https://euclid.esac.esa.int/tap/tap/sync", "esac_tap2"),
        ("https://euclid.esac.esa.int/servlet/tap/sync", "esac_tap3")]:
    st, body = tap_sync(base, "SELECT TOP 3 schema_name FROM TAP_SCHEMA.schemas",
                        timeout=30)
    ok = st == 200
    RESULTS[key] = {"status": st,
                    "reponse": body[:300].decode("utf-8", "replace") if ok
                    else body[:150].decode("utf-8", "replace")}
    print(f"  {key:26s}: status {st}"
          + (f" | {body[:120].decode('utf-8','replace')!r}" if ok else ""))

print("\n[C] VizieR CfA — veille nouveaux catalogues")
try:
    from astroquery.vizier import Vizier
    v = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=50,
               timeout=120)
    viz_new = {}
    for req in ["Dominguez-Tagle", "Euclid ultracool dwarf",
                "Euclid DR1 Foundation", "SPHEREx DR1", "ultracool dwarfs 2026"]:
        res = v.find_catalogs(req, include_obsolete=True)
        viz_new[req] = {k: (c.description or "").replace("\n", " ")[:100]
                        for k, c in list(res.items())[:15]}
        print(f"  '{req}' : {len(res)} catalogue(s)")
        for k, d in list(viz_new[req].items())[:8]:
            print(f"     {k}  |  {d[:88]}")
    RESULTS["vizier_cfa_nouveautes"] = viz_new
except Exception as e:                           # noqa: BLE001
    RESULTS["vizier_cfa_nouveautes"] = {"erreur": str(e)[:300]}
    print("  VizieR CfA échec :", str(e)[:200])

print("\n[D] Zenodo — dépôt Dominguez-Tagle+ 2026 / nouveaux jeux DR1")
zen = {}
for q, key in [("Dominguez-Tagle", "dominguez_tagle"),
               ("Euclid DR1 ultracool dwarf", "euclid_dr1_ucd"),
               ("Euclid DR1 spectroscopic", "euclid_dr1_spec"),
               ("SPHEREx DR1 ultracool", "spherex_dr1_ucd"),
               ("arXiv 2611.35138", "arxiv_id")]:
    st, body = fetch(f"https://zenodo.org/api/records?q={urllib.parse.quote(q)}"
                     f"&size=5&sort=most_recent", timeout=25)
    hits = []
    if st == 200:
        try:
            for h in json.loads(body)["hits"]["hits"]:
                md = h["metadata"]
                hits.append({"doi": h.get("doi"),
                             "titre": md.get("title", "?")[:90],
                             "publie": md.get("publication_date")})
        except Exception as e:                   # noqa: BLE001
            hits = [{"erreur": str(e)[:120]}]
    zen[key] = {"status": st, "hits": hits}
    print(f"  '{q}' : status {st}, {len(hits)} résultat(s)")
    for hit in hits[:4]:
        print(f"     {hit}")
RESULTS["zenodo_veille"] = zen

print("\n[E] MAST (vérification)")
st, body = fetch("https://mast.stsci.edu/api/v0.1/datasets", timeout=25)
RESULTS["mast_datasets"] = {"status": st}
print(f"  MAST datasets : status {st}")
st, body = fetch("https://mast.stsci.edu/", timeout=25)
RESULTS["mast_root"] = {"status": st, "octets": len(body)}
print(f"  MAST racine   : status {st} ({len(body)} octets)")

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(RESULTS, f, indent=1, ensure_ascii=False)
print("\nOK ->", OUT)
