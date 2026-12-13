#!/usr/bin/env python3
"""Contrôle rapide des chiffres clés du catalogue BYW (cf. fiche REPRISE_PROJET.md, section 4).

Recalcule depuis les CSV nettoyés les grandeurs citées dans le rapport PDF :
    python3 scripts/verify_stats.py
Aucune dépendance autre que la bibliothèque standard (csv, json, statistics).
"""
import csv
import statistics as st
from collections import Counter

MAIN = "/home/z/my-project/download/donnees/byw_candidates_LT_2026.csv"
YONLY = "/home/z/my-project/download/donnees/byw_w2_only_candidates_Y_2026.csv"


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:  # BOM utf-8 dans l'entête
        rdr = csv.DictReader(fh)
        return list(rdr), rdr.fieldnames


def fl(v):
    """float() tolérant aux cellules vides / tirets / 'nan'."""
    if v is None:
        return None
    v = str(v).strip()
    if v in ("", "-", "\u2014", "nan", "None"):
        return None
    try:
        return float(v)
    except ValueError:
        return None


rows, cols = read_rows(MAIN)
print(f"[principal] {len(rows)} lignes x {len(cols)} colonnes")

# --- 1. Mouvement confirme --------------------------------------------------
conf = [r for r in rows if (r.get("mouvement_confirme") or "").strip().lower()
        in ("1", "true", "vrai", "oui", "y")]
print(f"mouvement_confirme : {len(conf)} OUI / {len(rows) - len(conf)} sans mouvement")

# --- 2. Repartition spectrale ------------------------------------------------
cls = Counter((r.get("classe") or "?").strip() for r in rows)
print("classes :", dict(cls))
spt = sorted(x for x in (fl(r.get("spt_num")) for r in rows) if x is not None)
if spt:
    print(f"spt_num : min={spt[0]:.0f} med={st.median(spt):.0f} max={spt[-1]:.0f} (n={len(spt)})")

# --- 3. Recoupement Gaia -----------------------------------------------------
g = [r for r in rows if fl(r.get("G_gaia")) is not None]
print(f"G_gaia present : {len(g)} ({100 * len(g) / len(rows):.1f} %)")

# --- 4. Distances (réconciliation des critères <= 25 pc) ---------------------
d = sorted(x for x in (fl(r.get("dist_est_pc")) for r in rows) if x is not None)
if d:
    print(f"dist_est_pc : n={len(d)} min={d[0]:.1f} med={st.median(d):.1f} "
          f"max={d[-1]:.0f} pc")
dj = sum(1 for r in rows if (fl(r.get("dist_J_pc")) or 9e9) <= 25)
dw = sum(1 for r in rows if (fl(r.get("dist_W2_pc")) or 9e9) <= 25)
djo = sum(1 for r in rows if (fl(r.get("dist_J_pc")) or 9e9) <= 25
          or (fl(r.get("dist_W2_pc")) or 9e9) <= 25)
de = sum(1 for r in rows if (fl(r.get("dist_est_pc")) or 9e9) <= 25)
print(f"<=25 pc : dist_J={dj} | dist_W2={dw} | J ou W2={djo} | dist_est={de}")

# --- 5. Decouvreurs ----------------------------------------------------------
r0 = rows[0]
print("exemple decouvreurs :", repr(r0.get("decouvreurs")),
      "| noms :", repr(r0.get("decouvreurs_noms"))[:120])
top = Counter()
for r in rows:
    noms = [x.strip() for x in (r.get("decouvreurs_noms") or "").replace(",", ";").split(";")
            if x.strip() and x.strip() not in ("-", "\u2014")]
    top.update(noms)
nd = [fl(r.get("n_decouvreurs")) or 0 for r in rows]
multi = sum(1 for x in nd if x >= 2)
print("top 5 decouvreurs :", top.most_common(5))
print(f">=2 decouvreurs : {multi} ({100 * multi / len(rows):.0f} %)")

# --- 6. Records cinematiques -------------------------------------------------
pm = [(fl(r.get("pm_total_mas_an")), r.get("nom"), fl(r.get("v_tan_km_s")),
       fl(r.get("dist_est_pc"))) for r in rows]
pm = [x for x in pm if x[0] is not None]
pm.sort(reverse=True)
print("max pm_total :", pm[0])
vt = [(fl(r.get("v_tan_km_s")), r.get("nom")) for r in rows]
vt = [x for x in vt if x[0] is not None]
vt.sort(reverse=True)
print("max v_tan :", vt[0])
pmt = [x for x in (fl(r.get("pm_total_mas_an")) for r in rows) if x is not None]
if pmt:
    print(f"pm_total : med={st.median(pmt):.1f} moy={sum(pmt) / len(pmt):.1f} mas/an "
          f"| >1000 mas/an : {sum(1 for x in pmt if x > 1000)}")
pmsig = [x for x in (fl(r.get("pm_signif_sigma")) for r in rows) if x is not None]
if pmsig:
    print(f"pm_signif_sigma : min={min(pmsig):.1f} med={st.median(pmsig):.1f} max={max(pmsig):.0f}")

# --- 7. Sources W2-only (candidats Y) ----------------------------------------
yrows, ycols = read_rows(YONLY)
print("[W2-only] colonnes :", " | ".join(ycols))
w = []
c_col = next((c for c in ycols if "couleur" in c.lower() and "w1" in c.lower()
              and "w2" in c.lower()), None)
