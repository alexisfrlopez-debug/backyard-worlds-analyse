#!/usr/bin/env python3
"""Tour 14 — Exploration des tables VizieR (CfA) pour les empilements.

Catalogues examines (miroir CfA-Harvard, le CDS restant muet) :
  J/A+A/712/A183  Stepney+ 2026, Hidden Monsters with SPHEREx I
  J/A+A/711/A37   Zerjal+ 2026, UCD dans les champs profonds Euclid Q1
  J/A+A/713/A245  Mohandasan+ 2026, UCD dans les champs profonds Euclid
  II/388          Euclid Q1 final merged catalog (3 champs profonds)

Pour chacun : tables disponibles, nb de lignes, colonnes cles, etendue du ciel.
Sortie : data/tour14_vizier_tables.json
"""
import json
import warnings

warnings.filterwarnings("ignore")
from astroquery.vizier import Vizier                                # noqa: E402

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/data/tour14_vizier_tables.json"
v = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=-1)

CATS = ["J/A+A/712/A183", "J/A+A/711/A37", "J/A+A/713/A245", "II/388"]
RES = {}
for cat in CATS:
    try:
        desc = v.find_catalogs(cat, include_obsolete=True)
        for k, c in desc.items():
            print(f"=== {k} : {(c.description or '')[:140]}")
            for t in c.tables:
                n = "?"
                try:
                    n = t.nrows if getattr(t, "nrows", None) else "?"
                except Exception:                                 # noqa: BLE001
                    pass
                print(f"    table {t.name:28s} nrows={n} "
                      f"cols={[f.name for f in t.fields][:18]}")
            RES[cat] = {"description": (c.description or "")[:300],
                        "tables": [{"name": t.name,
                                    "nrows": n,
                                    "cols": [f.name for f in t.fields][:40]}
                                   for t in c.tables]}
    except Exception as e:                                        # noqa: BLE001
        print(f"=== {cat} ECHEC : {str(e)[:150]}")
        RES[cat] = {"erreur": str(e)[:200]}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(RES, f, indent=1, ensure_ascii=False)
print("\nOK ->", OUT)
