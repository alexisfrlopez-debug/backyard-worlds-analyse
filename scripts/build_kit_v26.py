#!/usr/bin/env python3
"""Construction du kit PUSHER-ZENODO-V26 (1-clic) — Backyard Worlds.

Miroir fidèle du kit v25 (protocole éprouvé) :
  1. restamp REPRISE_PROJET.md au 26e tour ;
  2. LISEZMOI-evaluation-projet.txt + bloc MAJ 26e tour ;
  3. CITATION.cff v26, zenodo_v26_metadata.json ;
  4. pousseur_zenodo.py v26 (constantes seulement, moteur inchangé) ;
  5. lot backyard_worlds_analyse_tour26.zip (miroir du lot v25 + ajouts v26) ;
  6. PUSHER-ZENODO-V26.zip (7 entrées, comme v25).
Aucun jeton/clé n'entre dans les sorties (gardes finaux).
"""
import io
import json
import os
import shutil
import sys
import zipfile

ROOT = "/home/z/my-project"
DL = os.path.join(ROOT, "download")
W = os.path.join(ROOT, "work")
P25 = os.path.join(W, "pousseur")
OUT = os.path.join(W, "pousseur_v26")
LOT_ZIP = "backyard_worlds_analyse_tour26.zip"

shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT, exist_ok=True)


def rd(p):
    return io.open(p, encoding="utf-8").read()


def wr(p, s):
    io.open(p, "w", encoding="utf-8").write(s)


# ---------------------------------------------------------------- 1. REPRISE
rep = rd(os.path.join(W, "REPRISE_PROJET.md"))
OLD_HEAD = ("Mise à jour : 22/12/2026 (**25e tour — ère SPHEREx : run réel terminé "
            "(photométrie v2.4, 163/163 cibles, 119 695 époques, zéro échec), ")
NEW_HEAD = ("Mise à jour : 22/12/2026 (**26e tour — consolidation canonique et purge "
             "des dérives résiduelles (exécution du Prompt 1 de l’évaluation du 21/12) : "
             "faits_canoniques_v26.json source unique consommée par TOUS les générateurs, "
             "8 corrections vérifiées, tests de régression 21 OK, gate étendu 46/46 PASS, "
             "Drive/GitHub à jour, pousseur Zenodo v26 1-clic prêt** ; 25e tour — ère "
             "SPHEREx : run réel terminé (photométrie v2.4, 163/163 cibles, 119 695 "
            "époques, zéro échec), ")
if rep.count(OLD_HEAD) != 1:
    sys.exit("ERREUR : entête 25e tour introuvable dans REPRISE — abandon.")
rep = rep.replace(OLD_HEAD, NEW_HEAD, 1)

BLOC26 = ("> **26e tour (22/12/2026, consolidation canonique et purge des dérives "
          "résiduelles — exécution du Prompt 1 de l’évaluation indépendante du 21/12/2026)** : "
          "création de `faits_canoniques_v26.json`, **source unique de faits régénérée depuis "
          "les CSV sources et consommée par TOUS les générateurs** (rapport, note, "
          "propositions FR/EN, DDT, plan sol, préparation phase 1, pack de synthèse, "
          "couvertures, sommaires, footers). **Huit corrections vérifiées** : (1) DDT « ~11 h » "
          "→ « ~12 h » (proposition EN §5 + tableau 4, rapport §10.3 — parité FR/EN "
          "rétablie) ; (2) abstract de la note : 5,5× rattaché aux 120 ancrages (120/22 = "
          "5,45) et 5,9× aux 130 ; (3) pack de synthèse : Cycle 7 = programme des 28 "
          "W2-only (et non « cœur cinématique Gaia »), 118 L/45 T, 17 400 doublons "
          "(137 095 − 119 695), LOOCV canoniques 79,1/82,3/84,2 % recalculés depuis "
          "croisement_complet.csv, 31 parallaxes 3σ ; (4) chevauchement DDT × T8-T9.5 "
          "**documenté** (J181011.19+654319.0 et J194046.45+804155.2 dans les deux listes ; "
          "revendication « zéro objet commun » retirée) et pilote NIRSpec re-chiffré "
          "(J102420 en propre ≈ 4,4 h, hors enveloppe DDT) ; (5) plan sol §6 : airmass "
          "recalculées par site (J011705 dec −48,5° : 66,1°/1,09 depuis Paranal, "
          "70,5°/1,06 depuis Las Campanas ; J192528 : 25,9°/2,29 et 30,3°/1,98) ; "
          "(6) couverture document 4 : « Gemini North GNIRS » ; (7) renvois de figures "
          "réalignés sur les légendes (permutation 3→8, 4→3, 5→7, 6→4, 7→5, 8→6 réparée) ; "
          "(8) divulgation estampillée 26e tour, « Vingt figures », compteurs de mots "
          "1911/164, footer note « 21st revision », phrases corrompues par les indices "
          "réparées. **Tests de régression : 21 OK** (rejouent les deux bugs historiques — "
          "alignement d’index pandas, convention de rang inversée — plus l’assertion de "
          "chevauchement des listes). **Gate étendu : 46/46 PASS** (couvertures, sommaires, "
          "footers, abstracts, renvois de figures, parité FR/EN) sur les cinq documents "
          "fusionnés, le pack et les dix parties régénérées. Livrables : "
          "byw_soumission_v26.zip + byw_projet_complet_v26.zip (Drive + GitHub) ; "
          "pousseur Zenodo v26 prêt pour le minting depuis un réseau non filtré.\n\n")
