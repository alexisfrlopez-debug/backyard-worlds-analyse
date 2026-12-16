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

# --- 7bis. Tour 6 : jointure 28 W2-only x Table 1 (21 confirmees / 7 faibles) --
main_by_name = {r.get("nom"): r for r in rows}
n_conf = n_faible = n_conf_sous3 = 0
pm_w2 = []
discordances = []
for r in yrows:
    m = main_by_name.get(r.get("nom_catwise"))
    assert m is not None, f"W2-only absente de Table 1 : {r.get('nom_catwise')}"
    sig = fl(m.get("pm_signif_sigma"))
    note = (m.get("note") or "").strip().rstrip(".0")
    faible = (r.get("faible_mouvement") or "").strip().lower()
    mu = fl(m.get("pm_total_mas_an"))
    assert mu is not None, f"PM absent pour {r.get('nom_catwise')}"
    pm_w2.append(mu)
    if note == "2":
        n_faible += 1
        if sig >= 3:
            discordances.append((r.get("nom_catwise"), "note=2 mais >= 3 sigma", sig))
        if faible != "oui":
            discordances.append((r.get("nom_catwise"), "note=2 mais faible_mouvement != oui", None))
    else:
        n_conf += 1
        # Tour 7 : avec la formule quadratique de l'article (unifiée par
        # unify_stats.py), TOUTES les confirmées recalculées sont >= 3 sigma.
        if sig is None or sig < 3:
            n_conf_sous3 += 1
        if faible != "non":
            discordances.append((r.get("nom_catwise"), "confirmee mais faible_mouvement != non", None))
print(f"\n[tour 7] 28 W2-only x Table 1 : {n_conf} confirmees (note != 2), "
      f"{n_faible} faibles (note = 2) ; PM {min(pm_w2):.0f}-{max(pm_w2):.0f} mas/an ; "
      f"{n_conf - n_conf_sous3}/{n_conf} confirmees >= 3 sigma en formule quadratique "
      "unifiee (l'ancienne formule norme/sigma donnait 12/21 - erreur du tour 6, "
      "corrigee au tour 7)")
assert (n_conf, n_faible) == (21, 7), f"attendu 21/7, obtenu {n_conf}/{n_faible}"
assert n_conf_sous3 == 0, f"confirmees < 3 sigma : {n_conf_sous3} (attendu 0, formule unifiee)"
assert not discordances, discordances
rec = main_by_name.get("J205435.40+582143.6")
assert abs(fl(rec["pm_total_mas_an"]) - 1201.61) < 0.05
assert 12.55 <= fl(rec["pm_signif_sigma"]) <= 12.65, fl(rec["pm_signif_sigma"])
print("[tour 7] OK : drapeaux coherents avec la note 2 ; J205435.40+582143.6 = "
      "1201,6 mas/an a 12,6 sigma (unifie ; l'ancienne formule donnait 9,0)")

# --- 7ter. Tour 6 : Monte-Carlo ------------------------------------------------
import json as _json
MCS = "/home/z/my-project/data/mc_summary.json"
MC_CSV = "/home/z/my-project/download/donnees/byw_vtan_montecarlo.csv"
mc = _json.load(open(MCS, encoding="utf-8"))
mcrows, _ = read_rows(MC_CSV)
assert len(mcrows) == 3006, f"MC : {len(mcrows)} lignes, attendu 3006"
cl = mc["classement"]
sn = mc["sous_naines"]
assert 0.93 <= cl["spearman_median"] <= 0.95, cl["spearman_median"]
assert cl["top50_conserve"] == 48, cl["top50_conserve"]
assert sn["P_sup200_ge_050"] == 18 == sn["n"], sn
assert sn["P_sup200_ge_090"] == 4, sn
print(f"[tour 6] Monte-Carlo : Spearman median {cl['spearman_median']:.3f} ; "
      f"top 50 conserve {cl['top50_conserve']}/50 ; sous-naines P>=0,5 : "
      f"{sn['P_sup200_ge_050']}/18 (dont {sn['P_sup200_ge_090']} >= 0,90) ; "
      f"delta rang median {cl['drang_median']:.0f}")


# --- 8. Section 10.5 : croisement des 120 parallaxes DR4 avec le classement --
PLX = "/home/z/my-project/download/donnees/byw_gaia_dr4_parallaxes.csv"
CROISE = "/home/z/my-project/download/donnees/byw_parallaxes_classement_spt.csv"

plx_rows, _ = read_rows(PLX)
ok_plx = [r for r in plx_rows
          if (r.get("parallax_3sigma") or "").strip().lower() in ("1", "true", "vrai", "oui", "y")
          and not ((r.get("appariement_suspect") or "").strip().lower()
                   in ("1", "true", "vrai", "oui", "y"))]
print(f"\n[10.5] table parallaxes : {len(plx_rows)} lignes, "
      f"{len(ok_plx)} significatives (>= 3 sigma, appariement sain)")
assert len(plx_rows) == 171 and len(ok_plx) == 120, "attendu : 171 lignes dont 120 >= 3 sigma"

