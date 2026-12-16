#!/usr/bin/env python3
"""Probe 2 du bug get_sun : appels scalaires, get_body et formule USNO.

Attendus vrais (USNO) : 01/07/2027 -> RA ≈ 101°, dec ≈ +23,1° ;
01/01/2027 -> RA ≈ 281,9°, dec ≈ -23,0°.
"""
import numpy as np
from astropy.time import Time
from astropy.coordinates import get_sun, get_body, EarthLocation
import astropy.units as u


def usno_sun(jd):
    """Longitude apparente du Soleil (Almanac for Computers, USNO 1990, ~0,01°)."""
    n = jd - 2451545.0
    g = np.radians((357.528 + 0.9856003 * n) % 360)
    lam = (280.460 + 0.9856474 * n + 1.915 * np.sin(g)
           + 0.020 * np.sin(2 * g)) % 360
    return lam


def ecl_to_icrs(lam, beta=0.0, eps=np.radians(23.43928)):
    lam, beta = np.radians(lam), np.radians(beta)
    x = np.cos(beta) * np.cos(lam)
    y = np.cos(beta) * np.sin(lam)
    z = np.sin(beta)
    y2 = np.cos(eps) * y - np.sin(eps) * z
    z2 = np.sin(eps) * y + np.cos(eps) * z
    ra = np.degrees(np.arctan2(y2, x2_ := x)) % 360 if False else np.degrees(np.arctan2(y2, x)) % 360
    dec = np.degrees(np.arcsin(z2))
    return ra, dec


dates = ["2027-01-01T00:00:00", "2027-03-01T00:00:00", "2027-07-01T00:00:00",
         "2027-08-01T00:00:00", "2027-10-01T00:00:00", "2027-12-01T00:00:00"]

print(f"{'date':<22}{'get_sun RA/dec':>26}{'get_body RA/dec':>26}{'USNO RA/dec':>24}")
for d in dates:
    t = Time(d, scale="utc")
    gs = get_sun(t).icrs
    try:
        gb = get_body("sun", t, EarthLocation.of_site("greenwich")).icrs
        gb_txt = f"{gb.ra.deg:8.2f} {gb.dec.deg:7.2f}"
    except Exception as exc:
        gb_txt = f"ERREUR {type(exc).__name__}"
    lam = usno_sun(t.jd)
    ra, dec = ecl_to_icrs(lam)
    print(f"{d:<22}{gs.ra.deg:10.2f} {gs.dec.deg:8.2f}   {gb_txt:>20}   {ra:8.2f} {dec:7.2f}")

print("\nSweep vectoriel USNO sur 365 jours :")
jds = 2461406.5 + np.arange(365)
lam = usno_sun(jds)
ra, dec = ecl_to_icrs(lam)
print(f"  RA min={ra.min():.1f} max={ra.max():.1f} | dec min={dec.min():.2f} max={dec.max():.2f}")