ANCH = "> **25e tour (22/12/2026, ère SPHEREx"
if rep.count(ANCH) != 1:
    sys.exit("ERREUR : bloc 25e tour introuvable dans REPRISE — abandon.")
rep = rep.replace(ANCH, BLOC26 + ANCH, 1)
wr(os.path.join(OUT, "REPRISE_PROJET.md"), rep)

# --------------------------------------------------------------- 2. LISEZMOI
lis = rd(os.path.join(W, "lot", "LISEZMOI-evaluation-projet.txt"))
MAJ26 = ("\n\nMISE A JOUR DU 22/12/2026 (26e tour, consolidation canonique) : execution "
         "du Prompt 1 de l'evaluation independante du 21/12/2026. faits_canoniques_v26.json "
         "regenere depuis les CSV sources et consomme par TOUS les generateurs du projet "
         "(rapport, note RNAAS, propositions FR/EN, DDT, plan sol, preparation phase 1, "
         "pack de synthese, couvertures, sommaires, footers). Huit corrections verifiees : "
         "DDT ~12 h harmonisee FR/EN ; 5,5x/5,9x reattribues aux 120/130 ancrages ; pack : "
         "Cycle 7 = programme des 28 W2-only, 118 L / 45 T, 17 400 doublons (137 095 - "
         "119 695), LOOCV canoniques 79,1/82,3/84,2 %, 31 parallaxes 3 sigma, « 120 "
         "top-120 + 28 W2-only + 15 metallicite » (163, et non « 121 + 42 W2-only ») ; "
         "chevauchement DDT x T8-T9.5 documente (J181011.19+654319.0, J194046.45+804155.2 "
         "dans les deux listes ; « zero object overlap » retire) et pilote NIRSpec "
         "re-chiffre (J102420 en propre, ~4,4 h hors enveloppe DDT) ; airmass par site "
         "recalculees (J011705 : 66,1 degres / 1,09 Paranal, 70,5 degres / 1,06 Las "
         "Campanas ; J192528 : 25,9/2,29 et 30,3/1,98) ; couverture document 4 : « Gemini "
         "North GNIRS » (et non ESO) ; renvois de figures realignes sur les legendes ; "
         "divulgation estampillee 26e tour, « Vingt figures », compteurs de mots 1911/164, "
         "footer note « 21st revision », phrases corrompues par les indices reparees. "
         "Tests de regression : 21 OK (bugs historiques rejoues + assertion de "
         "chevauchement des listes). Gate etendu : 46/46 PASS (couvertures, sommaires, "
         "footers, abstracts, renvois, parite FR/EN) sur les cinq documents fusionnes, le "
         "pack et les dix parties regenerees. Livrables v26 deposees : "
         "byw_soumission_v26.zip et byw_projet_complet_v26.zip (Drive + GitHub), "
         "journal_corrections_v26.pdf, faits_canoniques_v26.json, qa_v26.txt. Pousseur "
         "Zenodo v26 (PUSHER-ZENODO-V26.zip) pret dans 04-paquet-zenodo-v19 pour le "
         "minting depuis un reseau non filtre — la v26 suit directement la v15 en ligne.\n")
