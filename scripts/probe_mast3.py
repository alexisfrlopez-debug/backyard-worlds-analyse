#!/usr/bin/env python3
"""Sonde rapide : quelle méthode astroquery retourne bien les données JWST
de TRAPPIST-1 par requête de position ?"""
import warnings

import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.mast import Observations

warnings.filterwarnings("ignore")
c = SkyCoord(231.71273, -5.04137, unit="deg")

print("A) query_region + obs_collection='JWST'")
try:
    t = Observations.query_region(c, radius=30 * u.arcsec,
                                  obs_collection="JWST")
    print("   lignes :", len(t))
    if len(t):
        print("   instruments :", sorted(set(t["instrument_name"])))
        print("   ex obs_id :", t["obs_id"][0])
except Exception as e:  # noqa: BLE001
    print("   ERREUR :", type(e).__name__, e)

print("B) query_region seul")
try:
    t = Observations.query_region(c, radius=30 * u.arcsec)
    print("   lignes :", len(t))
    if len(t):
        print("   collections :", sorted(set(t["obs_collection"])))
except Exception as e:  # noqa: BLE001
    print("   ERREUR :", type(e).__name__, e)

print("C) query_criteria obs_collection='JWST' sans position")
try:
    t = Observations.query_criteria(obs_collection="JWST",
                                     proposal_id=1981)
    print("   lignes (prog 1981) :", len(t))
except Exception as e:  # noqa: BLE001
    print("   ERREUR :", type(e).__name__, e)
