#!/usr/bin/env python3
"""Tour 15 — Inspection des dépôts Zenodo repérés par la veille.

  1. 10.5281/zenodo.24481419 — « Probing Substellar Formation in a
     Feedback-Dominated Environment with Euclid » (2026-11-23)
  2. 10.5281/zenodo.25244354 — « Six Ultracool Dwarf Candidates from ESA
     Euclid DR1 and CatWISE2020 » (2026-12-15) — MÉTHODE IDENTIQUE À LA NÔTRE
  3. 10.5281/zenodo.20596018 — « Studying Ultracool Dwarfs with Updated ATMO
     Atmospheric Models » (2026-06-08)

Pour chaque enregistrement : métadonnées complètes (auteurs, résumé),
liste des fichiers, et copie des fichiers catalogues s'ils sont petits.
Sortie : data/tour15_zenodo_inspections.json
"""
import json
import os
import re
import urllib.request

import warnings
warnings.filterwarnings("ignore")

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/data/tour15_zenodo_inspections.json"
DL = f"{ROOT}/data/externe/tour15_zenodo"
os.makedirs(DL, exist_ok=True)
UA = {"User-Agent": "byw-analyse/15 (mailto:alexis.fr.lopez@gmail.com)"}
RESULTS = {"date": "2026-12-16", "tour": 15,
           "dossiers": ["24481419", "25244354", "20596018"]}


def fetch(url, timeout=45):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


for recid in ["24481419", "25244354", "20596018"]:
    print("=" * 74)
    print("ENREGISTREMENT", recid)
    try:
        md = json.loads(fetch(f"https://zenodo.org/api/records/{recid}"))
    except Exception as e:                        # noqa: BLE001
        print("  KO :", str(e)[:150])
        RESULTS[recid] = {"erreur": str(e)[:200]}
        continue
    meta = md["metadata"]
    entry = {
        "doi": md.get("doi"),
        "titre": meta.get("title"),
        "auteurs": [c.get("name") for c in meta.get("creators", [])],
        "resume": re.sub(r"\s+", " ", meta.get("description", "") or "")[:2500],
        "publie": meta.get("publication_date"),
        "journal": (meta.get("journal") or ""),
        "mots_cles": meta.get("keywords", []),
        "fichiers": [],
    }
    print(f"  Titre   : {entry['titre']}")
    print(f"  Auteurs : {', '.join(entry['auteurs'])}")
    print(f" Publié  : {entry['publie']}  |  journal: {entry['journal'][:80]}")
    print(f"  Mots-clés : {entry['mots_cles']}")
    print(f"  Résumé : {entry['resume'][:600]}")
    for f in md.get("files", []):
        finfo = {"nom": f.get("key"), "taille": f.get("size"),
                  "lien": f.get("links", {}).get("self")}
        entry["fichiers"].append(finfo)
        print(f"  FICHIER : {finfo['nom']} ({finfo['taille']} octets)")
    RESULTS[recid] = entry

    # télécharger les fichiers < 8 Mo (catalogues CSV/JSON)
    for f in entry["fichiers"]:
        if (f["taille"] or 0) < 8_000_000 and re.search(
                r"\.(csv|json|txt|ecsv|fits|tsv)$", f["nom"] or "", re.I):
            dest = os.path.join(DL, f"{recid}_{f['nom']}")
            try:
                blob = fetch(f["lien"])
                with open(dest, "wb") as fh:
                    fh.write(blob)
                print(f"    -> copie : {dest} ({len(blob)} octets)")
            except Exception as e:                # noqa: BLE001
                print(f"    -> échec : {str(e)[:100]}")

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(RESULTS, f, indent=1, ensure_ascii=False)
print("\nOK ->", OUT)
