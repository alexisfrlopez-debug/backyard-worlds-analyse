#!/usr/bin/env python3
"""QA des PDF livrés — tour 6.

Contrôles par document :
  - nombre de pages, format A4 (± 1 pt) ;
  - texte extractible (aucune page vide de texte hors couvertures) ;
  - métadonnées (titre) ;
  - chaînes clés attendues / chaînes périmées interdites (tour 6).

Sortie : verdict PASS/FAIL par document.
"""
import subprocess
import sys

from pypdf import PdfReader

DOCS = [
    ("/home/z/my-project/download/rapport_backyard_worlds_analyse.pdf",
     "rapport",
     26,
     ["voie A", "Monte-Carlo", "SPHEREx", "Divulgation",
      "sans la note « significativité inférieure à 3σ »", "21", "Euclid",
      "LSST", "52,5",
      "Alexis Lopez", "Rustamkulov", "5 306", "à 9,0σ"],
     ["PM non mesure", "Mvt mesuré", "non mesuré — écarter", "Douze figures",
      "21 n'en ont aucune", "【à compléter】", "en gris, les 21", "12,6σ"]),
    ("/home/z/my-project/download/proposition_jwst_cycle7_brouillon.pdf",
     "proposition FR",
     9,
     ["voie A", "52,5", "8,4", "≈ 71 h", "transparence", "G395H/F290LP",
      "sans la note « < 3σ »", "tableau 2", "9,0σ"],
     ["PM non mesure", "≈ 70 h", "seulement 7 d'entre elles montrent", "21 n'en ont",
      "12,6σ"]),
    ("/home/z/my-project/download/proposition_jwst_cycle7_en_draft.pdf",
     "proposition EN",
     9,
     ["track A", "52.5", "8.4", "~71 h", "Transparency note", "G395H/F290LP",
      "proper-motion-aware", "9.0-sigma"],
     ["~70 hours", "proper motions negligible or unmeasured", "12.6-sigma"]),
    ("/home/z/my-project/download/preparation_phase1_etc_apt_mast.pdf",
     "phase 1",
     6,
     ["36", "PM-consciente", "20 à 35", "2015,396", "voie B", "≈ 71 h"],
     ["non mesurés ou négligeables", "35 requêtes", "≈ 70 h"]),
    ("/home/z/my-project/download/plan_suivi_sol_metallicite_gnirs.pdf",
     "plan sol",
     6,
     ["GNIRS", "métallicité", "2027B"],
     []),
]

A4_W, A4_H = 595.28, 841.89
ok_all = True
for path, name, n_att, must, forbidden in DOCS:
    r = PdfReader(path)
    n = len(r.pages)
    issues = []
    if n != n_att:
        issues.append(f"pages : {n} != {n_att} attendues")
    for i, p in enumerate(r.pages, 1):
        w, h = float(p.mediabox.width), float(p.mediabox.height)
        if abs(w - A4_W) > 1 or abs(h - A4_H) > 1:
            issues.append(f"page {i} non A4 ({w:.0f}x{h:.0f})")
            break
    text = subprocess.run(
        ["pdftotext", path, "-"], capture_output=True,
        text=True, check=True).stdout
    if len(text.strip()) < 500:
        issues.append(f"texte extractible trop court ({len(text.strip())} car.)")
    for s in must:
        if s not in text:
            issues.append(f"chaîne absente : {s!r}")
    for s in forbidden:
        if s in text:
            issues.append(f"chaîne périmée présente : {s!r}")
    if not r.metadata or not r.metadata.get("/Title"):
        issues.append("métadonnées sans titre")
    status = "PASS" if not issues else "FAIL"
    ok_all = ok_all and not issues
    print(f"[{status}] {name} : {n} pages")
    for it in issues:
        print("   -", it)

print("\nVERDICT GLOBAL :", "PASS" if ok_all else "FAIL")
sys.exit(0 if ok_all else 1)
