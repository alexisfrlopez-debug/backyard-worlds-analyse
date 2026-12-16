#!/usr/bin/env python3
"""Tour 18 — Integration des 10 nouvelles ancrages DR4 au classement.

Reutilise la methode corrigee du tour 17 : substitution des distances Gaia
PAR NOM (jamais par index). Les 10 ancrages >= 3 sigma du balayage du tour 18
s'ajoutent aux 120 du tour 9 -> 130 ancrages. Le classement des 3 006
candidates (moyenne des rangs centiles : distance, PM, W2) est recalcule et
compare avant/apres.

Sorties :
  download/donnees/byw_parallaxes_classement_spt.csv   (mis a jour : 130 ancrages)
  download/graphiques/13_parallaxes_classement.png      (regeneree)
  download/graphiques/20_dr4_balayage_complet.png      (figure 20 nouvelle)
  data/tour18_classement_130.json
"""
import json

import numpy as np
import pandas as pd

ROOT = "/home/z/my-project"
CSV_MAIN = f"{ROOT}/download/donnees/byw_candidates_LT_2026.csv"
CSV_T9 = f"{ROOT}/download/donnees/byw_gaia_dr4_parallaxes.csv"
CSV_T18 = f"{ROOT}/download/donnees/byw_gaia_dr4_balayage_complet.csv"
CSV_OUT = f"{ROOT}/download/donnees/byw_parallaxes_classement_spt.csv"
PNG_13 = f"{ROOT}/download/graphiques/13_parallaxes_classement.png"
PNG_20 = f"{ROOT}/download/graphiques/20_dr4_balayage_complet.png"
JSON = f"{ROOT}/data/tour18_classement_130.json"

C_L, C_T, C_ANC = "#0077BB", "#EE7733", "#009988"

# ---------------------------------------------------------------------------
# 1) construire la table des 130 ancrages (120 tour 9 + 10 tour 18)
# ---------------------------------------------------------------------------
df = pd.read_csv(CSV_MAIN, encoding="utf-8-sig")
conf = df[df["mouvement_confirme"] == True].copy()          # noqa: E712

anc9 = pd.read_csv(CSV_T9, encoding="utf-8-sig")
anc9 = anc9[anc9["snr_parallax"] >= 3]
bal18 = pd.read_csv(CSV_T18, encoding="utf-8-sig")
anc18 = bal18[(bal18["ancre_validee"] == True)              # noqa: E712
              & (bal18["snr_parallax"] >= 3)].copy()

cols = ["nom", "dist_gaia_pc", "e_parallax_mas", "snr_parallax",
        "parallax_corr_mas"]
a9 = anc9[cols].copy()
a18 = anc18[cols].copy()
anc = pd.concat([a9, a18], ignore_index=True)
assert anc["nom"].is_unique, "doublon de noms entre tour 9 et 18"
print(f"Anchrages DR4 >= 3 sigma : {len(anc)} (120 t9 + {len(a18)} t18)")

dist_gaia = anc.set_index("nom")["dist_gaia_pc"]

# ---------------------------------------------------------------------------
# 2) classement : moyenne des rangs centiles sur les 3 006 confirmees
#    (methode du tour 6/suivi1, reutilisee au tour 9)
# ---------------------------------------------------------------------------
def classement(d):
    r_dist = d.rank(pct=True)
    r_pm = conf["pm_total_mas_an"].rank(pct=True)
    r_w2 = (-conf["W2"]).rank(pct=True)      # plus brillant = mieux
    return (r_dist + r_pm + r_w2) / 3.0

score_avant = classement(conf["dist_est_pc"])
conf["rang_avant"] = score_avant.rank(ascending=False).astype(int)

dist_sub = conf["nom"].map(dist_gaia)
n_sub = int(dist_sub.notna().sum())
d_apres = conf["dist_est_pc"].where(dist_sub.isna(), dist_sub)
score_apres = classement(d_apres)
conf["rang_apres"] = score_apres.rank(ascending=False).astype(int)

dr = conf["rang_apres"] - conf["rang_avant"]
sub = conf[dist_sub.notna()]
dsub = (sub["rang_apres"] - sub["rang_avant"])
progressent = int((dsub > 0).sum())       # rang plus petit = mieux ; APRES < AVANT = progresse
reculent = int((dsub < 0).sum())
stables = int((dsub == 0).sum())

# convention coherent avec tour 17 (86 reculent / 33 progressent) :
# "progressent" = rang apres PLUS PETIT
progressent = int((dsub < 0).sum())
reculent = int((dsub > 0).sum())

