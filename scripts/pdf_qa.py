#!/usr/bin/env python3
"""QA des PDF livrés — tour 12.

Contrôles par document :
  - nombre de pages, format A4 (± 1 pt) ;
  - texte extractible (aucune page vide de texte hors couvertures) ;
  - métadonnées (titre) ;
  - chaînes clés attendues / chaînes périmées interdites (tour 12 :
    budget 73,3 h, liste 15, snapshots, 4 époques phasées, ancre ETC
    AB 24,5, intervalle ×1,12-1,28, cassure ajustée, DDT refondue).

Sortie : verdict PASS/FAIL par document.
"""
import subprocess
import sys

from pypdf import PdfReader

DOCS = [
    ("/home/z/my-project/download/rapport_backyard_worlds_analyse.pdf",
     "rapport",
     42,
     ["voie A", "Monte-Carlo", "SPHEREx", "Divulgation",
      "sans la note « significativité inférieure à 3σ »", "Euclid",
      "LSST", "Alexis Lopez", "Rustamkulov", "5 306", "12,6σ",
      "fente fixe S200A1", "recalibr", "4,07", "Žerjal", "Burgasser", "Honaker",
      "SUDA", "3 004/3 006", "± 174", "10.8",
      "sondage ciblé, non exhaustif", "J194046.45+804155.2",
      "120 ancrages", "0,89", "0,50", "draft_note_rnaas_gaia_dr4_en.pdf",
      "91,9 h", "Cepeda-Arroita", "photométrique", "n° 19",
      "Lutz–Kelker", "Honaker, E. J., et al. (64 auteurs", "arXiv:2612.08216",
      "arXiv:2611.35138", "arXiv:2611.37777",
      "10.9", "hiérarchique", "112 pc", "× 1,12-1,28", "Figure 16",
      "Figure 17", "pointage aveugle référencé", "quatre époques",
      "> 50–≤ 130 h", "10.11", "science gratuite", "Mohandasan", "10.13",
      "251", "Figure 18", "0/62", "129 matches fiables",
      "10.12", "Figure 19", "0/6", "10.5281/zenodo.25244354",
      "10.26131/IRSA675", "unTimely", "Essai", "229 secondes",
      "10.14", "Figure 20", "130 ancrages", "61,6 pc", "0,974",
      "2 915 candidates", "sous-naine T du halo probable"],
     ["à 9,0σ", "± 198", "Euclid Collaboration (Beaulieu", "fente fixe S1600A1",
      "s'étagent de 2,1 à 2,9σ", "PM non mesure", "Mvt mesuré",
      "non mesuré — écarter", "Douze figures", "21 n'en ont aucune",
      "【à compléter】", "en gris, les 21", "2 915/3 006",
      "1 107 appariements",
      "plafond de 75", "plafond du cycle", "le plafond est atteint",
      "9,9 h", "8,4 h", "deux époques d'abord",
      "restant inédites", "spectres NIR basse résolution",
      "n° 11)", "72,6 h",
      "— Figure 16", "— Figure 18", "— Figure 19"]),
    ("/home/z/my-project/download/journal_suites_empilements_2026-12-16.pdf",
     "journal suites",
     4,
     ["suites", "re-sondage", "0/6", "Essai", "10.5281/zenodo.25244354",
      "10.26131/IRSA675", "10.26131/IRSA580", "unTimely",
      "Dominguez-Tagle", "229", "2 052", "cap maintenu", "UltracoolSheet",
      "tour15", "figure 19", "COSMOS", "Euclid Data Space",
      "aucune préemption", "6 candidates"],
     ["TODO", "【", "à compléter"]),
    ("/home/z/my-project/download/proposition_jwst_cycle7_brouillon.pdf",
     "proposition FR",
     11,
     ["voie A", "52,5", "16,8", "91,9 h", "catégorie Medium", "transparence",
      "G395H/F290LP", "fente fixe S200A1", "12,6σ unifiés",
      "J194046.45+804155.2", "modèle de rendement", "Cepeda-Arroita",
      "snapshot", "quatre époques", "phasées sur le facteur de parallaxe",
      "≈ 8 mas", "contingence", "21", "réduction",
      "acquisition", "WATA", "67 mas", "93 %"],
     ["à 9,0σ", "fente fixe S1600A1", "mesurent mouvement propre et parallaxe",
      "PM non mesure", "≈ 70 h", "seulement 7 d'entre elles montrent",
      "ferme la troisième époque", "plafond", "inédites (0/28",
      "9,9 h", "rapport médian de 0,44", "en option, l'établirait",
      "72,6 h", "12,6 h pour les 21 époques",
      "P(Y) ≥ 0,75"]),
    ("/home/z/my-project/download/proposition_jwst_cycle7_en_draft.pdf",
     "proposition EN",
     12,
     ["track A", "52.5", "16.8", "91.9 h", "Medium category", "Transparency note",
      "G395H/F290LP", "S200A1 fixed slit", "12.6-sigma",
      "J194046.45+804155.2", "shielded", "yield model", "Cepeda-Arroita",
      "snapshot", "four", "parallax-phased", "contingency", "reduction",
      "acquisition", "WATA", "67 mas", "93%"],
     ["immune", "S1600A1 fixed slit", "9.0-sigma",
      "measure proper motion and parallax",
      "proper motions negligible or unmeasured", "~70 hours", "cycle cap",
      "~9.9 h", "rests on that number", "72.6 h",
      "P(Y) >= 0.75", "firm parallax factor"]),
    ("/home/z/my-project/download/preparation_phase1_etc_apt_mast.pdf",
     "phase 1",
     7,
     ["36", "PM-consciente", "20 à 35", "2015,396", "voie B",
      "µJy", "S200A1", "952", "34/35 criblées",
      "byw_metallicite_file_dr4",
      "AB 24,5", "byw_bruit_par_cible", "byw_voieB_epoques_parallaxe",
      "byw_champs_references_gaia", "anonymisation", "WATA-CLEAR",
      "Sohn 2026", "phasées"],
     ["Flux 4,44 µm (nJy)", "fente S1600A1, source ponctuelle",
      "35 requêtes", "≈ 70 h", "AB 24-25",
      "conformes aux sensibilités publiées", "plafond atteint",
      "32 candidates criblées", "Deux champs Y en attente",
      "AB 22,1", "2 mag de moins", "planchers", "3 champs en attente",
      "détectable à F444W"]),
    ("/home/z/my-project/download/plan_suivi_sol_metallicite_gnirs.pdf",
     "plan sol",
     7,
     ["GNIRS", "métallicité", "2027B", "Sonora", "920, 85", "Burgasser",
      "982, 79", "15 candidates", "noyau 2027B", "extension 2028A", "120 parallaxes",
      "byw_metallicite_file_dr4", "CONDITIONNELLE"],
     ["Saumon, D., & Marley, M. S., 2008", "annoncée pour décembre 2026",
      "a livré 22 parallaxes", "Pourquoi ces sept"]),
    ("/home/z/my-project/download/demande_ddt_2027_top3_en.pdf",
     "DDT",
     4,
     ["NIRSpec", "S200A1", "Cepeda-Arroita & Rebolo",
      "Gaia DR4", "SPHEREx", "J194046.45+804155.2",
      "pilot", "1 [0-3]", "28.5", "50.1", "S/N", "80–106", "12 h",
      "yield model", "91.9 h", "snapshot"],
     ["17.8", "2.4", "cycle cap", "Novelty window: Euclid", "Gaia DR3",
      "by every available metric", "P(Y) ≥ 0.75", "39–69", "93–124",
      "72.6 h", "closing window"]),
    ("/home/z/my-project/download/draft_note_rnaas_gaia_dr4_en.pdf",
     "note RNAAS",
     3,
     ["Alexis Lopez", "Burgasser", "subdwarf", "Table 1",
      "Sonora", "conditional", "171 of 177", "astrometrically unreliable",
      "Lutz", "Honaker",
      "×1.12–1.28", "112", "hierarchical", "deferred",
      "Submission is therefore conditional", "1.25", "J110428"],
     ["détectés", "Figure-free", "Gaia Collaboration (Beaulieu", "Table 2",
      "We cross-match", "We recommend", "Marocco", "a Real 1.12",
      "offset real", "dphot ≤ 120", "dphot &gt; 120",
      "27% Nearby Offset", "submission-ready", "Split at 120 pc"]),
    ("/home/z/my-project/download/reponse_evaluation_2026-12-16_tour12.pdf",
     "réponse tour 12",
     3,
     ["huit suggestions", "hiérarchique", "112 pc", "× 1,12-1,28",
      "cassure ajustée", "conditionnelle", "refond", "snapshot",
      "pointage aveugle référencé", "quatre époques", "73,3 h",
      "AB 24,5", "budget de bruit", "validation croisée", "0,916",
      "dérive", "LISEZMOI", "anonymisation", "J162509", "J010951"],
     ["à faire", "TODO", "【"]),
    ("/home/z/my-project/download/journal_empilements_science_gratuite_2026-12-16.pdf",
     "journal empilements",
     4,
     ["suggestion P4", "différée", "251", "123 types", "Y0/Y1",
      "zéro doublon externe", "62 candidates", "0/62", "J181011",
      "0,76", "PISTE, sans statut de preuve", "129 matches fiables",
      "ΔW2 médiane −0,03", "cap maintenu", "IRSA", "Zenodo",
      "byw_spherex_dr1_empilement.csv", "tour14"],
     ["TODO", "【", "à compléter"]),
    ("/home/z/my-project/download/reponse_evaluation_2026-12-16_tour13.pdf",
     "réponse tour 13",
     3,
     ["quatre faiblesses restées ouvertes", "RUWE", "1,04", "J192402",
      "16,941 ± 3,355", "2,468 ± 2,721", "surestimait", "T9,5",
      "tour13_coherence.py", "23 contrôles", "10.5281/zenodo.25254331",
      "v13", "différée sur décision de l'auteur", "P4"],
     ["TODO", "【"]),
    ("/home/z/my-project/download/reponse_evaluation_2026-12-16_tour18.pdf",
     "réponse tour 18",
     2,
     ["consignes différées", "J133928", "910 km/s", "61,6 pc", "0,974",
      "2 915", "96 contreparties dans 2″", "78 autres sont des étoiles de champ fortuites", "16", "10 nouvelles",
      "130 ancrages", "91", "38", "228", "248",
      "14 → 23", "BLOQUÉ (réseau)", "EXÉCUTÉ", "2431 → 248",
      "incompatibilité", "sous-naine T du halo probable",
      "SIMBAD", "9,98", "5,8 mas/an"],
     ["TODO", "【", "à compléter", "910 km/s réels", "vitesse mesurée"]),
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
NOTE = "/home/z/my-project/download/draft_note_rnaas_gaia_dr4_en.pdf"
_txt = subprocess.run(["pdftotext", NOTE, "-"], capture_output=True,
                      text=True, check=True).stdout
for _pat in ("Draft Research Note — Gaia DR4 anchors vs the Backyard Worlds "
             "2026 photometric distances — 16 Dec 2026, 17th revision",
             "Working draft, not submitted. Numbers recomputable from the "
             "released CSV files. AI-assisted draft (Z.ai/GLM) under the "
             "responsibility of the author."):
    _txt = _txt.replace(_pat, " ")
# numéros de page seuls
import re as _re
_txt = _re.sub(r"(?m)^\s*\d+\s*$", " ", _txt)
_nw = len(_txt.replace("\f", " ").split())
if _nw > 1500:
    ok_all = False
    print(f"[FAIL] note RNAAS : {_nw} mots > 1 500 (limite RNAAS)")
else:
    print(f"[PASS] note RNAAS : {_nw} mots <= 1 500 (limite RNAAS)")

print("\nVERDICT GLOBAL :", "PASS" if ok_all else "FAIL")
sys.exit(0 if ok_all else 1)
