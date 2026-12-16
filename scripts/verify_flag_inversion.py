#!/usr/bin/env python3
"""Vérification de l'allégation d'inversion du drapeau de mouvement propre des 28 candidates Y.

Allégation de l'évaluateur :
  - le rapport/proposition disent « 7/28 avec mesure (faible), 21/28 sans mesure » ;
  - la vérité serait « 7 mesures faibles (<3 sigma), 21 confirmées (>=3 sigma), incluses dans
    les 3 006 », preuve : J205435.40+582143.6 (9.0 sigma) et J232218.67-790754.9 (4.0 sigma)
    étiquetées « mouvement non mesuré » dans le plan JWST.

On vérifie directement :
  1. la table w2s du main.tex (colonne note) ;
  2. l'appartenance des 28 W2-only à la Table 1 (pm_signif) ;
  3. le contenu des CSV du projet (w2_only, cycle7_plan, sous_naines).
"""
import re
import pandas as pd

BASE = "/home/z/my-project/repo_byw"

tex = open(f"{BASE}/data/schneider2026/main.tex", encoding="utf-8", errors="replace").read()

print("=== 1. Occurrences de 'w2s' dans main.tex ===")
for mm in list(re.finditer(r"w2s", tex))[:6]:
    s = max(0, mm.start() - 150)
    ctx = tex[s:mm.end() + 200].replace("\n", " ")
    print("  ...", ctx[:320], "...")
    print()

print("=== 2. Notes « Low proper motion » dans main.tex ===")
for pat in ["Low proper motion", "low proper motion", "proper motion significance"]:
    hits = list(re.finditer(re.escape(pat), tex))
    print(f"[{pat}] {len(hits)} occurrence(s)")
    for mm in hits[:4]:
        s = max(0, mm.start() - 200)
        ctx = tex[s:mm.end() + 300].replace("\n", " ")
        print("   ...", ctx[:480], "...")
        print()

print("=== 3. CSV W2-only (28 candidates Y) ===")
w2 = pd.read_csv(f"{BASE}/download/donnees/byw_w2_only_candidates_Y_2026.csv", encoding="utf-8-sig")
print("colonnes:", list(w2.columns))
print("nb lignes:", len(w2))

print("\n=== 4. CSV principal (Table 1 parsée) ===")
main_df = pd.read_csv(f"{BASE}/download/donnees/byw_candidates_LT_2026.csv", encoding="utf-8-sig")
print("colonnes:", list(main_df.columns))
print("nb lignes:", len(main_df))
