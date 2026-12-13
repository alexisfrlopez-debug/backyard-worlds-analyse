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
