#!/usr/bin/env python3
"""Construction du lot v25 : archive backyard_worlds_analyse_tour25.zip
(protocole v15 : download/ sans archives + scripts/ + REPRISE + LISEZMOI +
CITATION.cff + métadonnées du tour)."""
import hashlib
import json
import os
import shutil
import zipfile

ROOT = "/home/z/my-project"
LOT = f"{ROOT}/work/lot"
ARCHIVE = f"{LOT}/backyard_worlds_analyse_tour25.zip"


def build_scripts_zips():
    # scripts_byw.zip existe déjà (140 scripts du pipeline, tours <= 15)
    dst = f"{LOT}/scripts"
    os.makedirs(dst, exist_ok=True)
    if not os.path.exists(f"{dst}/scripts_byw.zip"):
        shutil.copy(f"{ROOT}/work/scripts_byw.zip", f"{dst}/scripts_byw.zip")
    # scripts de l'ère SPHEREx + scripts de la fusion du 25e tour
    members = []
    for f in sorted(os.listdir(f"{ROOT}/work/scripts_suite_v22_src")):
        members.append((f"{ROOT}/work/scripts_suite_v22_src/{f}", f))
    for name in ["fusion_dossier_tour25.py", "download_parts.py",
                 "upload_dossier.py", "verif_geometrique.py", "dl_drive.py",
                 "fetch_lot.py", "sync_drive_25.py", "upload_relais.py"]:
        p = f"{ROOT}/scripts/{name}"
        if os.path.exists(p):
            members.append((p, name))
    with zipfile.ZipFile(f"{dst}/scripts_suite_v22_tour25.zip", "w",
                         zipfile.ZIP_DEFLATED) as z:
        for src, arc in members:
            z.write(src, arc)
    return len(members)


def stage_download():
    dl = f"{LOT}/download"
    os.makedirs(dl, exist_ok=True)
    # 1) les 5 documents fusionnés
    for i in range(1, 6):
        for f in os.listdir(f"{ROOT}/download"):
            if f.startswith(f"0{i}_") and f.endswith(".pdf"):
                shutil.copy(f"{ROOT}/download/{f}", f"{dl}/{f}")
    # 2) les parties individuelles (PDF + xlsx + courriel)
    for f in sorted(os.listdir(f"{ROOT}/work/parts")):
        shutil.copy(f"{ROOT}/work/parts/{f}", f"{dl}/{f}")


def inventory():
    counts = {}
    total, nbr = 0, 0
    for root, _, files in os.walk(LOT):
        for f in files:
            p = os.path.join(root, f)
            if p == ARCHIVE:
                continue
            rel = os.path.relpath(p, LOT)
            total += os.path.getsize(p)
            nbr += 1
            ext = f.rsplit(".", 1)[-1].lower() if "." in f else "?"
            counts[ext] = counts.get(ext, 0) + 1
    return nbr, total, counts


def write_citation(doi_version_pending=True):
    # le DOI de version naîtra du clic ; on cite le DOI de concept
    txt = """cff-version: 1.2.0
message: "If you use this dataset or the analysis scripts, please cite it."
title: "Backyard Worlds: Planet 9 — analyse des donnees publiques (tour 25 : run SPHEREx termine et pack d'evaluation consolide)"
type: dataset
authors:
  - family-names: Lopez
    given-names: Alexis
    orcid: "https://orcid.org/0009-0000-0000-0000"
version: "25.0"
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
  2027, demande de spectres T8-T9.5 rouges, dossier d'evaluation consolide
  du 25e tour. Scripts Python, CSV, figures et PDF.
keywords:
  - "brown dwarfs"
  - "Gaia DR4"
  - "Backyard Worlds"
  - "JWST"
  - "citizen science"
  - "SPHEREx"
"""
    open(f"{LOT}/CITATION.cff", "w").write(txt)