med = float(dsub.abs().median())
mx = sub.loc[(sub["rang_apres"] - sub["rang_avant"]).abs().idxmax()]
print(f"Anchages substitues : {n_sub}")
print(f"progressent {progressent} / reculent {reculent} / stables {stables} ; "
      f"mediane |dRang| {med:.1f} ; max {mx['nom']} "
      f"{mx['rang_avant']} -> {mx['rang_apres']}")
top100_avant = set(conf.nsmallest(100, "rang_avant")["nom"])
top100_apres = set(conf.nsmallest(100, "rang_apres")["nom"])
print("top 100 : ancrages", len(top100_avant & set(anc['nom'])), "->",
      len(top100_apres & set(anc['nom'])))

# ---------------------------------------------------------------------------
# 3) table complete des 130 ancrages (meme format que le CSV existant)
# ---------------------------------------------------------------------------
old = pd.read_csv(CSV_OUT, encoding="utf-8-sig")
print("CSV existant :", len(old), "lignes")

merged = old.set_index("nom")
# idempotence : ne concatener que les ancrages absentes du CSV existant
deja = set(merged.index)
new_rows = []
for r in anc18.itertuples():
    if r.nom in deja:
        continue          # deja integree par une execution precedente
    cat = df[df["nom"] == r.nom].iloc[0]
    d_g = float(r.dist_gaia_pc)
    M_G = float(r.gaia_G) - 5 * (np.log10(d_g) - 1)
    v_tan = 4.74 * float(cat.pm_total_mas_an) * d_g / 1000.0
    new_rows.append({
        "nom": r.nom, "type_spectral": cat.type_spectral,
        "spt_num": cat.spt_num,
        "dist_est_pc": cat.dist_est_pc, "dist_gaia_pc": d_g,
        "e_dist_gaia_pc": float(r.e_parallax_mas) / float(r.parallax_corr_mas) * d_g,
        "rapport_phot_gaia": float(cat.dist_est_pc) / d_g,
        "M_G": M_G, "v_tan_km_s": v_tan,
        "snr_parallax": r.snr_parallax, "ruwe": r.ruwe,
        "unreliable_astrometry": r.unreliable_astrometry,
        "rang_avant": int(cat_rang_avant := conf.loc[conf['nom'] == r.nom, 'rang_avant'].iloc[0]),
        "rang_apres": int(conf.loc[conf['nom'] == r.nom, 'rang_apres'].iloc[0]),
        "drapeau": "nouveau_tour18",
    })
newdf = pd.DataFrame(new_rows)
if len(newdf):
    allanc = pd.concat([merged.reset_index(), newdf], ignore_index=True)
else:
    allanc = merged.reset_index()
allanc = allanc.drop_duplicates(subset="nom", keep="first")
allanc.to_csv(CSV_OUT, index=False, encoding="utf-8-sig", float_format="%.4f")
print(f"CSV {'complété' if len(newdf) else 'inchangé'} : {len(allanc)} lignes")

stats = {
    "ancrages_total": int(len(anc)),
    "nouveaux_tour18": int(len(anc18)),
    "substitues": n_sub,
    "progressent": progressent, "reculent": reculent, "stables": stables,
    "mediane_absdrang": med,
    "max_drang": {"nom": mx["nom"], "avant": int(mx["rang_avant"]),
                  "apres": int(mx["rang_apres"])},
    "top100_ancrages": [len(top100_avant & set(anc['nom'])),
                        len(top100_apres & set(anc['nom']))],
    "horodatage": "2026-12-16",
}
with open(JSON, "w", encoding="utf-8") as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)
print("JSON :", JSON)

# ---------------------------------------------------------------------------
# 4) figure 20 : le balayage en deux panneaux
# ---------------------------------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/truetype/chinese/NotoSansSC-Regular.ttf')
fm.fontManager.addfont('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
import matplotlib.pyplot as plt
plt.rcParams.update({"font.sans-serif": ["DejaVu Sans"], "axes.unicode_minus": False,
                     "figure.facecolor": "#FFFFFF", "axes.facecolor": "#FFFFFF",
                     "axes.edgecolor": "#D1D5DB", "axes.linewidth": 0.8,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "xtick.labelsize": 9.5, "ytick.labelsize": 9.5,
                     "axes.labelsize": 10.5, "axes.titlesize": 11.0,
                     "axes.titleweight": "bold", "axes.titlepad": 10,
                     "legend.frameon": False, "legend.fontsize": 9,
                     "figure.dpi": 200, "savefig.dpi": 200,
                     "savefig.facecolor": "#FFFFFF", "savefig.pad_inches": 0.3})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.4), constrained_layout=True)

