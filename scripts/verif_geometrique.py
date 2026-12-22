#!/usr/bin/env python3
"""Contrôle géométrique des pages générées (couvertures + sommaires).

Vérifie pour chaque document : (a) tous les libellés attendus sont présents
(texte normalisé sans espaces pour absorber le letter-spacing des couvertures),
(b) sur les sommaires, la dernière entrée ne chevauche pas le pied de page,
(c) aucune entrée ne déborde de la page.
"""
import fitz

DOCS = {
    "01_reponses_evaluations_journaux_execution.pdf": dict(
        som_entries=16,
        som_must=["Purge des sept dérives résiduelles — 20e tour",
                  "Pack d’évaluation consolidé — 25e tour",
                  "reponse_evaluation_2026-12-16_tour2",
                  "p. 3-9", "p. 43-48", "p. 61-66"],
        cover_must=["Réponses aux évaluations", "run SPHEREx",
                    "17-21 DÉCEMBRE 2026"]),
    "02_rapport_analyse_note_rnaas.pdf": dict(
        som_entries=2,
        som_must=["rev. 21, 5 p.", "p. 45-49", "draft_note_rnaas_gaia_dr4_en_rev21.pdf"],
        cover_must=["note RNAAS", "révision 21", "NOTE REV. 21"]),
    "03_proposition_jwst_cycle7_fr_en.pdf": dict(
        som_entries=2,
        som_must=["version française de référence (11 p.)", "p. 3-13", "p. 14-25"],
        cover_must=["91,9 h", "21 cibles", "CATÉGORIE MEDIUM"]),
    "04_demandes_temps_ddt_2027_plan_sol.pdf": dict(
        som_entries=3,
        som_must=["T8–T9.5 rouges", "demande_spectres_t8_t9_rouges.pdf", "p. 14-16"],
        cover_must=["trois demandes", "T8–T9.5 rouges", "SPECTRES T8-T9.5"]),
    "05_preparation_phase1_coordination.pdf": dict(
        som_entries=2,
        som_must=["courriel de coordination", "p. 10-11"],
        cover_must=["phase 1", "JDOX", "MAST"]),
}


def norm(s):
    return "".join(s.split())


def check(path, spec):
    print(f"== {path}")
    doc = fitz.open(path)
    issues = []

    # --- page 1 : couverture (texte normalisé contre le letter-spacing)
    cov = doc[0]
    cov_txt = cov.get_text()
    cov_norm = norm(cov_txt)
    for must in spec["cover_must"]:
        if norm(must) not in cov_norm:
            issues.append(f"couverture manque « {must} »")
    for b in cov.get_text("blocks"):
        x0, y0, x1, y1 = b[0], b[1], b[2], b[3]
        if x1 > cov.rect.width + 2 or y1 > cov.rect.height + 2 or x0 < -2 or y0 < -2:
            issues.append(f"couverture : bloc hors page {round(x0)},{round(y0)},{round(x1)},{round(y1)}")

    # --- page 2 : sommaire
    som = doc[1]
    som_txt = som.get_text()
    n_entries = sum(1 for ln in som_txt.splitlines()
                    if ln.strip().startswith("source :"))
    if n_entries != spec["som_entries"]:
        issues.append(f"sommaire : {n_entries} sources != {spec['som_entries']}")
    som_norm = norm(som_txt)
    for must in spec["som_must"]:
        if norm(must) not in som_norm:
            issues.append(f"sommaire manque « {must} »")

    footer_top = None
    body_bottom = 0
    for b in som.get_text("blocks"):
        x0, y0, x1, y1, txt = b[0], b[1], b[2], b[3], b[4]
        if x1 > som.rect.width + 2 or y1 > som.rect.height + 2 or x0 < -2 or y0 < -2:
            issues.append(f"sommaire : bloc hors page {round(x0)},{round(y0)},{round(x1)},{round(y1)}")
        if "Les documents originaux" in txt:
            footer_top = y0
    # blocs qui DÉMARRENT au-dessus du pied de page = corps du sommaire
    if footer_top is not None:
        for b in som.get_text("blocks"):
            y0, y1 = b[1], b[3]
            if y0 < footer_top and "Les documents originaux" not in b[4]:
                body_bottom = max(body_bottom, y1)
        if body_bottom > footer_top:
            issues.append(f"sommaire : corps ({round(body_bottom)}) chevauche le pied ({round(footer_top)})")

    print(f"   couverture : libellés OK ; sommaire : {n_entries} entrées, "
          f"corps jusqu'à y={round(body_bottom)} pt, pied à y={round(footer_top)} pt")
    print("   " + ("PASS" if not issues else "PROBLÈMES : " + " ; ".join(issues)))
    doc.close()
    return not issues


allok = all(check(n, s) for n, s in DOCS.items())
print("\nCONTRÔLE GÉOMÉTRIQUE :", "PASS" if allok else "ÉCHEC")
import sys
sys.exit(0 if allok else 1)
