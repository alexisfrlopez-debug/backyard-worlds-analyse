#!/usr/bin/env python3
"""Audit tour 8 : placeholders f-string, NaN, undefined, XXX, TODO dans les PDF livrés."""
import re
import fitz  # PyMuPDF

FILES = [
    "download/rapport_backyard_worlds_analyse.pdf",
    "download/proposition_jwst_cycle7_brouillon.pdf",
    "download/proposition_jwst_cycle7_en_draft.pdf",
    "download/preparation_phase1_etc_apt_mast.pdf",
    "download/plan_suivi_sol_metallicite_gnirs.pdf",
    "download/draft_note_rnaas_gaia_dr4_en.pdf",
    "download/demande_ddt_2027_top3_en.pdf",
    "download/reponse_evaluation_2026-12-15_tour10.pdf",
    "download/reponse_evaluation_2026-12-16_tour12.pdf",
    "download/reponse_evaluation_2026-12-16_tour13.pdf",
    "download/journal_empilements_science_gratuite_2026-12-16.pdf",
    "download/journal_suites_empilements_2026-12-16.pdf",
]

BAD = ["NaN", "undefined", "XXX", "TODO", "à compléter"]

for f in FILES:
    doc = fitz.open(f)
    t = "\n".join(page.get_text() for page in doc)
    doc.close()
    hits = re.findall(r"\{[a-zA-Z_][a-zA-Z0-9_]*[^}]*\}", t)
    others = [p for p in BAD if re.search(r"\b" + p + r"\b", t, re.IGNORECASE)]
    print(f.split("/")[-1])
    print("   placeholders:", hits if hits else "aucun")
    print("   mots suspects:", others if others else "aucun")
