#!/usr/bin/env python3
"""Contrôle l'arborescence du dépôt GitHub (aucun secret versionné) puis le rend public.

Étapes :
  1. GET  /git/trees/main?recursive=1  -> liste de tous les fichiers versionnés ;
  2. garde-fou : aucun chemin ressemblant à un secret (token, oauth, physichong…) ;
  3. PATCH /repos/…  {"private": false}  -> dépôt public.
Le jeton personnel local est lu depuis upload/ et jamais affiché.
"""
import json
import re
import sys
import urllib.request

ROOT = "/home/z/my-project"
LOGIN, REPO = "alexisfrlopez-debug", "backyard-worlds-analyse"
TOKEN_FILE = f"{ROOT}/upload/token_git (1).txt"


def api(url, payload=None, method="GET"):
    with open(TOKEN_FILE, encoding="utf-8") as fh:
        tok = fh.read().strip()
    headers = {"Authorization": f"Bearer {tok}",
               "Accept": "application/vnd.github+json",
               "User-Agent": "byw-sync"}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, headers=headers, data=data, method=method)
    with urllib.request.urlopen(req) as rep:
        return json.load(rep)


# 1. Arborescence complète
tree = api(f"https://api.github.com/repos/{LOGIN}/{REPO}/git/trees/main?recursive=1")
paths = [t["path"] for t in tree.get("tree", [])]
print(f"Dépôt : {len(paths)} fichiers versionnés")
for p in sorted(paths):
    print("  ", p)

# 2. Garde-fou anti-secrets
suspects = [p for p in paths
            if re.search(r"token|oauth|physichong|secret|credential|\.pem$|\.key$", p, re.I)]
if suspects:
    print("\nALERTE — fichiers suspects versionnés, dépôt NON rendu public :")
    for p in suspects:
        print("  !!", p)
    sys.exit(1)

# 3. Passage en public
repo = api(f"https://api.github.com/repos/{LOGIN}/{REPO}", {"private": False}, "PATCH")
print(f"\nprivate = {repo['private']}  →  dépôt public : {repo['html_url']}")