lis = lis.rstrip("\n") + MAJ26
wr(os.path.join(OUT, "LISEZMOI-evaluation-projet.txt"), lis)

# ------------------------------------------------------------- 3. CITATION
cff = """cff-version: 1.2.0
message: "If you use this dataset or the analysis scripts, please cite it."
title: "Backyard Worlds: Planet 9 — analyse des donnees publiques (tour 26 : consolidation canonique et purge des derives residuelles)"
type: dataset
authors:
  - family-names: Lopez
    given-names: Alexis
    orcid: "https://orcid.org/0009-0000-0000-0000"
version: "26.0"
doi: "10.5281/zenodo.25227975"
date-released: "2026-12-22"
license: CC-BY-4.0
repository-code: "https://github.com/alexisfrlopez-debug/backyard-worlds-analyse"
abstract: >
  Analyse secondaire du catalogue Schneider et al. 2026 (3 006 candidates
  naines L/T a mouvement confirme) : recoupement Gaia DR4 (130 ancrages),
  modele hierarchique bayesien, note RNAAS rev. 21 (sequences de couleurs
  SPHEREx), run SPHEREx termine (photometrie v2.4 : 163/163 cibles,
  119 695 epoques, zero echec ; empilement 159/163 ; croisement
  AllWISE/Gaia DR4 k-means), plan JWST Cycle 7 (21 cibles, 91,9 h), DDT
  2027, demande de spectres T8-T9.5 rouges. Tour 26 : consolidation
  canonique — faits_canoniques_v26.json source unique des generateurs,
  8 corrections verifiees, tests de regression, gate etendu 46/46 PASS.
  Scripts Python, CSV, figures et PDF.
keywords:
  - "brown dwarfs"
  - "Gaia DR4"
  - "Backyard Worlds"
  - "JWST"
  - "citizen science"
  - "SPHEREx"
"""
wr(os.path.join(OUT, "CITATION.cff"), cff)

# ----------------------------------------------------------- 4. pousseur v26
eng = rd(os.path.join(P25, "pousseur_zenodo.py"))
for old, new in [
        ('version 25 du', 'version 26 du'),
        ('minting de la version 25 du', 'minting de la version 26 du'),
        ('backyard_worlds_analyse_tour25.zip', 'backyard_worlds_analyse_tour26.zip'),
        ('zenodo_v25_metadata.json', 'zenodo_v26_metadata.json'),
        ('PUSHER-ZENODO-V25-JOURNAL.log', 'PUSHER-ZENODO-V26-JOURNAL.log'),
        ('VERSION_ATTENDUE = "25.0"', 'VERSION_ATTENDUE = "26.0"'),
        ('POUSSEUR ZENODO v25', 'POUSSEUR ZENODO v26'),
        ('RESULTAT|byw25|', 'RESULTAT|byw26|'),
        ('métadonnées v25 LUES', 'métadonnées v26 LUES'),
        ('dépose l\'archive backyard_worlds_analyse_tour26.zip', 'dépose l\'archive backyard_worlds_analyse_tour26.zip')]:
    eng = eng.replace(old, new)
wr(os.path.join(OUT, "pousseur_zenodo.py"), eng)

# launchers : wording v26
bat = rd(os.path.join(P25, "lancer_windows.bat")).replace(
    "PUSHER-ZENODO-V25", "PUSHER-ZENODO-V26").replace(
    "version 25 du concept", "version 26 du concept")
wr(os.path.join(OUT, "lancer_windows.bat"), bat)
sh = rd(os.path.join(P25, "lancer_mac_linux.sh")).replace(
    "PUSHER-ZENODO-V25", "PUSHER-ZENODO-V26").replace(
    "la version 25 du concept", "la version 26 du concept")
wr(os.path.join(OUT, "lancer_mac_linux.sh"), sh)

# ------------------------------------------------------- 5. metadata v26
meta = json.load(open(os.path.join(P25, "zenodo_v25_metadata.json"), encoding="utf-8"))
m = meta["metadata"]
m["title"] = ("Backyard Worlds: Planet 9 — analyse des donnees publiques (tour 26 : "
              "consolidation canonique et purge des derives residuelles)")
