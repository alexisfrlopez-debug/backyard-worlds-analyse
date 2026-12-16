#!/usr/bin/env python3
"""Veille VizieR (fiche §7.3, 3e session) — le catalogue Schneider+2026 est-il en ligne ?

Suite a la restauration des services CDS (fin nov. 2026), trois miroirs VizieR
respondent : CfA Harvard, IDIA, China-VO. astroquery.vizier construit des URL
en https -> on teste CfA puis IDIA (China-VO est en HTTP pur).

Recherches : « Backyard Worlds », « Three Thousand Motion-Confirmed »,
« Schneider brown dwarf » — tout catalogue J/AJ/... apparente au papier
Schneider et al. 2026 (arXiv:2604.01323).
"""
import sys
import warnings

warnings.filterwarnings("ignore")
from astroquery.vizier import Vizier  # noqa: E402

REQS = [
    "Backyard Worlds",
    "Three Thousand Motion-Confirmed",
    "Schneider brown dwarfs",
]

SERVERS = ["vizier.cfa.harvard.edu", "vizier.idia.ac.za"]

for server in SERVERS:
    try:
        v = Vizier(vizier_server=server, row_limit=300)
        print(f"=== Miroir {server} ===")
        ok = True
        for req in REQS:
            res = v.find_catalogs(req, include_obsolete=True)
            n = len(res)
            print(f"  '{req}' -> {n} catalogue(s)")
            for key, cat in res.items():
                desc = (cat.description or "").replace("\n", " ")
                print(f"    {key}  |  {desc[:110]}")
        if ok:
            print("Miroir operationnel :", server)
            sys.exit(0)
    except Exception as e:
        print(f"  ECHEC : {type(e).__name__} {str(e)[:150]}")
print("Aucun miroir n'a repondu.")
sys.exit(1)
