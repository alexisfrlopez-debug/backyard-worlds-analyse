#!/usr/bin/env python3
"""QA des PDF livrés — tour 7.

Contrôles par document :
  - nombre de pages, format A4 (± 1 pt) ;
  - texte extractible (aucune page vide de texte hors couvertures) ;
  - métadonnées (titre) ;
  - chaînes clés attendues / chaînes périmées interdites (tour 7
    : S200A1, µJy, 12,6σ unifié, Žerjal/Burgasser/Honaker, rendement Y,
    note RNAAS).

Sortie : verdict PASS/FAIL par document.
"""
import subprocess
import sys

from pypdf import PdfReader

DOCS = [
    ("/home/z/my-project/download/rapport_backyard_worlds_analyse.pdf",
     "rapport",
     28,
     ["voie A", "Monte-Carlo", "SPHEREx", "Divulgation",
      "sans la note « significativité inférieure à 3σ »", "21", "Euclid",
      "LSST", "52,5", "Alexis Lopez", "Rustamkulov", "5 306", "12,6σ",
      "fente fixe S200A1", "17,8 ± 2,4", "Žerjal", "Burgasser", "Honaker",
      "SUDA", "3 004/3 006", "± 174", "10.8", "DDT 2027",
      "sondage ciblé, non exhaustif", "J194046.45+804155.2",
      "draft_note_rnaas_gaia_dr3_en.pdf"],
     ["à 9,0σ", "± 198", "Euclid Collaboration (Beaulieu", "fente fixe S1600A1",
      "s'étagent de 2,1 à 2,9σ", "PM non mesure", "Mvt mesuré",
      "non mesuré — écarter", "Douze figures", "21 n'en ont aucune",
      "【à compléter】", "en gris, les 21", "2 915/3 006",
      "1 107 appariements"]),
    ("/home/z/my-project/download/proposition_jwst_cycle7_brouillon.pdf",
     "proposition FR",
     9,
     ["voie A", "52,5", "8,4", "≈ 71 h", "transparence", "G395H/F290LP",
      "fente fixe S200A1", "12,6σ unifiés", "17,8 ± 2,4",
      "J194046.45+804155.2", "0,75, toutes t", "facteur de parallaxe",
      "modèle de rendement"],
     ["à 9,0σ", "fente fixe S1600A1", "mesurent mouvement propre et parallaxe",
      "PM non mesure", "≈ 70 h", "seulement 7 d'entre elles montrent",
      "parallaxe qui fixera magnitude absolue"]),
    ("/home/z/my-project/download/proposition_jwst_cycle7_en_draft.pdf",
     "proposition EN",
     9,
     ["track A", "52.5", "8.4", "~71 h", "Transparency note", "G395H/F290LP",
      "S200A1 fixed slit", "12.6-sigma", "17.8 ± 2.4",
      "J194046.45+804155.2", "shielded", "yield model"],
     ["immune", "S1600A1 fixed slit", "9.0-sigma",
      "measure proper motion and parallax",
      "proper motions negligible or unmeasured", "~70 hours"]),
    ("/home/z/my-project/download/preparation_phase1_etc_apt_mast.pdf",
     "phase 1",
     6,
     ["36", "PM-consciente", "20 à 35", "2015,396", "voie B", "≈ 71 h",
      "µJy", "S200A1", "952"],
     ["Flux 4,44 µm (nJy)", "fente S1600A1, source ponctuelle",
      "35 requêtes", "≈ 70 h"]),
    ("/home/z/my-project/download/plan_suivi_sol_metallicite_gnirs.pdf",
     "plan sol",
     6,
     ["GNIRS", "métallicité", "2027B", "Sonora", "920, 85", "Burgasser",
      "982, 79"],
     ["Saumon, D., & Marley, M. S., 2008"]),
    ("/home/z/my-project/download/draft_note_rnaas_gaia_dr3_en.pdf",
     "note RNAAS",
     3,
     ["Alexis Lopez", "2.25", "Burgasser", "subdwarf", "120 pc", "Table 1",
      "0.44", "Sonora", "I recommend", "173 of 177"],
     ["détectés", "Figure-free", "Gaia Collaboration (Beaulieu", "Table 2",
      "We cross-match", "We recommend", "Marocco"]),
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

# ----------------------------------------------------------- note RNAAS
# Limite officielle RNAAS : <= 1 500 mots (titre, en-têtes, légendes et
# références compris ; 150 mots réservés au résumé) — hors en-tête/pied
# de page répétés, comptés sur le texte extrait du PDF.
NOTE = "/home/z/my-project/download/draft_note_rnaas_gaia_dr3_en.pdf"
_txt = subprocess.run(["pdftotext", NOTE, "-"], capture_output=True,
                      text=True, check=True).stdout
for _pat in ("Alexis Lopez — draft working manuscript, 14 December 2026",
             "Research Note draft — Gaia DR3 anchoring of Backyard Worlds "
             "photometric distances"):
    _txt = _txt.replace(_pat, " ")
_nw = len(_txt.replace("\f", " ").split())
if _nw > 1500:
    ok_all = False
    print(f"[FAIL] note RNAAS : {_nw} mots > 1 500 (limite RNAAS)")
else:
    print(f"[PASS] note RNAAS : {_nw} mots <= 1 500 (limite RNAAS)")

print("\nVERDICT GLOBAL :", "PASS" if ok_all else "FAIL")
sys.exit(0 if ok_all else 1)