def write_metadata(nbr, total_mb, counts):
    meta = {
        "title": ("Backyard Worlds: Planet 9 — analyse des donnees publiques "
                  "(tour 25 : run SPHEREx termine et pack d'evaluation consolide)"),
        "publication_date": "2026-12-22",
        "description": (
            "<p>Analyse secondaire du catalogue Schneider et al. 2026 (3 006 "
            "candidates naines L/T a mouvement confirme) : recoupement Gaia "
            "DR4 (171 appariements, 130 ancrages &gt;= 3 sigma), modele "
            "hierarchique bayesien du rapport d_phot/d_Gaia avec erreurs de "
            "parallaxe propagees et cassure AJUSTEE a 112 pc [100-124], "
            "amplitude publiee en intervalle x1,12-1,28, note RNAAS rev. 21 "
            "(5 p., sequences de couleurs SPHEREx incluses, soumission "
            "conditionnelle a un spectre test), plan d'observation JWST "
            "Cycle 7 a 21 cibles / 91,9 h (categorie Medium) avec snapshots "
            "d'acquisition NIRCam + voie B a quatre epoques phasees "
            "parallaxe, DDT 2027 refondue (~12 h), plan sol GNIRS "
            "2027B/2028A, demande de spectres T8-T9.5 rouges (24e tour, 15 "
            "cibles a chi &gt;= 20), ecran MAST PM-conscient (36 requetes, 0 "
            "doublon JWST), empilements science gratuite (123 types spectraux "
            "SPHEREx, 0/62 Euclid Q1, 129 matches AllWISE/CatWISE).</p>"
            "<p><b>L'ERE SPHEREx (17-21 decembre 2026, tours 22-25)</b> : "
            "photometrie v2.4 du run force sur les 163 cibles prioritaires "
            "(163/163 mesurees, 119 695 epoques, zero echec — lecteur MEF + "
            "WCS TAN-SIP), empilement par cible et par bande (159/163 "
            "detectees au SNR combine &gt;= 5, gain de S/N x8,5 en mediane), "
            "croisement couleurs D1-D6 / AllWISE / Gaia DR4 (158 W2-W3, 115 "
            "couleurs completes, k-means ARI ~ 0, LOOCV 79,1-84,2 %), note "
            "RNAAS passee en revision 21, demande de spectres T8-T9.5 "
            "rouges, et pack d'evaluation consolide du 25e tour (66 p., 16 "
            "entrees). Les cinq documents fusionnes du dossier d'evaluation "
            "sont regeneres a l'etat du 25e tour (67/49/25/16/11 pages) et "
            "les copies individuelles resynchronisees sur Drive.</p>"
            "<p><b>ERRATUM DU 19e TOUR</b> : le classement consolide sur 130 "
            "ancrages publie au 18e tour (91/38/1, mediane 228, J213116 "
            "2431e-248e) etait un artefact d'une convention de rang "
            "inversee ; valeurs corrigees et rejouees : <b>37 progressent, 93 "
            "reculent, 0 stable ; mediane |drang| 202 ; J213116 recule de la "
            "700e a la 2456e place</b> ; top 100 : 7-12 ancrages. Les "
            "numeros de la v15 et anterieures sont supersedes par le "
            "present erratum.</p>"
            f"<p><b>Version 25</b> : les versions 16 a 24 ne furent jamais "
            "deposees (blocage reseau 403 de l'environnement d'analyse ; "
            "doctrine : aucune version creuse) — la v25 suit directement la "
            f"v15 (10.5281/zenodo.25277692) en ligne. Contenu : {counts.get('pdf', 0)} "
            f"PDF (5 fusionnes + {counts.get('pdf', 0) - 5} individuels dont "
            "la note RNAAS rev. 21 et la demande de spectres), "
            f"{counts.get('csv', 0)} CSV (38 corriges + "
            f"{max(counts.get('csv', 0) - 38, 0)} du run "
            f"SPHEREx), {counts.get('png', 0)} figures (23 de la serie + "
            f"{max(counts.get('png', 0) - 23, 0)} nouvelles du "
            "run/empilement/croisement/k-means), 123 spectres SPHEREx "
            f"recoupes, {max(counts.get('zip', 0) - 1, 0)} archives de scripts "
            f"(pipeline complet + suite v22 + fusion 25e tour), courriers, "
            "CITATION.cff, REPRISE et LISEZMOI — {nbr} fichiers, "
            f"{total_mb:.1f} Mo deposes.</p>"),
        "creators": [{"person_or_org": {"type": "personal",
                                        "family_name": "Lopez",
                                        "given_name": "Alexis"},
                      "affiliations": [{"name": "Independent analysis"}]}],
        "resource_type": {"id": "dataset"},
        "access_right": "open",
        "access": {"record": "public", "files": "public"},
        "version": "25.0",
        "license": {"id": "cc-by-4.0"},
        "keywords": [{"subject": s} for s in
                     ["brown dwarfs", "Gaia DR4", "Backyard Worlds", "JWST",
                      "citizen science", "selection function", "SPHEREx",
                      "Bayesian hierarchical model", "target acquisition",
                      "ultracool dwarfs", "Euclid", "NEOWISE"]],
        "related_identifiers": [
            {"identifier": "10.48550/arXiv.2604.01323", "scheme": "doi",
             "relation_type": {"id": "issupplementto"}},
            {"identifier": "10.3847/1538-4357/adb39f", "scheme": "doi",
             "relation_type": {"id": "cites"}},
            {"identifier": "10.5281/zenodo.24527431", "scheme": "doi",
             "relation_type": {"id": "cites"}},
            {"identifier": "10.5281/zenodo.20659257", "scheme": "doi",
             "relation_type": {"id": "cites"}},
            {"identifier": "10.5281/zenodo.25277692", "scheme": "doi",
             "relation_type": {"id": "isnewversionof"}},
        ],
        "publisher": "Zenodo",
    }
    open(f"{LOT}/zenodo_v25_metadata.json", "w").write(
        json.dumps({"metadata": meta}, indent=2, ensure_ascii=False))


