#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parse le MRT Honaker (arXiv:2612.08216) -> CSV de recroisement.

Source : data/audit_ext/honaker/ObjectCatalog_corrected1203_final.mrt
(« New Backyard Worlds: Planet 9 Discoveries and Roman Space Telescope
Substellar Object Colors », Honaker et al. 2026).
Époque d'ancrage des positions : CatWISE2020 (~2020.8) ; PM en mas/an.
"""
import pandas as pd

SRC = "/home/z/my-project/data/audit_ext/honaker/ObjectCatalog_corrected1203_final.mrt"
OUT = "/home/z/my-project/data/audit_ext/honaker_objects.csv"

# Repérage de la première ligne de données : après « Notes: » + ligne de dashes
with open(SRC) as f:
    lines = f.readlines()
start = next(i for i, l in enumerate(lines)
             if l.startswith("Notes:")) + 2

colspecs = [(0, 10), (11, 31), (32, 43), (44, 55), (56, 62), (69, 75),
            (102, 108), (146, 152), (166, 173), (174, 178), (179, 187),
            (188, 192), (193, 221), (222, 228), (244, 276), (277, 285),
            (290, 294)]
names = ["shortname", "designation", "ra_deg", "dec_deg", "w1", "w2", "j", "k",
         "pmra", "pmra_err", "pmdec", "pmdec_err", "pm_source", "plx",
         "discovery", "spt", "spt_num"]
df = pd.read_fwf(SRC, colspecs=colspecs, names=names, skiprows=start,
                 header=None, dtype=str)
for c in ["ra_deg", "dec_deg", "pmra", "pmdec", "pmra_err", "pmdec_err",
          "w1", "w2", "plx", "spt_num"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df["designation"] = df["designation"].str.strip()
df["spt"] = df["spt"].str.strip()
df.to_csv(OUT, index=False, encoding="utf-8-sig")
print(f"{len(df)} objets Honaker extraits -> {OUT}")
print(df[["designation", "ra_deg", "dec_deg", "pmra", "pmdec", "spt"]].head(5))
print("\nTypes spectraux:", df["spt"].value_counts().head(10).to_dict())
print("PM manquants:", df["pmra"].isna().sum(), "/", len(df))