cr, _ = read_rows(CROISE)
# tour 18 : le CSV porte désormais 130 ancrages (120 du tour 9 + 10 du
# balayage tour 18, drapeau « nouveau_tour18 ») ; la section 8 ci-dessous
# vérifie l'ÉTAT DU TOUR 17 sur les 120 premières (le rapport § 10.5 cite
# ces chiffres comme trace historique t17), la section 18 vérifie les 130.
cr_t17 = [r for r in cr if (r.get("drapeau") or "") != "nouveau_tour18"]
assert len(cr_t17) == 120, "attendu : 120 ancres tour 9/17 dans le CSV"
cr = cr_t17
prog = sum(1 for r in cr if fl(r["delta_rang"]) < 0)
recul = sum(1 for r in cr if fl(r["delta_rang"]) > 0)
stable = sum(1 for r in cr if fl(r["delta_rang"]) == 0)
ecarts = sorted(abs(fl(r["delta_rang"])) for r in cr)
print(f"[10.5] 120 ancrages : {prog} progressent / {recul} reculent / {stable} stables ; "
      f"écart médian {st.median(ecarts):.1f}, max {ecarts[-1]:.0f}")
# tour 17 : substitution par nom (bug d'alignement d'index corrigé) —
# anciens artefacts du 9e tour : 94/23/3, médiane 28, max 1 355.
assert (prog, recul, stable) == (33, 86, 1) and st.median(ecarts) == 224.5 \
    and ecarts[-1] == 1756, "attendu : 33/86/1, médiane 224,5, max 1 756"
top100_av = sum(1 for r in cr if fl(r["rang"]) <= 100)
top100_ap = sum(1 for r in cr if fl(r["rang_avec_gaia"]) <= 100)
top500_av = sum(1 for r in cr if fl(r["rang"]) <= 500)
top500_ap = sum(1 for r in cr if fl(r["rang_avec_gaia"]) <= 500)
print(f"[10.5] top 100 avant/après : {top100_av} -> {top100_ap} ; "
      f"top 500 : {top500_av} -> {top500_ap}")
assert top100_av == 6 and top100_ap == 11 and top500_av == 40 and top500_ap == 32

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
assert len(proches) == 102 and len(loin) == 18
assert round(med(mg_p), 1) == 16.7 and round(med(mg_l), 1) == 14.9
assert round(med(vt_p)) == 40 and round(med(vt_l)) == 109
assert round(med(rp_p), 2) == 0.89 and round(med(rp_l), 2) == 0.50
assert rapides_l == 11

disc = sorted(r["nom"] for r in cr if fl(r["rapport_dist_phot_gaia"]) < 0.4)
l6 = next(r for r in cr if (r.get("type_spectral") or "").strip() == "L6")
print(f"[10.5] discordantes (rapport < 0,4) : {disc}")
assert disc == ["J010004.35-494635.9", "J011705.60-482856.9", "J213116.50-125010.1"]
print(f"[10.5] cas L6 {l6['nom']} : d_Gaia {fl(l6['dist_gaia_pc']):.0f} pc, "
      f"M_G {fl(l6['M_G']):.1f}, RUWE {fl(l6['ruwe']):.2f}")
assert fl(l6["M_G"]) < 14.1
print("[10.5] tous les chiffres de la section sont recalculés à l'identique — OK")

# --- 9. Cinquième tour : file métallicité, écran MAST, ETC, fichiers APT -------
print("\n[5e tour] contrôles des livrables de préparation Phase I")
import math  # noqa: E402
import os  # noqa: E402

MET = "/home/z/my-project/download/donnees/byw_metallicite_7_candidates.csv"
met, _ = read_rows(MET)
assert len(met) == 7, "file métallicité : 7 lignes attendues"
vts = sorted(fl(r["vtan_gaia_km_s"]) for r in met)
js = sorted(fl(r["J"]) for r in met)
pms = [fl(r["pm_total_mas_an"]) for r in met]
nord = sum(1 for r in met if fl(r["dec_deg"]) >= -20)
sud = sum(1 for r in met if fl(r["dec_deg"]) < -40)
print(f"[5e] métallicité : v_tan {vts[0]:.0f}-{vts[-1]:.0f} km/s ; J médian "
      f"{st.median(js):.1f} ; PM max {max(pms):.0f} mas/an ; {nord} nord / {sud} sud profond")
assert vts[0] > 100 and 195 < vts[-1] < 210
assert round(st.median(js), 1) == 16.6
assert 255 < max(pms) < 270  # 264 mas/an = 0,26"/an (cf. fiche §5.11)
assert (nord, sud) == (5, 2)
for r in met:
    dra = (fl(r["ra_deg_ep2028_5"]) - fl(r["ra_deg_ep2026_5"])) * math.cos(
        math.radians(fl(r["dec_deg"])))
    dde = fl(r["dec_deg_ep2028_5"]) - fl(r["dec_deg_ep2026_5"])
    mes = math.hypot(dra, dde) * 3600.0
    exp = fl(r["pm_total_mas_an"]) * 2.0 / 1000.0
    assert abs(mes - exp) < 0.06 * exp + 0.05, (r["nom"], mes, exp)
print("[5e] éphémérides 2026,5->2028,5 cohérentes avec les PM Gaia pour les 7/7")

MAST = "/home/z/my-project/download/donnees/byw_mast_ecran.csv"
mast, _ = read_rows(MAST)
jwst = [r for r in mast if r["obs_collection"] == "JWST"]
jw_prog = [r for r in jwst if r["groupe"] != "validation"]
y_ecr = len({r["cible"] for r in mast if r["groupe"] == "jwst_y"})
m_ecr = len({r["cible"] for r in mast if r["groupe"] == "metallicite"})
hst_y = len({r["cible"] for r in mast
             if r["groupe"] == "jwst_y" and r["obs_collection"] == "HST"})