# panneau 1 : statut des 2 915 balayees
cats = ["sans\ncontrepartie", "fortuite\n(PM incohérent)", "ancre\nPM cohérent",
        "dont ≥ 3σ\nutilisé"]
vals = [2915 - 96, 78, 16, 10]
bars = ax1.bar(range(4), vals, color=["#9CA3AF", "#EE7733", "#009988", "#0077BB"],
               width=0.65)
for b, v in zip(bars, vals):
    ax1.text(b.get_x() + b.get_width() / 2, v + 40, str(v), ha="center",
             fontsize=10, fontweight="bold")
ax1.set_xticks(range(4))
ax1.set_xticklabels(cats, fontsize=8.5)
ax1.set_ylabel("candidates")
ax1.set_ylim(0, 3100)
ax1.set_title("Balayage DR4 des 2 915 restantes")

# panneau 2 : rapport d phot / d Gaia des nouvelles ancrages >= 3 sigma vs tour 9
s3 = anc18[anc18["snr_parallax"] >= 3]
rap18 = (s3["dist_est_pc"] / s3["dist_gaia_pc"]).to_numpy()
rap9 = (anc9["dist_est_pc"] / anc9["dist_gaia_pc"]).to_numpy()
rap9_proche = rap9[anc9["dist_gaia_pc"].to_numpy() <= 120]
ax2.scatter(np.random.default_rng(20261216).normal(0, 0.05, len(rap9_proche)),
            rap9_proche, s=14, alpha=0.45, color="#9CA3AF",
            label=f"tour 9 proches ≤120 pc (n={len(rap9_proche)})")
ax2.scatter(np.ones(len(rap18)) * 1, rap18, s=42, color="#0077BB",
            edgecolor="white", linewidth=0.6, zorder=3,
            label=f"tour 18 nouvelles ≥3σ (n={len(rap18)})")
ax2.axhline(1.0, color="#374151", lw=0.8, ls="--")
med18 = float(np.median(rap18))
ax2.axhline(med18, color="#0077BB", lw=1.0, ls=":")
ax2.text(1.35, med18, f"méd. {med18:.2f}", fontsize=8.5, color="#0077BB",
         va="bottom", ha="right")
ax2.set_xticks([0, 1])
ax2.set_xticklabels(["tour 9", "tour 18"])
ax2.set_ylabel("d phot. / d Gaia")
ax2.set_ylim(0, 2.2)
ax2.legend(loc="upper left", fontsize=8)
ax2.set_title("Rapport d phot. / d Gaia")

fig.legend(loc="outside lower center", ncols=1)
fig.savefig(PNG_20, dpi=200, facecolor="white")
print("PNG :", PNG_20)

# ---------------------------------------------------------------------------
# 5) regenerer la figure 13 avec les 130 ancrages (meme gabarit)
# ---------------------------------------------------------------------------
fig2, (b1, b2) = plt.subplots(1, 2, figsize=(10.4, 4.4), constrained_layout=True)
mg = allanc["rapport_phot_gaia"].to_numpy(dtype=float)
dg = allanc["dist_gaia_pc"].to_numpy(dtype=float)
proche = dg <= 120
b1.scatter(dg[proche], mg[proche], s=16, alpha=0.6, color="#0077BB",
           label=f"≤ 120 pc (n={proche.sum()})")
b1.scatter(dg[~proche], mg[~proche], s=16, alpha=0.6, color="#EE7733",
           label=f"> 120 pc (n={(~proche).sum()})")
b1.axhline(1.0, color="#374151", lw=0.8, ls="--")
b1.axvline(120, color="#9CA3AF", lw=0.8, ls=":")
b1.set_xlabel("d Gaia (pc)")
b1.set_ylabel("d phot. / d Gaia")
b1.set_xscale("log")
b1.legend(fontsize=8)
b1.set_title(f"130 ancrages DR4 ≥ 3σ (tours 9 + 18)")

dsub2 = allanc["rang_apres"] - allanc["rang_avant"]
b2.hist(dsub2.dropna(), bins=40, color="#6B7280")
b2.axvline(0, color="#374151", lw=0.8)
b2.set_xlabel("Δrang (après − avant substitution Gaia)")
b2.set_ylabel("ancrages")
b2.set_yscale("log")
b2.set_title("Impact sur le classement (substitution par nom)")

fig2.savefig(PNG_13, dpi=200, facecolor="white")
print("PNG regenere :", PNG_13)
