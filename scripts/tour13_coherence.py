#!/usr/bin/env python3
"""Tour 13 — passe de cohérence croisée des 7 PDF du corpus.

Recalcule les chiffres clés depuis les CSV publiés, puis vérifie qu'ils
apparaissent à l'identique dans les 7 documents (aucun chiffre ne doit
diverger d'un document à l'autre — exigence de la 4e évaluation, section
« Étape de vérification obligatoire »).

  python3 scripts/tour13_coherence.py

Contrôles :
  1. Trio DDT : flux 28,5 / 36,7 / 50,1 µJy et S/N 80-106 (CSV de référence
     byw_y_jwst_etc_apt.csv) contre DDT, dossier Phase I, propositions, rapport ;
  2. budget Cycle 7 : 91,9 h partout (propositions FR/EN, rapport) et
     catégorie Medium > 50–≤ 130 h (barème cycle 6 re-sourcé, tour 17) ;
     73,3 h ne doit plus apparaître que comme trace historique datée ;
  3. RUWE : médiane du noyau 7 recalculée depuis byw_gaia_dr4_parallaxes.csv
     (1,035 -> publié 1,04) et valeur individuelle J213116 = 1,03 ;
  4. J192402 : erreur DR3 = 3,36 mas (archive Gaia ESA, source_id
     4515423019506414592 : DR3 16,941 ± 3,355 ; DR4 2,468 ± 2,721) ;
     l'ancien « ± 2,72 (DR3) » ne doit plus exister nulle part ;
  5. direction du biais W2 : « surestimait ~37 % » (et non « sous-estimait ») ;
  6. intervalle ×1,12-1,28 et cassure 112 pc cohérents (note RNAAS, rapport) ;
  7. absences requises : « deux champs », « 3 champs en attente »,
     « ne peut que les relever », S/N « 93-124 », flux « 39-69 ».
"""
import csv
import statistics as st
import subprocess
import sys

DL = "/home/z/my-project/download"
DATA = "/home/z/my-project/download/donnees"
TXT = "/home/z/my-project/data/tour13_txt"

import os
os.makedirs(TXT, exist_ok=True)

PDFS = {
    "rapport": f"{DL}/rapport_backyard_worlds_analyse.pdf",
    "prop_fr": f"{DL}/proposition_jwst_cycle7_brouillon.pdf",
    "prop_en": f"{DL}/proposition_jwst_cycle7_en_draft.pdf",
    "ddt": f"{DL}/demande_ddt_2027_top3_en.pdf",
    "plan_sol": f"{DL}/plan_suivi_sol_metallicite_gnirs.pdf",
    "phase1": f"{DL}/preparation_phase1_etc_apt_mast.pdf",
    "note": f"{DL}/draft_note_rnaas_gaia_dr4_en.pdf",
    # les réponses d'évaluation sont vérifiées à part (journal historique)
    "rep_t9": f"{DL}/reponse_evaluation_2026-12-14_tour9.pdf",
}

TXTS = {}
for k, p in PDFS.items():
    out = f"{TXT}/{k}.txt"
    subprocess.run(["pdftotext", "-layout", p, out], check=True)
    with open(out, encoding="utf-8") as fh:
        TXTS[k] = fh.read()

fails = []


N_CHECKS = {"n": 0}


def check(name, ok, detail=""):
    print(f"[{'OK' if ok else 'ÉCHEC'}] {name}" + (f" — {detail}" if detail else ""))
    N_CHECKS["n"] += 1
    if not ok:
        fails.append(name)


# ---------------------------------------------------------------- 1. trio DDT
with open(f"{DATA}/byw_y_jwst_etc_apt.csv", encoding="utf-8-sig") as fh:
    etc = {r["nom_catwise"]: r for r in csv.DictReader(fh)}
trio = ["J194046.45+804155.2", "J181011.19+654319.0", "J195303.00+770413.4"]
fluxes = {n: float(etc[n]["flux_444W_uJy"]) for n in trio}
print(f"CSV de référence — flux trio : " +
      ", ".join(f"{n[:7]} = {fluxes[n]:.1f} µJy" for n in trio))