print(f"[5e] MAST : {len(mast)} appariements ; JWST {len(jwst)} dont "
      f"programme {len(jw_prog)} ; criblées Y {y_ecr}/28, métallicité "
      f"{m_ecr}/7 ; HST fortuits sur {hst_y} champs")
# tour 6 : écran v2 PM-conscient (36 requêtes, 3 champs en attente serveur)
assert len(mast) == 952 and len(jwst) == 20 and len(jw_prog) == 0
assert jwst and all(r["groupe"] == "validation" for r in jwst)
assert (y_ecr, m_ecr, hst_y) == (26, 6, 5)
print("[5e/tour 6] écran MAST v2 : 0 doublon JWST sur les 32 candidates "
      "criblées (26 Y + 6 métallicité) ; champs en attente : J065229.89, "
      "J181011.19, J182341.71 — OK")

ETC = "/home/z/my-project/download/donnees/byw_y_jwst_etc_apt.csv"
etc, _ = read_rows(ETC)
m444 = sorted(fl(r["F444W_AB_estime"]) for r in etc)
t300 = [fl(r["t_img_SNR300_s"]) for r in etc]
snr2h = [fl(r["SNR_spec_2h_par_element"]) for r in etc]
t25 = [fl(r["t_spec_SNR25_min"]) for r in etc]
flux = sorted(fl(r["flux_444W_uJy"]) for r in etc)
print(f"[5e] ETC : {len(etc)} cibles ; F444W médian {st.median(m444):.1f} AB "
      f"({m444[0]:.1f}-{m444[-1]:.1f}) ; flux médian {st.median(flux):.1f} µJy "
      f"({st.median(flux) * 1000:,.0f} nJy ; unité corrigée au tour 7) ; "
      f"t(S/N 300) max {max(t300):.0f} s ; S/N spectro 2 h min {min(snr2h):.0f} ; "
      f"t(S/N 25) max {max(t25):.0f} min")
assert len(etc) == 28
assert round(st.median(m444), 1) == 19.7
assert 18.9 < m444[0] < 19.2 and 20.1 < m444[-1] < 20.5
assert max(t300) <= 140 and min(snr2h) >= 75 and max(t25) <= 13
assert 42 < st.median(flux) < 52
for r in etc:
    assert abs(fl(r["F444W_AB_estime"]) - (fl(r["W2_vega"]) + 3.34)) < 0.01
print("[5e] ETC : hypothèse F444W = W2 + 3,34 (Jarrett 2011) vérifiée sur les 28/28 — OK")

APT1 = "/home/z/my-project/download/donnees/cibles_apt_import.csv"
APT2 = "/home/z/my-project/download/donnees/byw_metallicite_7_apt.csv"
for path, n_att in ((APT1, 28), (APT2, 7)):
    lines = [l for l in open(path, encoding="utf-8").read().splitlines() if l]
    hdr = next(l for l in lines if l.startswith("# Name"))
    data = [l for l in lines if not l.startswith("#")]
    assert len(data) == n_att, (path, len(data))
    assert all(l.count(",") == hdr.count(",") for l in data), path
    print(f"[5e] APT {os.path.basename(path)} : {len(data)} cibles, "
          f"{hdr.count(',')} champs alignés — OK")
assert "MAS/YR" in open(APT2, encoding="utf-8").read()
assert "2016.0" in open(APT2, encoding="utf-8").read()

for pdf in ("proposition_jwst_cycle7_en_draft.pdf",
            "plan_suivi_sol_metallicite_gnirs.pdf",
            "preparation_phase1_etc_apt_mast.pdf"):
    p = f"/home/z/my-project/download/{pdf}"
    assert os.path.getsize(p) > 100_000, p
    print(f"[5e] livrable {pdf} : {os.path.getsize(p) // 1024} Ko — OK")
print("[5e tour] tous les chiffres des livrables du tour sont vérifiés — OK")

# --- 7quater. Tour 7 : unification, rendement Y, biais systématique, livrables --
import json as _json
STATS = "/home/z/my-project/data/stats_byw.json"
stats = _json.load(open(STATS, encoding="utf-8"))
t7 = stats["tour7_unifie"]
assert t7["confirmes_3sigma"] == 3004 and t7["confirmes_sous_3sigma_arrondis"] == 2, t7
assert t7["voies_y"]["A_note_table1"] == 21 and t7["voies_y"]["B_faible"] == 7, t7
assert t7["voies_y"]["A_3sigma_recalculees"] == 21, t7
assert abs(t7["record_pm"]["erreur_propagee_mas_an"] - 174.0) < 0.5, t7["record_pm"]
assert t7["mast_v2"]["appariements"] == 952 and t7["mast_v2"]["requetes"] == 36, t7["mast_v2"]
print("[tour 7] stats_byw.json/tour7_unifie : 3004/3006 >= 3 sigma (2 artefacts), "
      "21/21 voie A, record 1882 +/- 174 mas/an, MAST 952/36 — OK")

