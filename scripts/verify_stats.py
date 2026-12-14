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
assert round(st.median(m444), 1) == 19.4
assert 18.0 < m444[0] < 19.0 and 19.5 < m444[-1] < 20.2
assert max(t300) <= 100 and min(snr2h) >= 90 and max(t25) <= 10
assert 55 < st.median(flux) < 75
for r in etc:
    assert abs(fl(r["F444W_AB_estime"]) - (fl(r["W2_vega"]) + 3.0)) < 0.01
print("[5e] ETC : hypothèse F444W = W2 + 3,0 vérifiée sur les 28/28 — OK")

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
classes = Counter(r["classe_probable"] for r in yrows2)
assert classes["Y probable"] == 13, classes
assert classes["Y / T tardive (spectroscopie requise)"] == 8, classes
assert classes["T tardive probable"] == 7, classes
tot = sum(fl(r["P_Y_estimee"]) for r in yrows2)
assert 17.0 < tot < 18.6, tot
print(f"[tour 7] rendement Y : 13 probables / 8 a trancher / 7 T tardives ; "
      f"rendement attendu {tot:.1f} — OK")

BIAS = "/home/z/my-project/data/mc_biais_2026.json"
bias = _json.load(open(BIAS, encoding="utf-8"))
assert bias["biais_corrige"]["n_vtan_sup_200"] == 18, bias["biais_corrige"]
assert bias["stress_inverse"]["n_vtan_sup_200"] == 2, bias["stress_inverse"]
assert bias["n_en_deca_120pc"] == 15 and bias["n_au_dela_120pc"] == 3, bias
assert abs(bias["facteur_biais_applique"] - 2.25) < 0.01, bias
print("[tour 7] biais systematique : x2,25 -> 18/18 ; stress /2 -> 2/18 ; "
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

NOTE = "/home/z/my-project/download/draft_note_rnaas_gaia_dr3_en.pdf"
assert os.path.getsize(NOTE) > 50_000, NOTE
print(f"[tour 7] note RNAAS : {os.path.getsize(NOTE) // 1024} Ko — OK")
print("[tour 7] unification et nouveaux livrables verifies — OK")
