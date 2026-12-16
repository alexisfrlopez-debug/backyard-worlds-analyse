#!/usr/bin/env python3
"""Tour 15 — Re-sondage des portes inscrites au journal du 14e tour.

Suites de l'action « empilements science gratuite » : le journal du 16/12/2026
(§ 7, « Limites inscrites au journal ») demandait de re-sonder à la prochaine
session :

  1. IRSA TAP — pile NEOWISE 2014-2024 (base single-exposure) + SPHEREx DR1
  2. archive Euclid ESA — champs EDF-S / EDF-F de la DR1-Foundation
  3. dépôt du catalogue spectroscopique DR1 de Dominguez-Tagle+ 2026
     (arXiv:2611.35138) — VizieR ou Zenodo
  + unwise.me (coadds epochaux), miroir VizieR CfA, TAP VizieR CDS, MAST.

Amélioration par rapport au tour 14 : vraies requêtes ADQL en POST (le 404
obtenu alors sur /tap-server/tap/sync en GET sans paramètres est le
comportement normal d'un serveur TAP pour une mauvaise méthode, pas une
preuve de mutisme).

Sortie : data/tour15_probe_archives.json + impressions console.
"""
import json
import socket
import time
import urllib.parse
import urllib.request

import warnings
warnings.filterwarnings("ignore")

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/data/tour15_probe_archives.json"
RESULTS = {"date": "2026-12-16", "tour": 15,
           "but": "re-sondage des portes inscrites au journal du 14e tour"}
UA = {"User-Agent": "byw-analyse/15 (mailto:alexis.fr.lopez@gmail.com)"}


def fetch(url, data=None, timeout=45, headers=None, method=None):
    """GET/POST -> (status, octets). status 0 = échec connexion/timeout."""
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


def tap_sync(base, adql, timeout=60, fmt="csv"):
    """Requête ADQL synchrone en POST -> (status, texte)."""
    data = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt,
         "QUERY": adql}).encode()
    return fetch(base, data=data, timeout=timeout)


def probe(label, base, adql, key, timeout=75):
    st, body = tap_sync(base, adql, timeout=timeout)
    ok = st == 200
    head = body[:400].decode("utf-8", "replace") if body else ""
    RESULTS[key] = {"status": st, "ok": ok,
                    "reponse": head if ok else (body[:200].decode("utf-8", "replace")
                                                if body else "")}
    print(f"{label:42s}: status {st}"
          + (f" | {head.splitlines()[0][:70]!r}" if ok and head else ""))
    return ok, body


print("=" * 78)
print("TOUR 15 — Re-sondage des portes « empilements science gratuite »")
print("=" * 78)

# ------------------------------------------------------------------ 1. IRSA
print("\n[1] IRSA (pile NEOWISE 2014-2024 + SPHEREx DR1)")
ok_irsa, _ = probe("IRSA TAP sync (TAP_SCHEMA)", "https://irsa.ipac.caltech.edu/TAP/sync",
                   "SELECT TOP 3 schema_name FROM TAP_SCHEMA.schemas", "irsa_tap_schema")
if not ok_irsa:
    # variante : ping simple du domaine
    st, body = fetch("https://irsa.ipac.caltech.edu/", timeout=30)
    RESULTS["irsa_root"] = {"status": st, "octets": len(body)}
    print(f"{'IRSA racine':42s}: status {st} ({len(body)} octets)")
    try:
        socket.getaddrinfo("irsa.ipac.caltech.edu", 443)
        RESULTS["irsa_dns"] = "résolu — le domaine est connu du sandbox"
        print("   DNS IRSA résolu ; échec = filtrage réseau du sandbox")
    except Exception as e:                       # noqa: BLE001
        RESULTS["irsa_dns"] = f"échec : {e}"
        print(f"   DNS IRSA KO : {e}")
else:
    probe("IRSA — tables SPHEREx DR1",
          "https://irsa.ipac.caltech.edu/TAP/sync",
          "SELECT TOP 8 table_name FROM TAP_SCHEMA.tables "
          "WHERE table_name LIKE '%spherex%'", "irsa_spherex_tables")
    probe("IRSA — tables NEOWISE single-exposure",
          "https://irsa.ipac.caltech.edu/TAP/sync",
          "SELECT TOP 8 table_name FROM TAP_SCHEMA.tables "
          "WHERE table_name LIKE 'neowiser_p1bs%'", "irsa_neowise_tables")

# ------------------------------------------------- 2. archive Euclid ESA
print("\n[2] Archive Euclid ESA (DR1-Foundation, EDF-S/EDF-F)")
ok_eesa, _ = probe("Euclid ESA TAP sync (TAP_SCHEMA)",
                   "https://euclid.esac.esa.int/tap-server/tap/sync",
                   "SELECT TOP 5 schema_name FROM TAP_SCHEMA.schemas",
                   "euclid_esa_tap")
