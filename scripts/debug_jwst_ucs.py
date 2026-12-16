#!/usr/bin/env python3
"""Debug du calcul de fenêtres JWST + contrôle positif du recoupement UCS."""
import re

import numpy as np
import pandas as pd
import astropy.units as u
from astropy.time import Time
from astropy.coordinates import get_sun

YCSV = "/home/z/my-project/download/donnees/byw_w2_only_candidates_Y_2026.csv"
UCS = "/home/z/my-project/data/ucs/UltracoolSheet_-_Main.csv"


def coords_from_name(nom):
    m = re.match(r"^J(\d{2})(\d{2})([\d.]+)([+\-])(\d{2})(\d{2})([\d.]+)$", str(nom).strip())
    if not m:
        return None, None
    ra = 15 * (float(m[1]) + float(m[2]) / 60 + float(m[3]) / 3600)
    dec = float(m[5]) + float(m[6]) / 60 + float(m[7]) / 3600
    if m[4] == "-":
        dec = -dec
    return ra, dec


ydf = pd.read_csv(YCSV, encoding="utf-8-sig")
ras, decs = zip(*[coords_from_name(n) for n in ydf.nom_catwise])

dates = Time("2027-01-01T00:00:00") + np.arange(365) * u.day
print("n dates :", len(dates), "| jd0-jd1 :", dates[1].jd - dates[0].jd)
sun = get_sun(dates).icrs
print("type sun.ra :", type(sun.ra.deg), "| shape :", np.shape(sun.ra.deg))
print("sun ra 5 premiers :", np.round(sun.ra.deg[:5], 3))
print("sun ra min/max    :", round(float(np.min(sun.ra.deg)), 2),
      round(float(np.max(sun.ra.deg)), 2))
print("sun dec min/max   :", round(float(np.min(sun.dec.deg)), 2),
      round(float(np.max(sun.dec.deg)), 2))

sra, sdec = np.deg2rad(sun.ra.deg), np.deg2rad(sun.dec.deg)
S = np.vstack([np.cos(sdec) * np.cos(sra), np.cos(sdec) * np.sin(sra), np.sin(sdec)])
print("S shape :", S.shape)
ra, dec = np.deg2rad(np.array(ras)), np.deg2rad(np.array(decs))
O = np.vstack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
print("O shape :", O.shape)
E = np.rad2deg(np.arccos(np.clip(S.T @ O, -1, 1)))
print("E shape :", E.shape)
print("\nElongations (min/median/max, jours in-range) :")
for j, nom in enumerate(ydf.nom_catwise):
    e = E[:, j]
    inrng = int(((e >= 85) & (e <= 135)).sum())
    print(f"  {nom:<22} {e.min():6.1f} {np.median(e):6.1f} {e.max():6.1f}  in-range={inrng}")

# ── Contrôle positif UCS : la normalisation produit-elle le bon format ? ────
def norm_name(s):
    s = str(s).strip().upper().replace("−", "-").replace("$-$", "-")
    s = re.sub(r"\s+", "", s)
    m = re.search(r"J(?=\d)", s)
    if m:
        s = s[m.start():]
    s = re.sub(r"(?<=[\d.])[A-Z]{1,2}$", "", s)
    return s


ucs = pd.read_csv(UCS, usecols=["name"])
cwise = [n for n in ucs["name"].astype(str) if n.startswith("CWISE")]
print(f"\nUCS : {len(ucs)} lignes, dont {len(cwise)} CWISE ; échantillon :")
for n in cwise[:5]:
    print(f"  brut={n!r}  ->  norm={norm_name(n)!r}")
for probe in ["J014425.00-555225.6", "J073543.22-523512.6", "J133928.30-513546.8",
              "J011019.03+713348.5"]:
    hit = sum(1 for n in ucs["name"].astype(str) if norm_name(n) == probe)
    print(f"  UCS contient {probe} ? {hit}")
