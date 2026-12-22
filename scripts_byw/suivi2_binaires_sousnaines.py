#!/usr/bin/env python3
"""Piste 2 (fiche §7.2) — Sous-échantillons : systèmes co-mobiles, candidates
binaires et candidates sous-naines.

A. Parse les tables `table:comovers1` (28 systèmes à primaire plus massif) et
   `table:comovers2` (9 candidates binaires UCD) du source LaTeX du papier
   (data/schneider2026/main.tex), apparie les composantes CWISE au catalogue
   BYW 2026 et écrit download/donnees/byw_compagnons_binaires.csv.
   Cas documenté au § 4.2 du papier : Gaia DR3 1080989465348498816 est un
   second primaire possible du système ATO J119.4548+55.4544 (géré ici).
B. Sélectionne les candidates sous-naines par cinématique (v_tan > 200 km/s,
   signature disque épais/halo) et écrit
   download/donnees/byw_sous_naines_candidates.csv.
C. Figure 10 : download/graphiques/10_sous_naines_et_binaires.png.
"""
import os
import re

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = "/home/z/my-project"
TEX = f"{ROOT}/data/schneider2026/main.tex"
CSV = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
OUT1 = f"{ROOT}/download/donnees/byw_compagnons_binaires.csv"
OUT2 = f"{ROOT}/download/donnees/byw_sous_naines_candidates.csv"
OUTPNG = f"{ROOT}/download/graphiques/10_sous_naines_et_binaires.png"

C_BLUE, C_ORANGE = "#0077BB", "#EE7733"
G900, G700, G500, G400, G300, G200 = "#111827", "#374151", "#6B7280", "#9CA3AF", "#D1D5DB", "#E5E7EB"

plt.rcParams.update({
    "font.sans-serif": ["DejaVu Sans"],
    "axes.unicode_minus": False,
    "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": G300, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "xtick.major.size": 0, "ytick.major.size": 0,
    "xtick.labelsize": 10, "ytick.labelsize": 10,
    "axes.labelsize": 11, "axes.titlesize": 14.5,
    "axes.titleweight": "bold", "axes.titlepad": 12,
    "legend.frameon": False, "legend.fontsize": 10,
    "figure.dpi": 200, "savefig.dpi": 200,
    "savefig.facecolor": "#FFFFFF", "savefig.pad_inches": 0.3,
})

SPT_TICKS = [10, 14, 18, 22, 26, 30]
SPT_LABELS = ["L0", "L4", "L8", "T2", "T6", "Y0"]


def norm_name(s):
    s = str(s).strip().upper().replace("−", "-").replace("$-$", "-")
    s = re.sub(r"\s+", "", s)
    m = re.search(r"J(?=\d)", s)
    if m:
        s = s[m.start():]
    s = re.sub(r"(?<=[\d.])[A-Z]{1,2}$", "", s)
    return s


def clean_name(c):
    c = re.sub(r"\\tablenotemark\{[a-z]\}", "", c)
    c = c.replace("$-$", "-").replace("−", "-").replace("~", " ")
    return re.sub(r"\s+", " ", c).strip()


def first_float(cell):
    m = re.search(r"[-+]?\d+\.?\d*",
                  cell.replace("$\\pm$", " ").replace("\\dots", ""))
    return float(m.group()) if m else None


tex = open(TEX, encoding="utf-8").read()


def table_rows(label):
    i = tex.index(label)
    j = tex.index("\\enddata", i)
    block = tex[i:j]
    a = block.index("\\startdata") + len("\\startdata")
    rows = []
    for raw in re.split(r"\\\\\s*(?:\\hline)?", block[a:]):
        if "&" in raw:
            rows.append([c.strip() for c in raw.split("&")])
    return rows


# ── A. Table des systèmes co-mobiles ────────────────────────────────────────
rows1 = table_rows("\\label{table:comovers1}")
systems, primaries, spt_prim, mu_prim_last = [], [], None, None
for cells in rows1:
    name = clean_name(cells[0])
    if not name:
        continue
    if name.startswith("CWISE"):
        systems.append({
            "primaire": " + ".join(primaries) if primaries else "?",
            "compagnon": name,
            "spt_primaire": (spt_prim or "?").strip("[]"),
            "mu_prim": mu_prim_last,
        })
        primaries, spt_prim, mu_prim_last = [], None, None
    else:
        # Cas documenté : second primaire du système précédent (§ 4.2 du papier)
        if name == "Gaia DR3 1080989465348498816" and systems:
            systems[-1]["primaire"] += " + " + name
            continue
        primaries.append(name)
        if spt_prim is None:
            spt_prim = clean_name(cells[4])
        mu_prim_last = (first_float(cells[6]), first_float(cells[7]))