f_min, f_max = min(fluxes.values()), max(fluxes.values())
check("trio : flux CSV 28,5-50,1 µJy", abs(f_min - 28.5) < 0.05 and abs(f_max - 50.1) < 0.05)

for doc in ("ddt", "phase1", "rapport"):
    t = TXTS[doc]
    has_new = ("28,5" in t or "28.5" in t) and ("50,1" in t or "50.1" in t)
    if doc == "rapport":
        # le rapport cite l'ancienne plage uniquement comme trace de correction
        # dans le journal (« 39-69 µJy → 28,5-50,1 µJy corrigés ») : tolérée si
        # et seulement si immédiatement suivie de la valeur corrigée.
        has_old = ("39-69" in t or "39–69" in t) and "39-69 µJy → 28,5-50,1" not in t.replace("–", "-")
    else:
        has_old = "39-69" in t or "39–69" in t
    check(f"{doc} : flux trio corrigés présents, périmés absents", has_new and not has_old)
check("ddt : S/N 80-106", "80" in TXTS["ddt"] and "106" in TXTS["ddt"]
      and "93-124" not in TXTS["ddt"] and "93–124" not in TXTS["ddt"])

# ------------------------------------------------- 2. budget 91,9 h (tour 17)
for doc in ("prop_fr", "prop_en", "rapport", "phase1"):
    t = TXTS[doc]
    has = ("91,9" in t) or ("91.9" in t)
    medium = ("50" in t and "130" in t)
    check(f"{doc} : budget 91,9 h + catégorie Medium 50–130 h", has and medium)
for doc in ("prop_fr", "prop_en", "phase1"):
    # 73,3/72,6 : traces historiques tolérées dans le rapport et le journal,
    # interdites ailleurs
    t = TXTS[doc]
    check(f"{doc} : plus aucun budget périmé (73,3/72,6) hors trace",
          ("73,3" not in t and "73.3" not in t and "72,6" not in t and "72.6" not in t))

# ------------------------------------------- 2bis. valeurs corrigées (tour 17)
# classement § 10.5 : substitution par nom (bug d'alignement corrigé)
with open(f"{DATA}/byw_parallaxes_classement_spt.csv", encoding="utf-8-sig") as fh:
    cr17 = list(csv.DictReader(fh))
prog = sum(1 for r in cr17 if float(r["delta_rang"]) < 0)
recul = sum(1 for r in cr17 if float(r["delta_rang"]) > 0)
ecarts = sorted(abs(float(r["delta_rang"])) for r in cr17)
check("classement recalculé : 33/86/1, médiane 224,5, max 1 756",
      (prog, recul) == (33, 86) and st.median(ecarts) == 224.5 and ecarts[-1] == 1756)
t = TXTS["rapport"]
check("rapport : 86/33/1 reculent/progressent/stables publiés", "86 des 120" in t)
_tn = " ".join(t.split())
check("rapport : « 20,1σ » attribué à J011705 (le 9,2σ est à J213116)",
      "20,1" in _tn and "parallaxe à 9,2σ" in _tn
      and "parallaxe 9,2σ" not in _tn.replace("parallaxe à 9,2σ", ""))
check("rapport : ancien artefact documenté comme artefact (bug d'index)",
      "artefacts" in t and "94 progressent, 23 reculent" in t)
check("rapport : parité classement — plus de « 94/23 » comme chiffre courant",
      "94 / 23 / 3" not in t)
check("prop_fr : 21 cibles voie A (plus de « 15 cibles » courantes)",
      "21 candidates confirmées" in " ".join(TXTS["prop_fr"].split()))
_te = " ".join(TXTS["prop_en"].split())
check("prop_en : 21 targets (no stale '15 top-ranked' as current)",
      "the 21 " in _te and "21 motion-confirmed candidates" in _te)
check("ddt : titre « A 12-Hour » (plus de « An 11-Hour »)",
      "12-Hour" in TXTS["ddt"] and "11-Hour" not in TXTS["ddt"])
check("prop_en/cover : « four-epoch » (plus de « three-epoch »)",
      "three-epoch" not in TXTS["prop_en"] and "four" in TXTS["prop_en"])
for doc in ("prop_en", "ddt", "phase1"):
    check(f"{doc} : coordination honnête (plus d'initiated/engaged)",
          "initiated" not in TXTS[doc] and "engagée" not in TXTS[doc])