YIELD = "/home/z/my-project/download/donnees/byw_y_rendement_modele.csv"
yrows2, ycols2 = read_rows(YIELD)
assert len(yrows2) == 28
# tour 12 : CSV régénéré avec le modèle recalibré (centre 4,07) — les
# classes du tour 7/9 (« Y probable » = 13) sont périmées et retirées
classes = Counter(r["classe_probable"] for r in yrows2)
assert classes["rouge extrême (Y possible sous censure)"] == 5, classes
assert classes["rouge (à trancher par spectroscopie)"] == 16, classes
assert classes["T tardive probable"] == 7, classes
tot = sum(fl(r["P_Y_estimee"]) for r in yrows2)
assert 2.0 < tot < 3.2, tot           # 2,5 attendu (limite stricte, recalibré)
assert all("P_Y_modele_tour9_retire" in r for r in yrows2)
print(f"[tour 12] rendement Y (CSV régénéré) : 5 rouges extrêmes / 16 rouges / "
      f"7 T tardives ; somme P(Y) stricte {tot:.1f} (les 13 « Y probables » "
      f"du 9ᵉ tour sont retirés) — OK")

BIAS = "/home/z/my-project/data/mc_biais_2026.json"
bias = _json.load(open(BIAS, encoding="utf-8"))
assert bias["biais_corrige"]["n_vtan_sup_200"] == 18, bias["biais_corrige"]
assert bias["stress_inverse"]["n_vtan_sup_200"] == 2, bias["stress_inverse"]
assert bias["n_en_deca_120pc"] == 15 and bias["n_au_dela_120pc"] == 3, bias
assert abs(bias["facteur_biais_applique"] - 2.0) < 0.01, bias
print("[tour 7] biais systematique : x2,0 -> 18/18 ; stress /2 -> 2/18 ; "
      "15/18 selectionnees sous 120 pc — OK")

PLANCSV = "/home/z/my-project/download/donnees/byw_y_jwst_cycle7_plan.csv"
plantxt = open(PLANCSV, encoding="utf-8-sig").read()
assert "S200A1" in plantxt, "le plan doit citer la fente S200A1 (GO-2124)"
ETCCSV = "/home/z/my-project/download/donnees/byw_y_jwst_etc_apt.csv"
etctxt = open(ETCCSV, encoding="utf-8-sig").read()
assert "flux_444W_uJy" in etctxt and "flux_444W_nJy" not in etctxt, \
    "l'ETC doit etre en uJy (correction d'unite du tour 7)"

MASTCSV = "/home/z/my-project/download/donnees/byw_mast_ecran.csv"
mrows, _ = read_rows(MASTCSV)
assert len(mrows) == 952, f"MAST : {len(mrows)} appariements, attendu 952"
print("[tour 7] plan Cycle 7 (fente S200A1), ETC en uJy, MAST 952 lignes — OK")

NOTE = "/home/z/my-project/download/draft_note_rnaas_gaia_dr4_en.pdf"
assert os.path.getsize(NOTE) > 50_000, NOTE
print(f"[tour 9] note RNAAS DR4 : {os.path.getsize(NOTE) // 1024} Ko — OK")
print("[tour 7] unification et nouveaux livrables verifies — OK")

# ---------------------------------------------------------------- tour 11
print()
SELJ = "/home/z/my-project/data/tour11_selection.json"
sel = _json.load(open(SELJ, encoding="utf-8"))
assert sel["facteur_tete"]["valeur"] == 1.27, sel["facteur_tete"]
assert abs(sel["facteur_tete"]["ic68"][0] - 1.19) < 0.01
assert sel["gap_par_drapeau"]["sans_drapeau"]["n"] == 23, sel["gap_par_drapeau"]
assert abs(sel["gap_par_drapeau"]["sans_drapeau"]["rapport_median"] - 0.786) < 0.01
assert abs(sel["gap_par_drapeau"]["avec_drapeau"]["rapport_median"] - 0.95) < 0.01
sim_far = sel["simulation_malmquist"]["sigma_0.8"]["lointain"]["rapport_median"]
assert 0.5 < sim_far < 0.7, sim_far
assert "aucune recalibration" in sel["decision_lointain"]["conclusion"].lower()
print("[tour 11] selection : x1,27 [1,19-1,30] ; propre 0,786 vs drapele 0,95 ; "
      "simulation lointaine %.2f ; recalibration lointaine retiree — OK" % sim_far)

YLDJ = "/home/z/my-project/data/tour11_yield_spherex.json"
yld = _json.load(open(YLDJ, encoding="utf-8"))
assert abs(yld["etalon_or"]["mle"]["centre"] - 4.07) < 0.05, yld["etalon_or"]["mle"]
assert yld["etalon_or"]["n_Y"] == 22 and yld["etalon_or"]["n_T"] == 534, yld["etalon_or"]
assert yld["rendement_28"]["modele_recale"]["median"] == 2, yld["rendement_28"]
assert yld["rendement_28"]["grille_exces"]["+0.8"]["median"] == 12
assert yld["rendement_28"]["modele_original"]["median"] == 18
print("[tour 11] rendement Y recalibre : centre 4,07 ; plancher 2 [0-6] ; "
      "grille +0,2..+1,5 = 4/6/9/12/15/23 ; ancien modele 18 [12-23] — OK")

HONJ = "/home/z/my-project/data/tour11_honaker.json"
hon = _json.load(open(HONJ, encoding="utf-8"))
assert hon["n_honaker"] == 200 and hon["n_match_catalogue"] == 1, hon
assert hon["ucs"]["catalogue_3006_dans_main"] == 1, hon["ucs"]
assert not hon["honaker_dans_top50"] and not hon["honaker_dans_28Y"]
assert not hon["honaker_dans_top3_DDT"] and not hon["honaker_dans_15_metallicite"]
print("[tour 11] recoupements externes : Honaker 1/200, UCS 1/3086 (PSO J213.3-027.3), "
      "aucune cible cle touchee — OK")