print(f"comovers1 : {len(systems)} compagnons CWISE parsés (attendu : 28)")

rows2 = table_rows("\\label{table:comovers2}")
names2 = [clean_name(c[0]) for c in rows2 if clean_name(c[0])]
pairs2 = [(names2[i], names2[i + 1]) for i in range(0, len(names2) - 1, 2)]
print(f"comovers2 : {len(pairs2)} paires candidates binaires (attendu : 9)")

df = pd.read_csv(CSV, encoding="utf-8-sig")
dfx = df.copy()
dfx["k"] = dfx["nom"].map(norm_name)
dfx = dfx.drop_duplicates("k").set_index("k")

BASE = ["type_spectral", "spt_num", "dist_est_pc", "pm_total_mas_an",
        "v_tan_km_s", "W2", "couleur_W1_W2", "G_gaia", "decouvreurs_noms"]


def row_for(nom):
    k = norm_name(nom)
    if k in dfx.index:
        r = dfx.loc[k]
        return {c: r[c] for c in BASE} | {"present": "oui"}
    return {c: None for c in BASE} | {"present": "non"}


out = []
for sys_ in systems:
    d = row_for(sys_["compagnon"])
    out.append({
        "origine": "comovers1", "nom": sys_["compagnon"],
        "role": f"compagnon UCD de {sys_['primaire']}",
        "primaire_ou_composante": sys_["primaire"],
        "spt_primaire": sys_["spt_primaire"],
        "mu_alpha_primaire": sys_["mu_prim"][0] if sys_["mu_prim"] else None,
        "mu_delta_primaire": sys_["mu_prim"][1] if sys_["mu_prim"] else None,
        "pm_alpha": None, **d})
for a, b in pairs2:
    for x, other in ((a, b), (b, a)):
        d = row_for(x)
        out.append({
            "origine": "comovers2", "nom": x,
            "role": f"composante de la candidate binaire {other}",
            "primaire_ou_composante": other, "spt_primaire": None,
            "mu_alpha_primaire": None, "mu_delta_primaire": None,
            "pm_alpha": None, **d})

comp = pd.DataFrame(out)
comp = comp[["origine", "nom", "role", "primaire_ou_composante", "spt_primaire",
             "present"] + BASE + ["mu_alpha_primaire", "mu_delta_primaire"]]
comp.to_csv(OUT1, index=False, encoding="utf-8-sig", float_format="%.4f")
n1 = int((comp.query("origine == 'comovers1'")["present"] == "oui").sum())
n2 = int((comp.query("origine == 'comovers2'")["present"] == "oui").sum())
print(f"Compagnons co-mobiles trouvés dans le catalogue : {n1}/28")
print(f"Composantes des binaires candidates trouvées : {n2}/{len(pairs2) * 2}")
print(f"CSV : {OUT1}")

# ── B. Candidates sous-naines (cinématique) ─────────────────────────────────
mv = df[df["mouvement_confirme"] & df["v_tan_km_s"].notna()].copy()
sel = mv[mv["v_tan_km_s"] > 200].sort_values("v_tan_km_s", ascending=False)
cols2 = ["nom", "type_spectral", "spt_num", "dist_est_pc", "pm_total_mas_an",
         "v_tan_km_s", "pm_signif_sigma", "couleur_W1_W2", "couleur_J_W2", "W2",
         "G_gaia", "decouvreurs_noms"]
sel[cols2].to_csv(OUT2, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"Sous-naines candidates (v_tan > 200 km/s) : {len(sel)} "
      f"| > 300 km/s : {int((sel['v_tan_km_s'] > 300).sum())}")
for _, r in sel.head(8).iterrows():
    print(f"  {r.nom:<22} {r.type_spectral:<5} v_tan={r.v_tan_km_s:6.1f} km/s"
          f"  mu={r.pm_total_mas_an:7.1f}  d={r.dist_est_pc:5.1f} pc"
          f"  W1-W2={r.couleur_W1_W2 if pd.notna(r.couleur_W1_W2) else float('nan'):.2f}")
print(f"CSV : {OUT2}")

# ── C. Figure 10 ────────────────────────────────────────────────────────────
fig, (ax1, ax2, ax3) = plt.subplots(
    1, 3, figsize=(10.9, 5.6), constrained_layout=True,
    gridspec_kw={"width_ratios": [1, 1.1, 1.15]})

bins = np.arange(0, 975, 25)
ax1.hist(mv["v_tan_km_s"].clip(upper=950), bins=bins, color=C_BLUE,
         edgecolor="white", linewidth=0.4)
