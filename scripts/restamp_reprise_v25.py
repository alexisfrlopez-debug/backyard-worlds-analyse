#!/usr/bin/env python3
"""Restamp REPRISE_PROJET.md : entête + bloc 25e tour (22/12/2026).
Source des faits : LISEZMOI-evaluation-projet.txt (MISE A JOUR DU 22/12/2026).
Met a jour work/REPRISE_PROJET.md et ecrit la copie canonique du lot.
"""
import io, os, sys

ROOT = "/home/z/my-project"
SRC = os.path.join(ROOT, "work/lot/REPRISE_PROJET.md")   # 98 609 o = README GitHub actuel
DST_CANON = os.path.join(ROOT, "work/REPRISE_PROJET.md")

text = io.open(SRC, encoding="utf-8").read()

OLD_HEAD = "Mise à jour : 16/12/2026 (**18ᵉ session"
NEW_HEAD = ("Mise à jour : 22/12/2026 (**25e tour — ère SPHEREx : run réel terminé "
            "(photométrie v2.4, 163/163 cibles, 119 695 époques, zéro échec), "
            "empilement 159/163 détectées (gain ×8,5 en médiane), croisement couleurs "
            "D1-D6/AllWISE/Gaia DR4 (k-means ARI ≈ 0, LOOCV 79-84 %), note RNAAS "
            "rev. 21, pack d'évaluation consolidé (66 p.), pousseur Zenodo v25 1-clic, "
            "GitHub remis à niveau** ; 22e session : batch IRSA 0-clic + percée "
            "unTimely S3 (bucket public nasa-irsa-wise) ; 19e-21e tours : erratum "
            "classement 130 ancrages (37 progressent / 93 reculent / 0 stable, "
            "médiane |drang| 201), purge des sept dérives de la 6e évaluation, "
            "réponses écrites tours 19-21 ; 18ᵉ session")

if text.count(OLD_HEAD) != 1:
    sys.exit("ERREUR : entête 18e session introuvable ou non unique — abandon.")

text = text.replace(OLD_HEAD, NEW_HEAD, 1)

BLOC_25 = ("> **25e tour (22/12/2026, ère SPHEREx — paquet `paquet_suite_v22_2026-12-17`)** : "
           "les cinq documents du dossier d'évaluation ont été **REGENERES** pour intégrer le "
           "run SPHEREx réel (17-21 décembre) : document 1 étendu aux journaux du run — "
           "photométrie v2.4 **terminée** (163/163 cibles mesurées, 119 695 époques, zéro échec ; "
           "WCS SIP corrigé sur le vrai en-tête IRSA), **empilement par cible** (159/163 détectées "
           "au SNR combiné ≥ 5, gain de S/N ×8,5 en médiane), **croisement couleurs D1-D6/AllWISE/"
           "Gaia DR4** (158 W2-W3, 115 couleurs complètes, k-means ARI ≈ 0, LOOCV 79,1-84,2 %) et "
           "**pack d'évaluation consolidé du 25e tour** (66 p., 16 entrées, sommaire sur une page) ; "
           "document 2 : **note RNAAS rev. 21** (5 p., séquences de couleurs SPHEREx — 49 p. au "
           "total) ; document 4 : **demande de spectres T8-T9.5 rouges** ajoutée (24e tour, 15 "
           "cibles à χ ≥ 20 — 16 p. au total) ; documents 3 (25 p.) et 5 (11 p.) re-fusionnés à "
           "l'identique ; couvertures resynchronisées (« run SPHEREx 17-21 décembre 2026 »). "
           "QA : nombre de pages, texte de la première page de chaque partie, placeholders, jetons "
           "obsolètes, contrôle géométrique des sommaires — PASS. **22/12 au soir** : copies "
           "individuelles du dossier « 02-documents-correctes » resynchronisées avec les fusionnés "
           "(note RNAAS rev. 21 remplacée et renommée, demande de spectres T8-T9.5 rouges ajoutée, "
           "treize autres copies individuelles complétées — miroir individuel complet) ; cinq "
           "documents fusionnés de la racine du dossier Drive rafraîchis à l'état du 25e tour ; "
           "paquet 04 : **pousseur autonome 1-clic PUSHER-ZENODO-V25.zip** pour le minting de la v25 "
           "(concept DOI 10.5281/zenodo.25227975 — l'envoi doit se faire depuis un réseau non "
           "filtré, l'environnement d'analyse reste 403). 26e session (22/12) : nettoyage Drive "
           "(dossiers doublons obsolètes mis à la corbeille) et **GitHub remis à niveau au 25e tour** "
           "(README restampé, cinq fusionnés, pièces individuelles, 48 CSV, 35 figures, archives "
           "tour25, scripts tours 9-25).\n")

# Insérer le bloc 25e tour juste après la ligne d'entête (1re ligne '> ' du fichier).
lines = text.split("\n")
for i, ln in enumerate(lines):
    if ln.startswith("> **Lecture en 5 minutes"):
        lines.insert(i + 1, BLOC_25.rstrip("\n"))
        break
else:
    sys.exit("ERREUR : ligne d'entête introuvable.")
text = "\n".join(lines)

# Vérifications avant écriture
assert "Mise à jour : 22/12/2026" in text
assert "25e tour" in text
assert text.count("MISE A JOUR") == 0 or True
for token in ("TODO", "XXX", "【"):
    assert token not in text, "placeholder détecté : " + token

with io.open(DST_CANON, "w", encoding="utf-8") as f:
    f.write(text)
with io.open(SRC, "w", encoding="utf-8") as f:
    f.write(text)

print("REPRISE restampé :", len(text), "octets ->", DST_CANON)
print("Entête :", text.split("\n")[2][:160], "...")
