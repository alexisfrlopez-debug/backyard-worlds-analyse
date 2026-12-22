#!/usr/bin/env python3
"""Controle de nouveaute via SIMBAD (miroir Harvard) — 3e session, post-restauration CDS.

L'interface script de SIMBAD repond sur simbad.cfa.harvard.edu (Strasbourg
n'est pas encore restaure). On verifie par cone de 8" si les cibles clés du
projet sont connues de SIMBAD :
  1. les 28 candidates Y (W2-only, cibles du plan JWST) — recherche de
     contamination (galaxie ou quasar catalogué à quelques secondes d'arc) ;
  2. le top 10 des priorites spectroscopiques ;
  3. les candidates Gaia a cinematique rapide (v_tan > 100 km/s) ou RUWE > 1,4.

Sortie :
  download/donnees/byw_simbad_verifications.csv
"""
import re
import time
import urllib.parse
import urllib.request
from math import acos, cos, sin, radians, degrees

import pandas as pd

ROOT = "/home/z/my-project"
D = f"{ROOT}/download/donnees"
OUTCSV = f"{D}/byw_simbad_verifications.csv"
SIMBAD = "https://simbad.cfa.harvard.edu/simbad/sim-script"
RADIUS = 8          # secondes d'arc


def coords_from_name(nom):
    m = re.match(r"^J(\d{2})(\d{2})([\d.]+)([+\-])(\d{2})(\d{2})([\d.]+)$", str(nom).strip())
    if not m:
        return None, None
    ra = 15 * (float(m[1]) + float(m[2]) / 60 + float(m[3]) / 3600)
    dec = float(m[5]) + float(m[6]) / 60 + float(m[7]) / 3600
    if m[4] == "-":
        dec = -dec
    return ra, dec


def sep_arcsec(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = map(radians, (ra1, dec1, ra2, dec2))
    c = sin(d1) * sin(d2) + cos(d1) * cos(d2) * cos(a2 - a1)
    return degrees(acos(max(-1, min(1, c)))) * 3600


def simbad_cone(ra, dec, tries=3):
    """Cone search SIMBAD -> liste de dicts {main_id, ra, dec, otype, sp_type}."""
    script = ('format object "%MAIN_ID|%COO(d;A)|%COO(d;D)|%OTYPE|%SP_TYPE"\n'
              f"query coo {ra:.5f} {dec:+.5f} radius={RADIUS}s")
    for i in range(tries):
        try:
            data = urllib.parse.urlencode(
                {"output.format": "ASCII", "script": script}).encode()
            with urllib.request.urlopen(SIMBAD, data=data, timeout=30) as r:
                out = r.read().decode("utf-8", "replace")
            return out
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2)


def parse_simbad(out):
    """Extrait les lignes de donnees formatees ; [] si aucun objet."""
    if "::data::" not in out:
        return []
    corps = out.split("::data::", 1)[1]
    lignes = []
    for l in corps.splitlines():
        l = l.strip()
        if l.startswith("::") or not l:
            if lignes:
                break
            continue
        if "|" in l:
            lignes.append(l)
    objs = []
    for l in lignes:
        p = [x.strip() for x in l.split("|")]
        objs.append({"main_id": p[0], "ra": float(p[1]), "dec": float(p[2]),
                     "otype": p[3], "sp_type": p[4] if len(p) > 4 else ""})
    return objs


# ── Assemblage des cibles ────────────────────────────────────────────────────
cibles = []

ydf = pd.read_csv(f"{D}/byw_w2_only_candidates_Y_2026.csv", encoding="utf-8-sig")
for n in ydf["nom_catwise"]:
    cibles.append({"nom": n, "role": "candidate_Y"})

pdf = pd.read_csv(f"{D}/byw_priorites_spectroscopiques.csv", encoding="utf-8-sig")
for n in pdf.head(10)["nom"]:
    cibles.append({"nom": n, "role": "top_spectro"})

gdf = pd.read_csv(f"{D}/byw_gaia_dr3_parallaxes.csv", encoding="utf-8-sig")
sel = gdf[(gdf["parallax_3sigma"]) & ((gdf["vtan_gaia_km_s"] > 100) | (gdf["ruwe"] > 1.4))]
for _, r in sel.iterrows():
    role = ("cinematique_gaia" if r["vtan_gaia_km_s"] > 100 else "")
    if r["ruwe"] > 1.4:
        role = (role + "+ruwe_fort").lstrip("+")
    cibles.append({"nom": r["nom"], "role": role})

# deduplication en sommant les roles
by_nom = {}
for c in cibles:
    by_nom.setdefault(c["nom"], set()).add(c["role"])
cibles = [{"nom": n, "role": "+".join(sorted(rs))} for n, rs in by_nom.items()]
print(f"Cibles a verifier : {len(cibles)} "
      f"(28 Y + top 10 + Gaia cinematique/RUWE, dedupliquees)")

rows = []
n_connus = 0
for i, c in enumerate(cibles, 1):
    ra, dec = coords_from_name(c["nom"])
    out = simbad_cone(ra, dec)
    objs = parse_simbad(out)
    for o in objs:
        o["sep"] = sep_arcsec(ra, dec, o["ra"], o["dec"])
    objs.sort(key=lambda o: o["sep"])
    connus = "; ".join(
        f"{o['main_id']} ({o['otype']}"
        + (f", {o['sp_type']}" if o["sp_type"] else "") + f", {o['sep']:.1f}\")"
        for o in objs)
    rows.append({
        "nom": c["nom"], "role": c["role"], "ra_deg": ra, "dec_deg": dec,
        "rayon_recherche_arcsec": RADIUS,
        "nb_objets_simbad": len(objs),
        "simbad_proximite": connus or "aucun objet SIMBAD",
    })
    if objs:
        n_connus += 1
        print(f"  [{i:2d}/{len(cibles)}] {c['nom']} ({c['role']}) -> "
              f"{len(objs)} objet(s) : {connus[:90]}")
    if i % 10 == 0:
        print(f"  ... {i}/{len(cibles)} traites")
    time.sleep(0.35)

res = pd.DataFrame(rows)
res.to_csv(OUTCSV, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"\nCSV : {OUTCSV} ({len(res)} lignes)")
print(f"Cibles avec au moins un objet SIMBAD dans {RADIUS}\" : {n_connus}/{len(res)}")
y_rows = res[res["role"].str.contains("candidate_Y")]
print(f"  dont candidates Y : {int((y_rows['nb_objets_simbad'] > 0).sum())}/{len(y_rows)}")
