#!/usr/bin/env python3
"""Inspecte la STRUCTURE des fichiers de jetons locaux (clés/métadonnées uniquement).

N'affiche AUCUNE valeur de jeton, secret ou code — seulement la forme des
fichiers, pour savoir comment les consommer dans scripts/drive_sync.py.
"""
import json

FILES = [
    "/home/z/my-project/upload/oauth_token_relais.json",
    "/home/z/my-project/upload/physichong-4b3b7222b48c.json",
]


def sensitive(key: str) -> bool:
    k = key.lower()
    return any(w in k for w in ("token", "secret", "password", "credential", "code"))


def walk(obj, prefix=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            walk(v, f"{prefix}{k}.")
    elif isinstance(obj, list):
        print(f"{prefix[:-1]} : liste de {len(obj)} éléments")
        for i, v in enumerate(obj[:2]):
            walk(v, f"{prefix}{i}.")
    else:
        key = prefix[:-1] if prefix else "?"
        val = str(obj)
        if sensitive(key):
            print(f"{key} : <masqué — {len(val)} caractères>")
        elif len(val) > 100:
            print(f"{key} : <texte long de {len(val)} caractères>")
        else:
            print(f"{key} : {val!r}")


for path in FILES:
    print("=" * 70)
    print(path)
    print("=" * 70)
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    walk(data)
    print()