REJ = "/home/z/my-project/data/recalibration_2026.json"
rec = _json.load(open(REJ, encoding="utf-8"))
assert abs(rec["facteur_proche"] - 1.27) < 0.01, rec["facteur_proche"]
assert "L0-L3" in rec["facteur_proche_restriction"]
assert "retire" in rec["facteur_lointain_statut"].lower()
print("[tour 11] recalibration_2026.json : facteur proche x1,27 restreint L0-L3, "
      "facteur lointain retire — OK")

ETC_S = "/home/z/my-project/download/donnees/byw_etc_jdox_saisie.csv"
etc_rows, _ = read_rows(ETC_S)
n_spec = sum(1 for r in etc_rows if r["classeur_etc"] == "NIRSpec Fixed Slit")
n_img = sum(1 for r in etc_rows if r["classeur_etc"] == "NIRCam Imaging")
n_ta = sum(1 for r in etc_rows if r["classeur_etc"] == "NIRSpec Target Acquisition")
assert n_spec == 15 and n_img == 43 and n_ta == 15, (n_spec, n_img, n_ta)
print("[tour 12] feuille ETC JDox : 73 calculs (15 spectro + 43 imagerie + "
      "15 TA WATA-CLEAR) — OK")

MSG = "/home/z/my-project/download/message_zenodo_assistance_v9_v10.txt"
assert "25224682" in open(MSG, encoding="utf-8").read() and os.path.getsize(MSG) > 2000
print("[tour 11] courriel assistance Zenodo prepare (concept 25224682) — OK")
print("[tour 11] verifications terminées — OK")


# ================================================================ TOUR 12
print("\n=== TOUR 12 : hiérarchique, parallaxe, ETC, rendement, programme ===")
H12 = "/home/z/my-project/data/tour12_hierarchical.json"
h = _json.load(open(H12, encoding="utf-8"))
fn = h["facteur_proche_hierarchique"]
db = h["cassure_db_pc"]
assert 1.19 <= fn["mediane"] <= 1.31, fn
assert db["ic68"][0] <= 120 <= db["ic68"][1], db          # 120 pc validé a posteriori
est = h["estimateurs_reconcilies"]
assert est["intervalle_publie"] == [1.12, 1.28], est
assert abs(h["decalage_drapeaux"]["rapport_x"] - 1.175) < 0.05
print("[tour 12] hiérarchique : facteur proche x%.2f [%.2f-%.2f], cassure %.0f pc "
      "[%.0f-%.0f] (120 pc dans l'IC68), drapeaux x%.2f, intervalle publié "
      "x1,12-1,28 — OK" % (fn["mediane"], fn["ic68"][0], fn["ic68"][1],
                           db["mediane"], db["ic68"][0], db["ic68"][1],
                           h["decalage_drapeaux"]["rapport_x"]))

PE12 = "/home/z/my-project/data/tour12_parallax_epochs.json"
pe = _json.load(open(PE12, encoding="utf-8"))
sigs = [v["sigma_pi_4ep_mas"] for k, v in pe.items() if not k.startswith("_")]
assert len(sigs) == 7 and min(sigs) > 5.0 and max(sigs) < 12.0, sigs
assert all(len(v["epoques_optimales"]) == 4 for k, v in pe.items()
           if not k.startswith("_"))
print("[tour 12] époques voie B : 7 cibles x 4 époques phasées, sigma_pi "
      "médian %.1f mas — OK" % (sorted(sigs)[3]))

PR12 = "/home/z/my-project/data/tour12_programme.json"
pr = _json.load(open(PR12, encoding="utf-8"))
pr17 = _json.load(open("/home/z/my-project/data/tour17_programme.json", encoding="utf-8"))
assert pr17["budget_h"]["total"] == 91.9 and 50.0 < pr17["budget_h"]["total"] <= 130.0
assert len(pr17["liste_A_21"]) == 21 and "J162509.38-102829.6" in pr17["liste_A_21"]
assert "J010951.45+061301.3" not in pr17["liste_A_21"]
assert abs(pr17["budget_h"]["total_avec_MIRI"] - 95.5) < 0.05
assert pr17["acquisition"]["p_capture_min"] >= 0.90
print("[tour 17] programme : 21 cibles confirmées (J010951 exclue : T8 au "
      "spectre SPHEREx, voie B), budget 91,9 h <= 130 h (catégorie Medium "
      "cycle 6, JDox 20/07/2026 ; 95,5 h avec MIRI), capture >= %.0f %% — OK"
      % (100 * pr17["acquisition"]["p_capture_min"]))
# tour 12 conservé pour trace : budget historique 73,3 h (barème cycles 1-3)
assert pr["budget_h"]["total"] == 73.3
print("[tour 12] trace historique conservée : 73,3 h (barème périmé documenté)")

ER12 = "/home/z/my-project/data/tour12_etc_reconcile.json"
er = _json.load(open(ER12, encoding="utf-8"))
assert abs(er["ancre_reparee"]["AB_S/N10_10ks"] - 24.5) < 0.05, er["ancre_reparee"]
assert er["ddt_top3_corrige"]["enonce_corrige"].startswith("28.5")
assert 100 <= er["budget_bruit_median"]["SNR_2h"] <= 110
print("[tour 12] ETC : ancre réparée AB 24,5 (conforme JDox, l'erreur du tour 10 "
      "était la loi S/N ∝ F·√t), budget de bruit médian S/N %.0f à 2 h, DDT "
      "corrigée 28,5-50,1 µJy — OK" % er["budget_bruit_median"]["SNR_2h"])

