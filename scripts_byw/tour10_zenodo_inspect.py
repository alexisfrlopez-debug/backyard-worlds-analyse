#!/usr/bin/env python3
"""Inspecte l'état des dépôts Zenodo du projet (ne modifie rien)."""
import json
import os
import ssl
import sys
import urllib.parse
import urllib.request

ROOT = "/home/z/my-project"
tok = open(f"{ROOT}/upload/zenodo.txt", encoding="utf-8").read().strip()
HDR = {"Authorization": f"Bearer {tok}"}
CTX = ssl.create_default_context()


def get(url):
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, timeout=60, context=CTX) as rep:
        return json.load(rep)


# 1) Tous les dépôts visibles avec ce jeton (y compris brouillons)
try:
    dep = get("https://zenodo.org/api/deposits?size=50")
    print("=== DÉPÔTS (API deposits, avec jeton) ===")
    for d in dep:
        m = d.get("metadata", {})
        print(f"id={d['id']}  concept={d.get('conceptrecid','-')}  "
              f"state={d.get('state','-')}  submitted={d.get('submitted')}  "
              f"doi={d.get('doi','-') or (d.get('metadata',{}) or {}).get('prereserve_doi',{}).get('doi','-')}")
        print(f"   title: {m.get('title','-')[:100]}")
        print(f"   version: {m.get('version','-')}  date: {m.get('publication_date','-')}")
        print(f"   files: {[f['filename'] for f in d.get('files', [])][:6]}")
        if d.get("submitted") and d.get("state") == "done":
            rec = get(f"https://zenodo.org/api/deposits/{d['id']}")
            print(f"   record_url: {rec.get('links', {}).get('record_html', '-')}")
except Exception as exc:
    print("ERREUR deposits:", exc, file=sys.stderr)

# 2) Recherche publique des records du projet
try:
    q = urllib.parse.quote("Backyard Worlds Planet 9 analyse des donnees publiques")
    recs = get(f"https://zenodo.org/api/records?q={q}&size=25")
    print("\n=== RECORDS PUBLICS (recherche) ===")
    hits = recs.get("hits", {}).get("hits", [])
    if not hits:
        q2 = urllib.parse.quote('"Backyard Worlds" "Alexis Lopez"')
        recs = get(f"https://zenodo.org/api/records?q={q2}&size=25")
        hits = recs.get("hits", {}).get("hits", [])
    for h in hits:
        m = h["metadata"]
        print(f"id={h['id']}  concept={h['conceptrecid']}  doi={h['doi']}")
        print(f"   title: {m['title'][:100]}")
        print(f"   version: {m.get('version','-')}  date: {m.get('publication_date','-')}")
except Exception as exc:
    print("ERREUR records:", exc, file=sys.stderr)