if ok_eesa:
    probe("Euclid ESA — tables du schéma public",
          "https://euclid.esac.esa.int/tap-server/tap/sync",
          "SELECT TOP 15 table_name FROM TAP_SCHEMA.tables", "euclid_esa_tables")
else:
    st, body = fetch("https://euclid.esac.esa.int/", timeout=30)
    RESULTS["euclid_esa_root"] = {"status": st, "octets": len(body)}
    print(f"{'Euclid ESA racine':42s}: status {st} ({len(body)} octets)")

# ------------------------------------------------- 3. TAP VizieR CDS
print("\n[3] TAP VizieR CDS (Strasbourg)")
probe("VizieR CDS TAP sync", "https://tapvizier.cds.unistra.fr/sync",
      "SELECT TOP 3 COUNT(*) FROM \"votable/METAobj\"", "vizier_cds_tap", timeout=45)

# ------------------------------------------------- 4. unwise.me
print("\n[4] unwise.me (coadds epochaux WISE/NEOWISE)")
for svc, key in [("https://unwise.me/", "unwise_root"),
                 ("https://unwise.me/neo/", "unwise_neo"),
                 ("https://unwise.me/static/img/0000/0000/0000.jpg",
                  "unwise_img_test")]:
    st, body = fetch(svc, timeout=30)
    RESULTS[key] = {"status": st, "octets": len(body)}
    print(f"{key:42s}: status {st} ({len(body)} octets)")

# --------------------------------------- 5. VizieR CfA (miroir opérationnel)
print("\n[5] Miroir VizieR CfA — recherche de nouveaux catalogues")
viz_new = {}
try:
    from astroquery.vizier import Vizier
    v = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=50)
    for req in ["Dominguez-Tagle", "Euclid ultracool dwarf spectroscopy",
                "Euclid DR1 Foundation", "SPHEREx DR1", "ultracool dwarfs 2026"]:
        res = v.find_catalogs(req, include_obsolete=True)
        viz_new[req] = {k: (c.description or "").replace("\n", " ")[:100]
                        for k, c in list(res.items())[:15]}
        print(f"  '{req}' : {len(res)} catalogue(s)")
        for k, d in list(viz_new[req].items())[:8]:
            print(f"     {k}  |  {d[:90]}")
    RESULTS["vizier_cfa_nouveautes"] = viz_new
except Exception as e:                           # noqa: BLE001
    RESULTS["vizier_cfa_nouveautes"] = {"erreur": str(e)[:200]}
    print("  VizieR CfA échec :", str(e)[:150])

# ------------------------------------------------- 6. Zenodo
print("\n[6] Zenodo — dépôt Dominguez-Tagle+ 2026 / nouveaux jeux DR1")
zen = {}
for q, key in [("Dominguez-Tagle", "dominguez_tagle"),
               ("Euclid DR1 ultracool dwarf", "euclid_dr1_ucd"),
               ("Euclid DR1 spectroscopic ultracool", "euclid_dr1_spec"),
               ("SPHEREx DR1 ultracool", "spherex_dr1_ucd"),
               ("2611.35138", "arxiv_id")]:
    st, body = fetch(f"https://zenodo.org/api/records?q={urllib.parse.quote(q)}"
                     f"&size=5&sort=most_recent", timeout=45)
    hits = []
    if st == 200:
        try:
            for h in json.loads(body)["hits"]["hits"]:
                md = h["metadata"]
                hits.append({"doi": h.get("doi"), "titre": md.get("title", "?")[:90],
                             "publié": md.get("publication_date")})
        except Exception as e:                   # noqa: BLE001
            hits = [{"erreur": str(e)[:120]}]
    zen[key] = {"status": st, "hits": hits}
    print(f"  '{q}' : status {st}, {len(hits)} résultat(s)")
    for hit in hits[:3]:
        print(f"     {hit}")
RESULTS["zenodo_veille"] = zen

# ------------------------------------------------- 7. MAST (vérification)
print("\n[7] MAST (vérification)")
st, body = fetch("https://mast.stsci.edu/api/v0.1/datasets",
                 timeout=30)
RESULTS["mast"] = {"status": st}
print(f"  MAST : status {st}")
st, body = fetch("https://mast.stsci.edu/portal/Mashup/Mashup.asmx/invoke",
                 data=b'{"request":"{}","service":"Mast.Caom.Cone"}', timeout=30,
                 headers={"Content-Type": "application/x-www-form-urlencoded"})
RESULTS["mast_invoke"] = {"status": st, "octets": len(body)}
print(f"  MAST invoke : status {st} ({len(body)} octets)")

# ------------------------------------------------------------------ bilan
RESULTS["bilan"] = (
    "Re-sondage du 16/12/2026 (15e session) des portes inscrites au journal du "
    "14e tour. Voir journal_suites_empilements_2026-12-16.pdf pour la lecture "
    "complète et les exécutions déclenchées.")
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(RESULTS, f, indent=1, ensure_ascii=False)
print("\nOK ->", OUT)
