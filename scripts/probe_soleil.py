#!/usr/bin/env python3
"""Probe du bug get_sun : pourquoi le Soleil ne balaie-t-il pas l'année 2027 ?

Compare plusieurs constructions du tableau de dates : celle utilisée dans
suivi3 (Time + arange*u.day) contre des alternatives (JD bruts, datetime64,
ajout explicite en secondes, iso + timedelta).
"""
import numpy as np
import astropy
import astropy.units as u
from astropy.time import Time
from astropy.coordinates import get_sun

print("astropy", astropy.__version__)

base = Time("2027-01-01T00:00:00", scale="utc")
print("base jd :", base.jd)

variants = {
    "A: Time('2027-01-01T00:00:00') + arange*u.day":
        Time("2027-01-01T00:00:00") + np.arange(365) * u.day,
    "B: base(scale=utc) + arange*u.day":
        base + np.arange(365) * u.day,
    "C: Time(base.jd + arange, format=jd)":
        Time(base.jd + np.arange(365), format="jd", scale="utc"),
    "D: datetime64":
        Time(np.datetime64("2027-01-01") + np.arange(365).astype("timedelta64[D]"),
             format="datetime64", scale="utc"),
    "E: base + arange*86400*u.s":
        base + np.arange(365) * 86400 * u.s,
    "F: base + arange*u.day (float)":
        base + np.arange(365, dtype=float) * u.day,
}

for label, t in variants.items():
    try:
        s = get_sun(t).icrs
        ra, dec = s.ra.deg, s.dec.deg
        print(f"{label}\n    RA[0]={ra[0]:7.2f}  RA[182]={ra[182]:7.2f}  "
              f"dec min={dec.min():7.2f} max={dec.max():7.2f}")
    except Exception as exc:
        print(f"{label}\n    ERREUR : {type(exc).__name__} {exc}")