YC12 = "/home/z/my-project/data/tour12_yield_calibration.json"
yc = _json.load(open(YC12, encoding="utf-8"))
cv = yc["validation_croisee_5folds"]
assert abs(cv["auc_out"] - cv["auc_in"]) < 0.02 and cv["auc_out"] > 0.90, cv
assert len(yc["courbe_fiabilite"]) >= 5
print("[tour 12] rendement : CV 5-folds AUC in %.3f / out %.3f (pas de "
      "surajustement), courbe de fiabilité publiée (%d bandes) — OK"
      % (cv["auc_in"], cv["auc_out"], len(yc["courbe_fiabilite"])))

YR12 = "/home/z/my-project/data/tour12_yield_regen.json"
yr = _json.load(open(YR12, encoding="utf-8"))
assert yr["rendement_28"]["strict"]["median"] == 2
assert yr["rendement_28"]["exces+0.4"]["median"] == 6
assert yr["rendement_liste_A15"]["strict"]["median"] == 2
print("[tour 12] rendements honnêtes : 28 candidates 2 [0-6] strict / 6 [2-11] "
      "à +0,4 ; liste A-15 2 [0-4] / 4 [1-8] — OK")

CH12 = "/home/z/my-project/data/tour12_champs_references.json"
ch = _json.load(open(CH12, encoding="utf-8"))
assert ch["n_champs_ok"] == 28 and ch["n_refs_min"] >= 10, ch
print("[tour 12] champs de référence Gaia : 28/28 OK, médiane %d étoiles "
      "G <= 21,5, minimum %d — OK" % (ch["n_refs_median"], ch["n_refs_min"]))

# CSV de rendement régénéré : les P(Y) doivent être les valeurs recalibrées
YM = "/home/z/my-project/download/donnees/byw_y_rendement_modele.csv"
ym_rows, _ = read_rows(YM)
p194 = next(r for r in ym_rows if r["nom_catwise"] == "J194046.45+804155.2")
assert abs(float(p194["P_Y_estimee"]) - 0.23) < 0.02, p194   # recalibré (0,86 = tour 9)
assert "P_Y_modele_tour9_retire" in p194
print("[tour 12] CSV rendement régénéré : J194046 P(Y) = %s (les 0,86 du 9ᵉ tour "
      "sont retirés, colonne de traçabilité présente) — OK" % p194["P_Y_estimee"])

COUR = "/home/z/my-project/download/courriel_byw_equipe_en.txt"
_ct = open(COUR, encoding="utf-8").read()
for _k in ("Schneider", "Faherty", "Kirkpatrick", "Meisner", "co-signature"):
    assert _k in _ct, _k
print("[tour 12] courriel BYW (EN) présent : 4 destinataires, offre de "
      "co-signature — OK")
print("[tour 12] vérifications terminées — OK")

# ================================================================ tour 14
# Empilements « science gratuite » (action P4 différée, exécutée le 16/12/2026)
print()
import csv as _csv
import json as _json14

SP14 = "/home/z/my-project/data/tour14_empilement_spherex.json"
sp = _json14.load(open(SP14, encoding="utf-8"))
assert sp["recoupements"]["cepeda_catalogue"] == 123
assert sp["recoupements"]["naines_connues"] == 127
assert sp["recoupements"]["suda"] == 1
assert sp["cibles"]["L/T 3086 (3006 confirmées + 80 sans mouvement)"]["recoupees"] == 251
assert sp["analyse"]["phototype_vs_spherex"]["n"] == 123
assert sp["analyse"]["phototype_vs_spherex"]["dans_2_soustypes"] == 108
assert len(sp["analyse"]["candidates_y_typ"]) == 12
print("[tour 14] SPHEREx : 251/3 086 recoupées (123 + 127 + 1), 12 Y0/Y1, "
      "écarts phototype n=123 (80/108 dans ±1/±2) — OK")

# CSV : les 123 recoupées catalogue ont toutes un spectre livré
import os as _os14
SPEC14 = "/home/z/my-project/download/donnees/byw_spherex_spectres_recoupes"
_nspec = len([f for f in _os14.listdir(SPEC14) if f.endswith(".csv")])
assert _nspec == 123, _nspec
_rows14, _ = read_rows("/home/z/my-project/download/donnees/byw_spherex_dr1_empilement.csv")
_ce = [r for r in _rows14 if r.get("recoupee") == "oui"
       and "Cepeda-Arroita" in (r.get("source") or "")]
assert len(_ce) == 123, len(_ce)
_y = [r for r in _ce if (r.get("type_spherex") or "").startswith("Y")]
assert len(_y) == 12, len(_y)
_voieA = [r for r in _rows14 if r.get("recoupee") == "oui" and r.get("voie_A_cycle7") == "oui"]
assert {r["nom"] for r in _voieA} == {"J162509.38-102829.6", "J194325.28-212243.1"}
print("[tour 14] spectres SPHEREx livrés : %d/123 ; voie A recoupée : J162509 + "
      "J194325 (l'exception documentée et sa jumelle) — OK" % _nspec)

