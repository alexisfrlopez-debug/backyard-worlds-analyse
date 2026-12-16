"""Recherche des catalogues VizieR (CDS) lies au projet Backyard Worlds: Planet 9.

Utilise astroquery.vizier.find_catalogs pour interroger le service de metadonnees.
"""
import warnings
warnings.filterwarnings('ignore')

from astroquery.vizier import Vizier

KEYWORDS = [
    'Backyard Worlds',
    'Backyard Worlds Planet 9',
    'Cool Neighbors',
    'CatWISE proper motion brown dwarf',
    'brown dwarf 20 parsec census',
]

for kw in KEYWORDS:
    print(f"\n=== Mot-cle: {kw!r} ===")
    try:
        cats = Vizier.find_catalogs(kw)
        print(f"Catalogues trouves : {len(cats)}")
        for key, cat in cats.items():
            desc = (getattr(cat, 'description', '') or '')[:150].replace('\n', ' ')
            print(f"  {key} | {desc}")
    except Exception as e:
        print(f"  ERREUR: {type(e).__name__}: {str(e)[:250]}")
