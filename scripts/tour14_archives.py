#!/usr/bin/env python3
"""Tour 14 — Assemblage des archives : scripts_byw.zip + archive tour 14.

scripts_byw.zip : tous les scripts (incluant tour14_*) — livrable référencé
par le LISEZMOI et synchronisé sur Drive.
backyard_worlds_analyse_tour14.zip : archive de dépôt Zenodo v14 — même
structure que la v13 (download/ + scripts/ + data/ + REPRISE à la racine).
"""
import os
import zipfile

ROOT = "/home/z/my-project"
OUT_SCRIPTS = f"{ROOT}/work/scripts_byw.zip"
OUT_ARCHIVE = f"{ROOT}/backyard_worlds_analyse_tour14.zip"

DATA_JSON = ["stats_byw.json", "mc_summary.json", "mc_biais_2026.json",
             "recalibration_2026.json", "yield_bayes_2026.json",
             "gaia_dr4_2026.json", "mast_pending_t8.json",
             "tour10_systematiques.json", "tour10_etc_coherence.json",
             "tour10_gnirs_dr4.json", "tour10_yield_censure.json",
             "tour11_selection.json", "tour11_yield_spherex.json",
             "tour11_honaker.json",
             "tour12_hierarchical.json", "tour12_parallax_epochs.json",
             "tour12_programme.json", "tour12_etc_reconcile.json",
             "tour12_yield_calibration.json", "tour12_yield_regen.json",
             "tour12_champs_references.json",
             "tour14_probe_archives.json", "tour14_decouverte.json",
             "tour14_vizier_tables.json", "tour14_empilement_spherex.json",
             "tour14_empilement_euclid.json", "tour14_empilement_neowise.json"]


def add_dir(z, src, prefix, exclude=("__pycache__",)):
    n = 0
    for base, dirs, files in os.walk(src, followlinks=True):
        dirs[:] = [d for d in dirs if d not in exclude]
        for f in sorted(files):
            p = os.path.join(base, f)
            arc = os.path.join(prefix, os.path.relpath(p, src))
            z.write(p, arc)
            n += 1
    return n


# --------------------------------------------------------- scripts_byw.zip
with zipfile.ZipFile(OUT_SCRIPTS, "w", zipfile.ZIP_DEFLATED) as z:
    n = 0
    for f in sorted(os.listdir(f"{ROOT}/scripts")):
        if f.endswith((".py", ".sh")):
            z.write(f"{ROOT}/scripts/{f}", f)
            n += 1
print(f"scripts_byw.zip : {n} scripts")

# ------------------------------------------------- archive tour 14 (Zenodo)
with zipfile.ZipFile(OUT_ARCHIVE, "w", zipfile.ZIP_DEFLATED) as z:
    n = add_dir(z, f"{ROOT}/download", "download", exclude=("__pycache__", "README.md"))
    print(f"archive : download/ {n} fichiers")
    n = add_dir(z, f"{ROOT}/scripts", "scripts")
    print(f"archive : scripts/ {n} fichiers")
    for f in DATA_JSON:
        p = f"{ROOT}/data/{f}"
        if os.path.exists(p):
            z.write(p, f"data/{f}")
    if os.path.exists(f"{ROOT}/data/schneider2026/Table1.mrt"):
        z.write(f"{ROOT}/data/schneider2026/Table1.mrt", "data/schneider2026/Table1.mrt")
    z.write(f"{ROOT}/download/REPRISE_PROJET.md", "REPRISE_PROJET.md")
with zipfile.ZipFile(OUT_ARCHIVE) as z:
    total = len(z.namelist())
    taille = os.path.getsize(OUT_ARCHIVE)
print(f"archive tour 14 : {total} fichiers, {taille/1e6:.1f} Mo -> {OUT_ARCHIVE}")