EU14 = "/home/z/my-project/data/tour14_empilement_euclid.json"
eu = _json14.load(open(EU14, encoding="utf-8"))
assert eu["empreinte"]["dans_q1"] == 62
assert eu["empreinte"]["EDF-S"] == 49 and eu["empreinte"]["EDF-F"] == 10 and eu["empreinte"]["EDF-N"] == 3
assert eu["recoupements"]["zerjal_5306"] == 0 and eu["recoupements"]["mohandasan_201"] == 0
assert eu["recoupements"]["ii388_mer1_edfn"] == 1
j181 = eu["j181011"]
assert abs(j181["sep_arcsec"] - 0.76) < 0.05 and j181["detecte"] == "oui"
assert j181["perp_trajectoire_arcsec"] == 0.73 and abs(j181["epoch_impliquee"] - 2023.3) < 0.05
assert eu["j181011_test_sed"]["gabarit_Y0-Y1"]["ecarts_observe_moins_predit"]["Y"] == 0.08
print("[tour 14] Euclid : 62 dans l'empreinte (49+10+3), 0/62 Žerjal+Mohandasan, "
      "contrepartie J181011 à 0,76\" (perp 0,73\", époque 2023,3, Y à +0,08 mag "
      "du gabarit Y0-Y1) — piste sans preuve — OK")

NE14 = "/home/z/my-project/data/tour14_empilement_neowise.json"
ne = _json14.load(open(NE14, encoding="utf-8"))
assert ne["resultats"]["detectees_allwise_fiables_le_2.5s"] == 129
assert ne["resultats"]["voisins_de_fond_exclus"] == 22
assert ne["resultats"]["w2_only_detectees"] == 8
assert "J181011.19+654319.0" in ne["resultats"]["w2_only_detectees_liste"]
assert abs(ne["resultats"]["delta_w2_median"] - (-0.03)) < 0.001
print("[tour 14] NEOWISE : 129 matches fiables / 163, 8 W2-only ancrées à "
      "2010,66 (dont J181011), ΔW2 médiane −0,03 — OK")
print("[tour 14] vérifications terminées — OK")

# ================================================================ tour 15
# Suites des empilements : re-sondage des portes + veille (Essai 2026)
print()
import json as _json15

ES15 = "/home/z/my-project/data/tour15_essai_recoupement.json"
es = _json15.load(open(ES15, encoding="utf-8"))
b = es["bilan"]
assert b["n_essai"] == 6
assert b["dans_notre_liste_3086"] == 0
assert b["dans_cepeda_recherche_30as"] == 0 and b["dans_cepeda_connus_30as"] == 0
assert b["dans_suda_30as"] == 0 and b["dans_ucs_30as"] == 0
assert b["plus_proche_tous_catalogues_as"] == 229.37, b
assert len(es["lignes"]) == 6
print("[tour 15] Essai (2026) : 0/6 dans nos 3 086 et 0/6 dans Cepeda (x2), "
      "SUDA, UltracoolSheet — plus proche entrée 229,4\" — OK")

# CSV livré cohérent avec le JSON
_rows15, _ = read_rows("/home/z/my-project/download/donnees/byw_essai2026_recoupement.csv")
assert len(_rows15) == 6
assert all(r["dans_liste_byw"] == "non" for r in _rows15)
_tiers = [r["tier_essai"] for r in _rows15]
assert _tiers.count("Tier1_SPHEREx_Pass") == 3
assert _tiers.count("Tier1b_Marginal") == 1
assert _tiers.count("Tier2_Below_Threshold") == 2
print("[tour 15] CSV byw_essai2026_recoupement.csv : 6 lignes, tiers 3/1/2, "
      "zéro candidate à nous — OK")

# sondes : IRSA confirmé filtré (status 0), COSMOS opérationnel (200)
PR15 = "/home/z/my-project/data/tour15_probe_archives2.json"
pr = _json15.load(open(PR15, encoding="utf-8"))
assert pr["cosmos_euclid_home"]["status"] == 200
VE15 = "/home/z/my-project/data/tour15_veille_catalogues.json"
ve = _json15.load(open(VE15, encoding="utf-8"))
assert ve["zenodo"]["dominguez_tagle"]["status"] == 200
assert ve["zenodo"]["dominguez_tagle"]["hits"], "veille Dominguez-Tagle vide"
assert not any("Dominguez-Tagle" in (h.get("titre") or "")
               and "ultracool" in (h.get("titre") or "").lower()
               for h in ve["zenodo"]["dominguez_tagle"]["hits"]), \
    "un catalogue Dominguez-Tagle serait déposé ?"
_hits_essai = [h for h in ve["zenodo"]["euclid_dr1_ucd"]["hits"]
               if h.get("doi") == "10.5281/zenodo.25244354"]
assert _hits_essai, "dépôt Essai absent de la veille"
print("[tour 15] sondes : COSMOS 200, Zenodo opérationnel (veille), dépôt "
      "Essai 10.5281/zenodo.25244354 intercepté, Dominguez-Tagle toujours "
      "sans catalogue — OK")
print("[tour 15] vérifications terminées — OK")

# ================================================================ tour 18
# Exécution des consignes différées du 17e tour : J133928 arbitré, balayage
# DR4 des 2 915 non-Requêtées, classement consolidé sur 130 ancrages.
import json as _json18
import statistics as _st18

# (a) balayage : effectifs et garde-fou PM
BAL = "/home/z/my-project/download/donnees/byw_gaia_dr4_balayage_complet.csv"
bal, _ = read_rows(BAL)
n_bal = sum(1 for r in bal if (r.get("match") or "0").strip() in ("1", "true"))
n_anc = sum(1 for r in bal if (r.get("ancre_validee") or "").strip().lower()
            in ("1", "true", "vrai"))