if c_col:
    w = []
    for r in yrows:
        try:
            w.append(float(str(r.get(c_col) or "").strip().lstrip(">")))
        except ValueError:
            pass
else:
    for r in yrows:
        a, b = fl(r.get("W1")), fl(r.get("W2"))
        if a is not None and b is not None:
            w.append(a - b)
if yrows:
    if w:
        print(f"[W2-only] {len(yrows)} lignes | W1-W2 (limites basses) : "
              f"min={min(w):.2f} max={max(w):.2f}")
    else:
        print(f"[W2-only] {len(yrows)} lignes (W1/W2 absents)")

# --- 8. Section 10.5 : croisement des 22 parallaxes avec le classement -------
PLX = "/home/z/my-project/download/donnees/byw_gaia_dr3_parallaxes.csv"
CROISE = "/home/z/my-project/download/donnees/byw_parallaxes_classement_spt.csv"

plx_rows, _ = read_rows(PLX)
ok_plx = [r for r in plx_rows
          if (r.get("parallax_3sigma") or "").strip().lower() in ("1", "true", "vrai", "oui", "y")
          and not ((r.get("appariement_suspect") or "").strip().lower()
                   in ("1", "true", "vrai", "oui", "y"))]
print(f"\n[10.5] table parallaxes : {len(plx_rows)} lignes, "
      f"{len(ok_plx)} significatives (>= 3 sigma, appariement sain)")
assert len(plx_rows) == 24 and len(ok_plx) == 22, "attendu : 24 lignes dont 22 >= 3 sigma"

cr, _ = read_rows(CROISE)
prog = sum(1 for r in cr if fl(r["delta_rang"]) < 0)
recul = sum(1 for r in cr if fl(r["delta_rang"]) > 0)
stable = sum(1 for r in cr if fl(r["delta_rang"]) == 0)
ecarts = sorted(abs(fl(r["delta_rang"])) for r in cr)
print(f"[10.5] 22 ancrages : {prog} progressent / {recul} reculent / {stable} stables ; "
      f"écart médian {st.median(ecarts):.1f}, max {ecarts[-1]:.0f}")
assert (prog, recul, stable) == (15, 5, 2) and st.median(ecarts) == 2.5 \
    and ecarts[-1] == 16, "attendu : 15/5/2, médiane 2, max 16"
top100 = sum(1 for r in cr if min(fl(r["rang"]), fl(r["rang_avec_gaia"])) <= 100)
top500_av = sum(1 for r in cr if fl(r["rang"]) <= 500)
top500_ap = sum(1 for r in cr if fl(r["rang_avec_gaia"]) <= 500)
print(f"[10.5] top 100 avant/après : {top100} ; top 500 : {top500_av} -> {top500_ap}")
assert top100 == 0 and top500_av == 2 and top500_ap == 2

proches = [r for r in cr if fl(r["dist_gaia_pc"]) <= 120]
loin = [r for r in cr if fl(r["dist_gaia_pc"]) > 120]


def med(vals):
    return st.median(vals) if vals else None


mg_p = [fl(r["M_G"]) for r in proches]
mg_l = [fl(r["M_G"]) for r in loin]
vt_p = [fl(r["vtan_gaia_km_s"]) for r in proches]
vt_l = [fl(r["vtan_gaia_km_s"]) for r in loin]
rp_p = [fl(r["rapport_dist_phot_gaia"]) for r in proches]
rp_l = [fl(r["rapport_dist_phot_gaia"]) for r in loin]
rapides_l = sum(1 for r in loin if fl(r["vtan_gaia_km_s"]) > 100)
print(f"[10.5] proches (<= 120 pc) : {len(proches)} ; M_G méd {med(mg_p):.1f} "
      f"({min(mg_p):.1f}-{max(mg_p):.1f}) ; v_tan méd {med(vt_p):.0f} ; "
      f"rapport méd {med(rp_p):.2f}")
print(f"[10.5] lointaines (> 120 pc) : {len(loin)} ; M_G méd {med(mg_l):.1f} "
      f"({min(mg_l):.1f}-{max(mg_l):.1f}) ; v_tan méd {med(vt_l):.0f} ; "
      f"rapport méd {med(rp_l):.2f} ; rapides {rapides_l}/{len(loin)}")
assert len(proches) == 13 and len(loin) == 9
assert round(med(mg_p), 1) == 16.5 and round(med(mg_l), 1) == 14.2
assert round(med(vt_p)) == 12 and round(med(vt_l)) == 156
assert round(med(rp_p), 2) == 0.84 and round(med(rp_l), 2) == 0.44
assert rapides_l == 7

disc = sorted(r["nom"] for r in cr if fl(r["rapport_dist_phot_gaia"]) < 0.4)
l6 = next(r for r in cr if (r.get("type_spectral") or "").strip() == "L6")
print(f"[10.5] discordantes (rapport < 0,4) : {disc}")
assert disc == ["J011705.60-482856.9", "J144531.27+304107.3", "J213116.50-125010.1"]
print(f"[10.5] cas L6 {l6['nom']} : d_Gaia {fl(l6['dist_gaia_pc']):.0f} pc, "
      f"M_G {fl(l6['M_G']):.1f}, RUWE {fl(l6['ruwe']):.2f}")
assert fl(l6["M_G"]) < 14.1
print("[10.5] tous les chiffres de la section sont recalculés à l'identique — OK")
