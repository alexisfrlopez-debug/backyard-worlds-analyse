#!/usr/bin/env python3
"""Tour 14 — Telechargement des catalogues UCD Euclid (miroir VizieR CfA).

  J/A+A/711/A37  Zerjal+ 2026 (Q1, photometrique, 5 306 candidates)
  J/A+A/713/A245 Mohandasan+ 2026 (UCD analyses — a dater : Q1 ou DR1 ?)

Sorties : data/externe/euclid_zerjal_2026.csv, data/externe/euclid_mohandasan_2026.csv
+ resume console (colonnes, nb lignes, etendue).
"""
import warnings

warnings.filterwarnings("ignore")
from astroquery.vizier import Vizier                                # noqa: E402

EXT = "/home/z/my-project/data/externe"

v = Vizier(vizier_server="vizier.cfa.harvard.edu", row_limit=-1)

for cat, out in [("J/A+A/711/A37", f"{EXT}/euclid_zerjal_2026.csv"),
                 ("J/A+A/713/A245", f"{EXT}/euclid_mohandasan_2026.csv")]:
    try:
        res = v.get_catalogs(cat)
        for i, t in enumerate(res):
            print(f"=== {cat} [{i}] {len(t)} lignes")
            print("colonnes:", list(t.colnames)[:25])
            t.write(out.replace(".csv", f"_{i}.csv") if len(res) > 1 else out,
                    format="csv", overwrite=True)
            import os                                          # noqa: E402
            print("  -> ecrit:", out.replace(".csv", f"_{i}.csv")
                  if len(res) > 1 else out)
            if "RAJ2000" in t.colnames:
                print("  RA :", float(min(t["RAJ2000"])), float(max(t["RAJ2000"])))
                print("  Dec:", float(min(t["DECJ2000"])), float(max(t["DECJ2000"])))
            print("  exemples:", t[0])
            break                     # premiere table seulement (catalogue principal)
    except Exception as e:                                        # noqa: BLE001
        print(f"=== {cat} ECHEC : {str(e)[:200]}")