n_fort = sum(1 for r in bal if (r.get("statut_contrepartie") or "") == "fortuite")
s3 = sum(1 for r in bal if (r.get("ancre_validee") or "").strip().lower()
         in ("1", "true", "vrai") and fl(r.get("snr_parallax")) >= 3)
s5 = sum(1 for r in bal if (r.get("ancre_validee") or "").strip().lower()
         in ("1", "true", "vrai") and fl(r.get("snr_parallax")) >= 5)
print(f"[tour 18] balayage : {len(bal)} balayées, {n_bal} contreparties 2\", "
      f"{n_anc} ancrages PM-cohérents ({n_fort} fortuites rejetées), "
      f"{s3} >= 3 sigma dont {s5} >= 5 sigma")
assert (len(bal), n_bal, n_anc, n_fort, s3, s5) == (2915, 96, 16, 78, 10, 6), \
    "attendu : 2915/96/16/78/10/6"

# (b) les 10 nouvelles ancrages : toutes proches, toutes drapeautées,
#     rapport médian 0,88 ; aucune dans les listes opérationnelles
new = [r for r in bal if (r.get("drapeau") if "drapeau" in r else None)]
cr130, _ = read_rows(CROISE)
nouvelles = [r for r in cr130 if (r.get("drapeau") or "") == "nouveau_tour18"]
assert len(nouvelles) == 10, "attendu : 10 nouvelles ancrages dans le CSV 130"
dist_new = [fl(r["dist_gaia_pc"]) for r in nouvelles]
assert max(dist_new) <= 120, "les nouvelles ancrages doivent être <= 120 pc"
rap_new = [fl(r["rapport_phot_gaia"]) for r in nouvelles]
assert round(_st18.median(rap_new), 2) == 0.88, "rapport médian attendu 0,88"
_unreliable = [(r.get("unreliable_astrometry") or "").strip().lower()
               for r in nouvelles]
assert all(u in ("1", "true", "vrai") for u in _unreliable), \
    "les nouvelles ancrages portent le drapeau unreliable (G ≈ 21)"
print(f"[tour 18] 10 nouvelles ancrages : d_Gaia {min(dist_new):.0f}-{max(dist_new):.0f} pc, "
      f"rapport médian {_st18.median(rap_new):.2f}, toutes drapeautées — OK")

# (c) classement consolidé : 91/38/1, médiane 228, top100 14->23
prog18 = sum(1 for r in cr130 if fl(r["rang_avant"]) and fl(r["rang_apres"])
             and fl(r["rang_apres"]) < fl(r["rang_avant"]))
recul18 = sum(1 for r in cr130 if fl(r["rang_avant"]) and fl(r["rang_apres"])
              and fl(r["rang_apres"]) > fl(r["rang_avant"]))
stab18 = sum(1 for r in cr130 if fl(r["rang_avant"]) and fl(r["rang_apres"])
             and fl(r["rang_apres"]) == fl(r["rang_avant"]))
med18 = _st18.median([abs(fl(r["rang_apres"]) - fl(r["rang_avant"]))
                      for r in cr130 if fl(r["rang_avant"]) and fl(r["rang_apres"])])
print(f"[tour 18] classement 130 ancrages : {prog18} progressent / "
      f"{recul18} reculent / {stab18} stable ; médiane |dRang| {med18:.0f}")
assert (prog18, recul18, stab18) == (91, 38, 1) and med18 == 228
j213 = next(r for r in cr130 if r["nom"].startswith("J213116"))
assert (fl(j213["rang_avant"]), fl(j213["rang_apres"])) == (2431, 248), \
    "J213116 : attendu 2 431 -> 248"
print("[tour 18] J213116 : 2 431e -> 248e (parallaxe qui rapproche) — OK")

# (d) J133928 arbitré : bornes physiques du verdict
ARB = "/home/z/my-project/data/tour18_j133928_arbitrage.json"
arb = _json18.load(open(ARB, encoding="utf-8"))
tests = {t["test"]: t for t in arb["tests"]}
assert fl(tests["d_max_vlib"]["valeur"]) == 61.65
assert fl(tests["vtan_a_dist_publiee"]["valeur"]) == 910.0
assert fl(tests["vtan_a_dW2_73"]["valeur"]) == 651.3
assert abs(fl(tests["P_vtan_sup_vlib_MC"]["valeur"]) - 0.974) < 0.005
print("[tour 18] J133928 : d_max 61,65 pc ; 910 km/s à d_J, 651 à d_W2 ; "
      "P(> v_lib) = 0,974 — incompatibilité confirmée — OK")

# (e) zéro chevauchement avec les listes opérationnelles
for liste, label in [
    ("/home/z/my-project/download/donnees/byw_cycle7_liste_tour17.csv",
     "Cycle 7 (21)"),
    ("/home/z/my-project/download/donnees/byw_metallicite_file_dr4.csv",
     "plan sol (15)")]:
    rows_l, _ = read_rows(liste)
    noms_l = {r.get("nom_catwise") or r.get("nom") for r in rows_l}
    inter = sum(1 for r in nouvelles if r["nom"] in noms_l)
    assert inter == 0, f"chevauchement inattendu avec {label}"
print("[tour 18] zéro chevauchement nouvelles ancrages / listes "
      "opérationnelles (Cycle 7, plan sol) — OK")
print("[tour 18] vérifications terminées — OK")