m["publication_date"] = "2026-12-22"
m["version"] = "26.0"
desc = m["description"]
# remplacer le dernier paragraphe « Version 25 ... » par le bloc v26
idx = desc.rfind("<p><b>Version 25</b>")
if idx == -1:
    sys.exit("ERREUR : paragraphe « Version 25 » introuvable — abandon.")
core = desc[:idx]
v26_para = (
    "<p><b>Version 26 — consolidation canonique (execution du Prompt 1 de l'evaluation "
    "independante du 21/12/2026)</b> : faits_canoniques_v26.json regenere depuis les CSV "
    "sources et consomme par TOUS les generateurs du projet (rapport, note RNAAS, "
    "propositions FR/EN, DDT, plan sol, preparation phase 1, pack de synthese, couvertures, "
    "sommaires, footers). Huit corrections verifiees : DDT « ~12 h » harmonisee FR/EN ; "
    "5,5x/5,9x reattribues aux 120/130 ancrages ; pack : Cycle 7 = programme des 28 "
    "W2-only, 118 L / 45 T, 17 400 doublons (137 095 - 119 695), LOOCV canoniques "
    "79,1/82,3/84,2 %, 31 parallaxes 3 sigma ; chevauchement DDT x T8-T9.5 documente "
    "(J181011.19+654319.0 et J194046.45+804155.2, « zero object overlap » retire) et "
    "pilote NIRSpec re-chiffre ; airmass par site recalculees (J011705 : 66,1 degres / "
    "1,09 Paranal, 70,5 degres / 1,06 Las Campanas) ; couverture « Gemini North GNIRS » ; "
    "renvois de figures realignes sur les legendes ; divulgation estampillee 26e tour, "
    "footer « 21st revision », phrases corrompues par les indices reparees. Tests de "
    "regression : 21 OK (rejeu des deux bugs historiques + assertion de chevauchement). "
    "Gate etendu : 46/46 PASS (couvertures, sommaires, footers, abstracts, renvois, "
    "parite FR/EN). Les versions 16 a 25 ne furent jamais deposees (blocage reseau 403 "
    "de l'environnement d'analyse ; doctrine : aucune version creuse) — la v26 suit "
    "directement la v15 (10.5281/zenodo.25277692) en ligne. Contenu : {PDF} PDF "
    "({FUS} fusionnes + {IND} individuels dont la note RNAAS rev. 21 v26, le journal des "
    "corrections v26 et la demande de spectres), {CSV} CSV, {PNG} figures (dont 3 "
    "nouvelles du pack v26), 123 spectres SPHEREx recoupes, 2 archives de scripts "
    "(pipeline complet tours 9-26 avec generateurs v26 + suite v22 + fusion), "
    "faits_canoniques_v26.json, qa_v26.txt, courriers, CITATION.cff, REPRISE et "
    "LISEZMOI — {NBR} fichiers, {MO} Mo deposes.</p>")
m["description"] = core + v26_para
wr(os.path.join(OUT, "zenodo_v26_metadata.json"),
   json.dumps(meta, ensure_ascii=False, indent=2) + "\n")

# ------------------------------------------------- 6. lot tour26 (miroir v25)
z25 = zipfile.ZipFile(os.path.join(P25, "backyard_worlds_analyse_tour25.zip"))
entries = z25.namelist()  # 129 entrées

DONNEES = os.path.join(DL, "donnees")
GRAPHS = os.path.join(DL, "graphiques")
LOT25_DL = os.path.join(W, "lot", "download")
PARTS = os.path.join(W, "parts")

def find_src(entry):
    base = entry.split("/")[-1]
    if entry.startswith("download/"):
        cands = [os.path.join(DL, base), os.path.join(DONNEES, base),
                 os.path.join(GRAPHS, base), os.path.join(LOT25_DL, base),
                 os.path.join(PARTS, base)]
    elif entry.startswith("scripts/"):
        cands = [os.path.join(LOT25_DL, "..", "scripts", base)]
    else:
        cands = [os.path.join(OUT, base), os.path.join(P25, base)]
    for c in cands:
        if os.path.isfile(c):
            return c
    return None