ax1.set_yscale("log")
ax1.axvline(200, color=G700, ls="--", lw=1)
ymax = ax1.get_ylim()[1]
ax1.text(212, ymax * 0.45, f"v_tan > 200 km/s\n{len(sel)} candidates",
         fontsize=10, color=G700)
ax1.set_xlabel("Vitesse tangentielle (km/s)")
ax1.set_ylabel("Nombre de sources (échelle log)")
ax1.set_title("Cinématique du catalogue", loc="left")

ok = mv.dropna(subset=["spt_num", "couleur_W1_W2"])
selok = sel.dropna(subset=["spt_num", "couleur_W1_W2"])
ax2.scatter(ok["spt_num"], ok["couleur_W1_W2"], s=6, color=G300, alpha=0.45,
            linewidths=0, label=f"Candidates ({len(ok)})".replace(",", " "))
ax2.scatter(selok["spt_num"], selok["couleur_W1_W2"], s=32, color=C_ORANGE,
            edgecolor=G900, linewidths=0.5, zorder=4,
            label=f"Sous-naines ({len(selok)}/{len(sel)})")
ax2.set_xticks(SPT_TICKS)
ax2.set_xticklabels(SPT_LABELS)
ax2.set_xlim(9.5, 30.5)
ax2.set_ylim(-0.2, 4.8)   # marge haute vide pour la légende (max des données : 3,61)
ax2.set_xlabel("Type spectral photométrique")
ax2.set_ylabel("Couleur W1−W2 (mag)")
ax2.set_title("Sous-naines : couleur atypique", loc="left")
rec = mv[mv["nom"] == "J133928.30-513546.8"]
if len(rec):
    ax2.annotate("J133928.30−513546.8\nW1−W2 = 1,30 (T3.5)",
                 xy=(rec["spt_num"].iloc[0], rec["couleur_W1_W2"].iloc[0]),
                 xytext=(28.3, 0.35), ha="right", fontsize=10, color=G700,
                 arrowprops=dict(arrowstyle="-", color=G500, lw=0.7))
ax2.legend(loc="upper center", ncol=2)

n_lines = 0
for sys_ in systems:
    d = dfx.loc[norm_name(sys_["compagnon"])] \
        if norm_name(sys_["compagnon"]) in dfx.index else None
    if d is None or not sys_["mu_prim"] or pd.isna(d["pm_ra_mas_an"]):
        continue
    pa, pd_ = sys_["mu_prim"]
    ca, cd = d["pm_ra_mas_an"], d["pm_dec_mas_an"]
    ax3.plot([pa, ca], [pd_, cd], color=G300, lw=0.9, zorder=2)
    ax3.scatter([pa], [pd_], marker="D", s=26, color=C_BLUE, edgecolor=G900,
                linewidths=0.4, zorder=4)
    ax3.scatter([ca], [cd], s=26, color=C_ORANGE, edgecolor=G900,
                linewidths=0.4, zorder=5)
    n_lines += 1
allx = [x for s_ in systems if s_["mu_prim"] for x in s_["mu_prim"]]
ally = [y for s_ in systems if s_["mu_prim"] for y in s_["mu_prim"]]
for k_ in [norm_name(s_["compagnon"]) for s_ in systems]:
    if k_ in dfx.index:
        allx.append(dfx.loc[k_, "pm_ra_mas_an"])
        ally.append(dfx.loc[k_, "pm_dec_mas_an"])
lim = max(abs(np.nanmin(allx)), abs(np.nanmax(allx)),
          abs(np.nanmin(ally)), abs(np.nanmax(ally)))
ax3.set_xlim(-lim * 1.35, lim * 1.35)
ax3.set_ylim(-lim * 1.35, lim * 1.35)
ax3.axhline(0, color=G200, lw=0.6)
ax3.axvline(0, color=G200, lw=0.6)
ax3.set_xlabel("µα (mas/an)")
ax3.set_ylabel("µδ (mas/an)")
ax3.set_title(f"Systèmes co-mobiles ({n_lines})", loc="left")
ax3.legend(handles=[
    Line2D([], [], marker="D", ls="", color=C_BLUE, label="Primaire (littérature)"),
    Line2D([], [], marker="o", ls="", color=C_ORANGE, label="Compagnon CWISE (BYW)")],
    loc="lower right")

fig.suptitle("Sous-échantillons BYW 2026 — sous-naines candidates et systèmes multiples",
             x=0.02, ha="left", fontsize=14.5, fontweight="bold", color=G900)
fig.savefig(OUTPNG, dpi=200, facecolor="white")
plt.close(fig)
print(f"Figure : {OUTPNG} ({os.path.getsize(OUTPNG) / 1024:.0f} Ko)")
