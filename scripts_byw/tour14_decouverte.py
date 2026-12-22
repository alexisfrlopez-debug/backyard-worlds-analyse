#!/usr/bin/env python3
"""Tour 14 — Decouverte fine des catalogues pour les 3 empilements.

Quelques heures apres la sonde d'acces (tour14_probe_archives.py), ce script
dresse l'inventaire exact des catalogues recoupables depuis l'environnement :

  A. SPHEREx  : Cepeda-Arroita & Rebolo 2026 (local, Zenodo 10.5281/zenodo.24527431)
               + miroirs VizieR eventuels (Stepney J/A+A/712/A183 « Hidden Monsters »,
               SUDA, Rustamkulov 2026)
  B. NEOWISE  : AllWISE II/328 (epoque 2010+2013) et CatWISE2020 eventuel sur
               VizieR — les coadds epochaux IRSA/unwise.me restent inaccessibles
  C. Euclid   : Q1 merged II/388, UCD de Zhang+ 2024 (J/A+A/686/A171),
               UCD de Zerjal+ 2026 (J/A+A/711/A37), DR1 de Dominguez-Tagle et al.
               2026 (arXiv:2611.35138) — teste sur VizieR et Zenodo
  D. Le catalogue source lui-meme : Schneider et al. 2026 (AJ 171, 341) —
               cherche a nouveau sur les miroirs VizieR (recoupement d'ancrage)
               + 2MASS/AllWISE pour l'empilement des epoques

Sortie : data/tour14_decouverte.json
"""
import json
import urllib.request
import warnings

warnings.filterwarnings("ignore")
from astroquery.vizier import Vizier                               # noqa: E402

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/data/tour14_decouverte.json"
v = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=3)

RECHERCHES = [
    # (libelle, requete)
    ("Schneider BYW", "Three Thousand Motion-Confirmed"),
    ("Schneider AJ", "Schneider 2026 brown dwarfs"),
    ("Backyard Worlds", "Backyard Worlds"),
    ("Cepeda", "Cepeda-Arroita"),
    ("Stepney Hidden Monsters", "Hidden Monsters"),
    ("Rustamkulov", "Rustamkulov"),
    ("SUDA atlas", "SPHEREx spectrophotometric atlas"),
    ("Dominguez-Tagle", "Dominguez-Tagle"),
    ("Euclid DR1 UCD", "Euclid DR1 ultracool"),
    ("Euclid Q1 UCD Zerjal", "Zerjal ultracool"),
    ("Zhang Euclid UCD", "ultracool Euclid Deep Fields"),
    ("AllWISE", "AllWISE source catalog"),
    ("CatWISE", "CatWISE"),
    ("unWISE", "unWISE catalog"),
    ("NEOWISE", "NEOWISE"),
]

DECOUVERTE = {"date": "2026-12-16", "vizier_cfa": {}}
for lib, req in RECHERCHES:
    try:
        res = v.find_catalogs(req, include_obsolete=True)
        entrees = {}
        for k, cat in res.items():
            entrees[k] = (cat.description or "").replace("\n", " ")[:130]
        DECOUVERTE["vizier_cfa"][lib] = entrees
        print(f"{req:42s}: {len(res)} catalogue(s)")
        for k, d in list(entrees.items())[:8]:
            print(f"    {k:22s} | {d[:100]}")
    except Exception as e:                                        # noqa: BLE001
        print(f"{req:42s}: ECHEC {str(e)[:80]}")
        DECOUVERTE["vizier_cfa"][lib] = {"erreur": str(e)[:120]}

# ------------------------------------------------------------ Zenodo cible
def zenodo(q):
    url = f"https://zenodo.org/api/records?q={urllib.parse.quote(q)}&size=5"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "byw-analyse/14"})
        with urllib.request.urlopen(req, timeout=45) as r:
            hits = json.loads(r.read())["hits"]["hits"]
            return [{"titre": h["metadata"].get("title", "?")[:90],
                     "doi": h.get("doi"),
                     "publie": h["metadata"].get("publication_date")}
                    for h in hits]
    except Exception as e:                                        # noqa: BLE001
        return [{"erreur": str(e)[:100]}]


import urllib.parse                                              # noqa: E402
DECOUVERTE["zenodo"] = {}
for lib, q in [("SUDA", "SUDA SPHEREx atlas ultracool"),
               ("Rustamkulov", "Rustamkulov SPHEREx spectra"),
               ("Dominguez-Tagle", "Dominguez-Tagle Euclid ultracool spectra"),
               ("Cepeda", "Cepeda-Arroita Rebolo cold brown dwarfs")]:
    hits = zenodo(q)
    DECOUVERTE["zenodo"][lib] = hits
    print(f"\nZenodo '{q}'")
    for h in hits:
        print("   ", h.get("titre"), "|", h.get("doi"), "|", h.get("publie"))

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(DECOUVERTE, f, indent=1, ensure_ascii=False)
print("\nOK ->", OUT)