def build_archive():
    with zipfile.ZipFile(ARCHIVE, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(LOT):
            for f in sorted(files):
                p = os.path.join(root, f)
                if p == ARCHIVE:
                    continue
                z.write(p, os.path.relpath(p, LOT))


def main():
    n_scripts = build_scripts_zips()
    stage_download()
    # racine de l'archive
    shutil.copy(f"{ROOT}/work/REPRISE_PROJET.md", f"{LOT}/REPRISE_PROJET.md")
    shutil.copy(f"{ROOT}/work/LISEZMOI-evaluation-projet-MAJ.txt",
                 f"{LOT}/LISEZMOI-evaluation-projet.txt")
    write_citation()
    # placeholder pour que le fichier de métadonnées soit compté au premier passage
    open(f"{LOT}/zenodo_v25_metadata.json", "w").write("{}")
    nbr, total, counts = inventory()
    write_metadata(nbr, total / 1e6, counts)
    # recalcule après ajout des 2 fichiers racine
    nbr, total, counts = inventory()
    print("inventaire du lot :", nbr, "fichiers,",
          f"{total / 1e6:.1f} Mo —", counts)
    build_archive()
    size = os.path.getsize(ARCHIVE)
    md5 = hashlib.md5(open(ARCHIVE, "rb").read()).hexdigest()
    with zipfile.ZipFile(ARCHIVE) as z:
        n_in = len(z.namelist())
    print(f"archive : {ARCHIVE}")
    print(f"  {n_in} entrées, {size / 1e6:.1f} Mo, md5 {md5}")
    open(f"{ROOT}/work/lot_meta.json", "w").write(json.dumps(
        {"archive": ARCHIVE, "entrees": n_in, "octets": size, "md5": md5,
         "fichiers_lot": nbr, "scripts_suite": n_scripts}, indent=2))


if __name__ == "__main__":
    main()
