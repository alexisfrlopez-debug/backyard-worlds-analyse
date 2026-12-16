#!/usr/bin/env python3
"""Sonde 3 : la requête MAST par position retourne-t-elle bien les obs JWST
d'une cible FIXE ? Test sur SMACS J072300.2-732605 (première image JWST,
programme ERS 2736 ; RA 110.8282, Dec -73.4456).
"""
import warnings

import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.mast import Observations

warnings.filterwarnings("ignore")
c = SkyCoord(110.8282, -73.4456, unit="deg")

print("a) query_criteria(position, JWST) sur SMACS 0723 :")
t = Observations.query_criteria(coordinates=c, radius=60 * u.arcsec,
                                obs_collection=["JWST"])
print("   lignes :", len(t))
if len(t):
    progs = sorted(set(str(p) for p in t["proposal_id"]))
    instr = sorted(set(str(i) for i in t["instrument_name"]))
    print("   programmes :", progs)
    print("   instruments :", instr)

print("b) query_criteria(position, JWST+HST+Spitzer) :")
t2 = Observations.query_criteria(
    coordinates=c, radius=60 * u.arcsec,
    obs_collection=["JWST", "HST", "SPITZER_SHA", "SPITZER_BCD"])
print("   lignes :", len(t2))
if len(t2):
    from collections import Counter
    print("   par collection :", dict(Counter(t2["obs_collection"])))