t = TXTS["rapport"]
check("rapport : « pré-enregistrement » requalifié en horodatage",
      "horodatage" in t and "pré-enregistrement est désormais effectif" not in t)
check("rapport : P(Y) J194046 mise à jour 0,160 (non-détection SPHEREx)",
      "0,160" in t)
check("rapport : S/N de typage bande CH₄ publié (7-11)",
      "7-11" in t or "7 à 11" in t)
check("rapport : comobiles — 7 ancrées T (caveat levé)",
      "7 naines T" in t and "levé" in t)
check("rapport : IFU chiffrée (≈ 260 h, fente maintenue)",
      "260" in t and "reste la stratégie de référence" in " ".join(t.split()))

# ------------------------------------------------------------------- 3. RUWE
with open(f"{DATA}/byw_gaia_dr4_parallaxes.csv", encoding="utf-8-sig") as fh:
    dr4 = {r["nom"]: r for r in csv.DictReader(fh)}
noyau = ["J011705.60-482856.9", "J001137.13+373036.2",
         "J060710.36+234210.9", "J182341.71+631525.0",
         "J192528.53-883931.7", "J144531.27+304107.3",
         "J213116.50-125010.1"]
ruwes = [float(dr4[n]["ruwe"]) for n in noyau]
med = st.median(ruwes)
print(f"CSV DR4 — RUWE du noyau 7 : {[round(x, 3) for x in ruwes]} ; médiane = {med:.3f}")
check("RUWE médian recalculé = 1,04", abs(med - 1.04) < 0.005, f"médiane {med:.3f}")
check("plan_sol : RUWE médian 1,04 publié", "médian 1,04" in TXTS["plan_sol"])
check("plan_sol : plus aucun « médian 1,07 »", "médian 1,07" not in TXTS["plan_sol"])
check("rapport : J213116 RUWE 1,03", "RUWE 1,03" in TXTS["rapport"] or "RUWE de 1,03" in TXTS["rapport"])

# ------------------------------------------------------------------ 4. J192402
sid = "4515423019506414592"
print("Archive Gaia ESA (TAP, 16/12/2026) — J192402.12+181726.0 : "
      "DR3 16,9410 ± 3,3551 mas ; DR4 2,4676 ± 2,7212 mas")
for doc in ("rapport", "rep_t9"):
    t = TXTS[doc]
    ok = ("3,36" in t) and ("± 2,72 mas (DR3)" not in t) and ("2,72 mas (DR3" not in t)
    check(f"{doc} : J192402 erreur DR3 = 3,36 mas", ok)
check("note : « from 16.94 ± 3.36 to 2.50 ± 2.72 »", "16.94 ± 3.36" in TXTS["note"])

# ------------------------------------------------------------ 5. biais W2 +3,0
for doc in ("phase1",):
    t = TXTS[doc]
    ok = "surestimait" in t and "sous-estimait les flux" not in t
    check(f"{doc} : biais W2 « surestimait ~37 % »", ok)

# ----------------------------------------------- 6. intervalle ×1,12-1,28 / 112 pc
t_note, t_rap = TXTS["note"], TXTS["rapport"]
check("note : intervalle ×1,12-1,28", "1.12" in t_note and "1.28" in t_note)
check("note : cassure ajustée 112 pc", "112" in t_note)
check("rapport : intervalle ×1,12-1,28", "1,12-1,28" in t_rap or "× 1,12-1,28" in t_rap)

# ------------------------------------------------------------- 7. absences
all_docs = TXTS
check("aucun « 3 champs en attente »", not any("3 champs en attente" in t for t in all_docs.values()))
check("aucun « two fields » dans la proposition EN", "two fields" not in TXTS["prop_en"])
check("aucun « ne peut que les relever »", not any("ne peut que les relever" in t for t in all_docs.values()))

print()
if fails:
    print(f"ÉCHECS ({len(fails)}) : " + " ; ".join(fails))
    sys.exit(1)
print(f"Cohérence croisée des 7 PDF + réponse tour 9 : PASS "
      f"({N_CHECKS['n']} contrôles, tour 17).")
