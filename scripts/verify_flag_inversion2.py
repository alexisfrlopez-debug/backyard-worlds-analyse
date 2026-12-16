#!/usr/bin/env python3
"""Vérification décisive : jointure des 28 W2-only avec la Table 1 (pm_signif)."""
import re
import pandas as pd

BASE = "/home/z/my-project/repo_byw"

w2 = pd.read_csv(f"{BASE}/download/donnees/byw_w2_only_candidates_Y_2026.csv", encoding="utf-8-sig")
main_df = pd.read_csv(f"{BASE}/download/donnees/byw_candidates_LT_2026.csv", encoding="utf-8-sig")

# normaliser les noms (U+2212 minus vs hyphen)
def norm(s):
    return str(s).replace("−", "-").replace("–", "-").replace("\u2212", "-").strip()

w2["key"] = w2["nom_catwise"].map(norm)
main_df["key"] = main_df["nom"].map(norm)

print("=== w2s : extrait (colonne faible_mouvement) ===")
print(w2[["nom_catwise", "W2_mag", "faible_mouvement"]].to_string())

# --- extraire la table w2s LaTeX pour voir quelles lignes portent la note a
tex = open(f"{BASE}/data/schneider2026/main.tex", encoding="utf-8", errors="replace").read()
m = re.search(r"\\label\{tab:w2s\}.*?\\enddata", tex, re.S)
rows = []
if m:
    for line in m.group(0).split("\\\\"):
        mm = re.search(r"(J\d{6}\.\d{2}[$-]+ ?\d{6}\.\d)", line.replace("$-$", "-"))
        if mm:
            name = mm.group(1)
            has_note = bool(re.search(r"\\tablenotemark\{a\}", line))
            rows.append((norm(name), has_note))
w2s_tex = pd.DataFrame(rows, columns=["key", "note_a_latex"])
print("\n=== Table w2s LaTeX : lignes avec note a ===")
print(f"lignes parsées : {len(w2s_tex)}, avec note a : {w2s_tex['note_a_latex'].sum()}")

# --- jointure W2-only x Table 1
j = w2.merge(main_df[["key", "pm_total_mas_an", "pm_signif_sigma", "mouvement_confirme", "note", "dist_est_pc", "v_tan_km_s"]],
             on="key", how="left", indicator=True)
print("\n=== Jointure 28 W2-only x Table 1 ===")
print(j["_merge"].value_counts().to_string())

jn = j.merge(w2s_tex, on="key", how="left")
cols = ["nom_catwise", "faible_mouvement", "note_a_latex", "pm_total_mas_an", "pm_signif_sigma", "mouvement_confirme", "note"]
print("\n=== Détail par cible (ordre W2-only) ===")
print(jn[cols].to_string(index=False))

print("\n=== Bilan ===")
ok = j[j["pm_signif_sigma"].notna()]
print(f"W2-only présentes dans Table 1 : {len(ok)}/28")
print(f"  dont pm_signif >= 3 sigma : {(ok['pm_signif_sigma'] >= 3).sum()}")
print(f"  dont pm_signif < 3 sigma  : {(ok['pm_signif_sigma'] < 3).sum()}")
print(f"  absentes de Table 1        : {(j['pm_signif_sigma'].isna()).sum()}")
print(f"note_a_latex TRUE  : {jn['note_a_latex'].sum()} ; faible_mouvement TRUE : {jn['faible_mouvement'].sum()}")
print(f"note=2 (pm<3sigma) : {(jn['note'] == 2).sum()}")

# --- les deux cas témoins de l'évaluateur
print("\n=== Cas témoins de l'évaluateur ===")
for nom in ["J205435.40-582143.6", "J232218.67-790754.9"]:
    r = jn[jn["key"] == nom]
    if len(r):
        print(r[cols].to_string(index=False))
    else:
        print(f"{nom} : ABSENTE du CSV W2-only")

sn = pd.read_csv(f"{BASE}/download/donnees/byw_sous_naines_candidates.csv", encoding="utf-8-sig")
print("\n=== CSV sous-naines : présence des deux témoins ===")
print(sn[sn.apply(lambda r: norm(r.get("nom", r.get("nom_catwise", ""))) in
                  ("J205435.40-582143.6", "J232218.67-790754.9"), axis=1)].to_string(index=False))