# remplacements directs (v26 neufs)
REPLACE = {
    "CITATION.cff": os.path.join(OUT, "CITATION.cff"),
    "LISEZMOI-evaluation-projet.txt": os.path.join(OUT, "LISEZMOI-evaluation-projet.txt"),
    "REPRISE_PROJET.md": os.path.join(OUT, "REPRISE_PROJET.md"),
    "zenodo_v25_metadata.json": os.path.join(OUT, "zenodo_v26_metadata.json"),
}
# ajouts v26 dans download/
ADD = ["journal_corrections_v26.pdf", "faits_canoniques_v26.json", "qa_v26.txt",
       "pack_fig1_v26.png", "pack_fig2_v26.png", "pack_fig3_v26.png"]

# scripts_byw.zip regenere (tours 9-26, generateurs v26 inclus)
sbw = os.path.join(OUT, "scripts_byw.zip")
with zipfile.ZipFile(sbw, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for f in sorted(os.listdir(os.path.join(W, "scripts_byw"))):
        if f.endswith(".py"):
            z.write(os.path.join(W, "scripts_byw", f), f)
REPLACE["scripts/scripts_byw.zip"] = sbw

lot_path = os.path.join(OUT, LOT_ZIP)
used = {}
with zipfile.ZipFile(lot_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for e in entries:
        if e in REPLACE:
            src = REPLACE[e]
        elif e == "scripts/scripts_suite_v22_tour25.zip":
            src = os.path.join(W, "lot", "scripts", "scripts_suite_v22_tour25.zip")
        else:
            src = find_src(e)
        if not src or not os.path.isfile(src):
            print(f"[MANQUANT] {e}")
            continue
        arc = e
        if e == "zenodo_v25_metadata.json":
            arc = "zenodo_v26_metadata.json"
        z.write(src, arc)
        used[arc] = src
    for a in ADD:
        src = (os.path.join(DL, a) if os.path.isfile(os.path.join(DL, a))
               else os.path.join(GRAPHS, a) if os.path.isfile(os.path.join(GRAPHS, a))
               else os.path.join(DONNEES, a))
        if src and os.path.isfile(src):
            z.write(src, f"download/{a}")
            used[f"download/{a}"] = src
        else:
            print(f"[ADD MANQUANT] {a}")

# comptages réels pour la description
zl = zipfile.ZipFile(lot_path)
names = zl.namelist()
n_pdf = sum(1 for n in names if n.endswith(".pdf"))
n_fus = sum(1 for n in names if n.startswith("download/0") and n.endswith(".pdf"))
n_ind = n_pdf - n_fus - 0
n_csv = sum(1 for n in names if n.endswith(".csv"))
n_png = sum(1 for n in names if n.endswith(".png"))
size_mo = os.path.getsize(lot_path) / 1e6
desc = m["description"].format(PDF=n_pdf, FUS=n_fus, IND=n_ind, CSV=n_csv,
                               PNG=n_png, NBR=len(names), MO=f"{size_mo:.1f}")
m["description"] = desc
wr(os.path.join(OUT, "zenodo_v26_metadata.json"),
   json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
# réécrire le lot avec la métadonnée définitive
with zipfile.ZipFile(lot_path, "a") as z:
    pass  # métadonnée déjà dans le zip via OUT/zenodo_v26_metadata.json ? non : remplacée
# retirer l'entrée metadata du zip et réécrire proprement
tmp = lot_path + ".tmp"
with zipfile.ZipFile(lot_path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED,
                                                       compresslevel=6) as zout:
    for it in zin.infolist():
        if it.filename == "zenodo_v26_metadata.json":
            zout.writestr(it, io.open(os.path.join(OUT, "zenodo_v26_metadata.json"),
                                      encoding="utf-8").read())
        else:
            zout.writestr(it, zin.read(it.filename))
os.replace(tmp, lot_path)

print(f"lot : {len(names)} entrées, {size_mo:.1f} Mo — PDF {n_pdf} ({n_fus} fusionnés + "
      f"{n_ind} individuels), CSV {n_csv}, PNG {n_png}")

# --------------------------------------------- 7. LISEZMOI-POUSSEUR.txt v26
lp = rd(os.path.join(P25, "LISEZMOI-POUSSEUR.txt"))
for old, new in [
        ("POUSSEUR ZENODO 1-CLIC (v25)", "POUSSEUR ZENODO 1-CLIC (v26)"),
        ("la VERSION 25 du concept", "la VERSION 26 du concept"),
        ("(PUSHER-ZENODO-V25)", "(PUSHER-ZENODO-V26)"),
        ("PUSHER-ZENODO-V25.zip", "PUSHER-ZENODO-V26.zip"),
        ("backyard_worlds_analyse_tour25.zip", "backyard_worlds_analyse_tour26.zip"),
        ("métadonnées v25 (lues de", "métadonnées v26 (lues de"),
        ("zenodo_v25_metadata.json", "zenodo_v26_metadata.json"),
        ("PUSHER-ZENODO-V25-JOURNAL.log", "PUSHER-ZENODO-V26-JOURNAL.log"),
        ("RESULTAT|byw25|VERT", "RESULTAT|byw26|VERT"),
        ("Le DOI de la v25 n'est PAS réservé", "Le DOI de la v26 n'est PAS réservé"),
        ("si la v25 est déjà en ligne", "si la v26 est déjà en ligne"),
        ("la v25 suit directement la v15", "la v26 suit directement la v15"),
        ("moteur v25", "moteur v26")]:
    lp = lp.replace(old, new)
lp = lp.replace("Les versions 16 à 24 ne\nfurent jamais déposées",
                "Les versions 16 à 25 ne\nfurent jamais déposées")
lp = lp.replace("la VERSION 25 du concept Zenodo 10.5281/zenodo.25227975\n(dernière en ligne : v15 = 10.5281/zenodo.25277692). Les versions 16 à 24 ne",
                "la VERSION 26 du concept Zenodo 10.5281/zenodo.25227975\n(dernière en ligne : v15 = 10.5281/zenodo.25277692). Les versions 16 à 25 ne")
lp = lp.replace("QUOI : ce paquet dépose", "QUOI : ce paquet dépose")
# bloc LOT : recompter
old_lot = lp[lp.find("LE LOT ("):lp.find("\n\nPIÈGES NOMMÉS")]
new_lot = (f"LE LOT (backyard_worlds_analyse_tour26.zip, {len(names)} entrées, "
           f"~{size_mo:.1f} Mo) : les 5 documents fusionnés du dossier d'évaluation "
           "(état du 26e tour : consolidation canonique), les {n_ind} PDF individuels "
           "(note RNAAS rev. 21 v26, demande de spectres T8-T9.5 rouges v26, réponses "
           "des tours 9 à 20, journaux, rapports du run SPHEREx, journal des corrections "
           "v26, pack consolidé), {n_csv} CSV, {n_png} figures (dont 3 nouvelles du pack "
           "v26), 123 spectres SPHEREx recoupés, scripts (pipeline + suite v22 + "
           "générateurs v26), faits_canoniques_v26.json, qa_v26.txt, courriers, "
           "CITATION.cff, REPRISE et LISEZMOI.")
lp = lp.replace(old_lot, new_lot)
wr(os.path.join(OUT, "LISEZMOI-POUSSEUR.txt"), lp)

# ------------------------------------------------- 8. PUSHER-ZENODO-V26.zip
kit = os.path.join(OUT, "PUSHER-ZENODO-V26.zip")
with zipfile.ZipFile(kit, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for f in ["CITATION.cff", "LISEZMOI-POUSSEUR.txt", LOT_ZIP, "lancer_mac_linux.sh",
              "lancer_windows.bat", "pousseur_zenodo.py", "zenodo_v26_metadata.json"]:
        z.write(os.path.join(OUT, f), f)

# --------------------------------------------- 9. GUIDE v26 (ACTION 2 + tête)
gd = rd(os.path.join(W, "GUIDE_actions_humaines_1-clic.txt"))
gd = gd.replace("GUIDE DES ACTIONS HUMAINES — dossier Backyard Worlds / Gaia DR4 — 21e tour",
                "GUIDE DES ACTIONS HUMAINES — dossier Backyard Worlds / Gaia DR4 — 26e tour")
old_a2_head = ("ACTION 2 — MISE À JOUR ZENODO v25 (POUSSEUR AUTONOME 1-CLIC) — RÉSEAU NON FILTRÉ")
new_a2_head = ("ACTION 2 — MISE À JOUR ZENODO v26 (POUSSEUR AUTONOME 1-CLIC) — RÉSEAU NON FILTRÉ")
gd = gd.replace(old_a2_head, new_a2_head)
gd = gd.replace("1. Télécharger PUSHER-ZENODO-V25.zip dans le dossier Drive",
                "1. Télécharger PUSHER-ZENODO-V26.zip dans le dossier Drive")
gd = gd.replace("dépôt de l'archive backyard_worlds_analyse_tour25.zip",
                "dépôt de l'archive backyard_worlds_analyse_tour26.zip")
gd = gd.replace("(129 entrées, ~25 Mo : les 5 documents fusionnés du 25e tour, les 24",
                f"({len(names)} entrées, ~{size_mo:.1f} Mo : les 5 documents fusionnés du 26e tour (consolidation canonique), les {n_ind}")
gd = gd.replace("PDF individuels dont la note RNAAS rev. 21 et la demande de spectres,\n   48 CSV, 35 figures, 123 spectres, scripts, courriers) → métadonnées",
                f"PDF individuels dont la note RNAAS rev. 21 v26 et la demande de spectres,\n   {n_csv} CSV, {n_png} figures, 123 spectres, scripts, courriers) → métadonnées")
gd = gd.replace("v25 LUES de zenodo_v25_metadata.json (rien à recopier) → PUBLISH →",
                "v26 LUES de zenodo_v26_metadata.json (rien à recopier) → PUBLISH →")
gd = gd.replace("RESULTAT|byw25|VERT|<doi>|<record>.", "RESULTAT|byw26|VERT|<doi>|<record>.")
gd = gd.replace("4. La v25 saute les versions 16-24 jamais mintées (doctrine : aucune\n   version creuse) et suit directement la v15",
                "4. La v26 saute les versions 16-25 jamais mintées (doctrine : aucune\n   version creuse) et suit directement la v15")
gd = gd.replace("En cas de rouge : renvoyer PUSHER-ZENODO-V25-JOURNAL.log tel quel.",
                "En cas de rouge : renvoyer PUSHER-ZENODO-V26-JOURNAL.log tel quel.")
gd = gd.replace("Minting v25 PRÊT : le pousseur autonome 1-clic du 22/12 (ACTION 2)\ndépose l'ère SPHEREx des tours 22-25 — la v25 suit directement la v15 en\nligne",
                "Minting v26 PRÊT : le pousseur autonome 1-clic du 22/12 (ACTION 2)\ndépose la consolidation canonique du 26e tour (faits canoniques, 8 corrections,\ngate 46/46) — la v26 suit directement la v15 en\nligne")
wr(os.path.join(OUT, "GUIDE_actions_humaines_1-clic.txt"), gd)

# --------------------------------------------------------- 10. garde-fous
# fichiers qui citent légitimement le NOM « zenodo.txt » (instruction),
# sans jamais en contenir la valeur :
NOM_OK = {"LISEZMOI-POUSSEUR.txt", "GUIDE_actions_humaines_1-clic.txt",
          "pousseur_zenodo.py"}
valeurs = [v for v in [rd(os.path.join(ROOT, "upload", "zenodo.txt")).strip()]
           if v]
for f in os.listdir(OUT):
    p = os.path.join(OUT, f)
    if f.endswith((".py", ".txt", ".json", ".cff", ".sh", ".bat", ".md")):
        t = rd(p)
        if "PRIVATE KEY" in t or "refresh_token" in t:
            sys.exit(f"ALERTE : secret trouvé dans {f} — abandon.")
        if "zenodo.txt" in t and f not in NOM_OK:
            sys.exit(f"ALERTE : « zenodo.txt » cité dans {f} — abandon.")
        for v in valeurs:
            if v and v in t:
                sys.exit(f"ALERTE : valeur de jeton Zenodo dans {f} — abandon.")
for zn in [lot_path, kit]:
    with zipfile.ZipFile(zn) as z:
        for n in z.namelist():
            if "zenodo.txt" in n or "token" in n.lower():
                sys.exit(f"ALERTE : fichier jeton dans {zn} :: {n}")

print("\nKIT v26 construit :")
for f in sorted(os.listdir(OUT)):
    print(f"  {f:48s} {os.path.getsize(os.path.join(OUT, f)):>12,} o")
