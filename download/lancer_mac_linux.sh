#!/bin/sh
# PUSHER-ZENODO-V25 — lanceur 1-clic (macOS / Linux)
# Dépose la version 25 du concept Zenodo 10.5281/zenodo.25227975 :
# newversion -> upload -> métadonnées -> PUBLISH -> vérification md5.
cd "$(dirname "$0")"
if command -v python3 >/dev/null 2>&1; then
    python3 pousseur_zenodo.py "$@"
else
    echo "python3 introuvable — installez Python 3 puis relancez."
fi
