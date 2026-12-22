# byw_soumission_v26 — Backyard Worlds × SPHEREx, 26e tour (v26)

Consolidation canonique et purge des dérives résiduelles — exécution du
Prompt 1 du 26e tour (évaluation du 21/12/2026).

## Contenu
- `rapport_consolide_v26.pdf` — le rapport d'analyse consolidé, régénéré
  depuis le générateur (41 p., 20 figures, tours 1-26, divulgation
  estampillée au tour courant) ;
- `journal_corrections_v26.pdf` — journal des 8 corrections
  (correction → preuve → statut PASS/FAIL), mécanismes ajoutés (faits
  canoniques, tests de régression, gate étendu) et liste du non-vérifié ;
- `faits_canoniques_v26.json` — la source unique de faits, régénérée depuis
  les CSV sources et consommée par tous les générateurs du projet ;
- `qa_v26.txt` — le gate étendu (couvertures, sommaires, footers,
  abstracts, renvois de figures) : 46/46 PASS sur les cinq documents
  fusionnés, le pack et les dix parties régénérées.

## Ce que le tour a corrigé (résumé)
1. DDT « ~11 h » → « ~12 h » (proposition EN §5 + tableau 4, rapport
   §10.3) — parité FR/EN rétablie ;
2. abstract de la note : 5,5× aux 120 ancrages, 5,9× aux 130 ;
3. pack de synthèse : Cycle 7 = programme des 28 W2-only (le « cœur
   cinématique Gaia » est le plan sol), 118 L/45 T, 17 400 doublons
   (137 095 − 119 695), LOOCV 79,1/82,3/84,2 % recalculés depuis
   croisement_complet.csv, 31 parallaxes 3σ, « 120 top-120 + 28 W2-only +
   15 métallicité » (et non « 121 + 42 W2-only ») ;
4. chevauchement DDT × T8–T9.5 documenté (J181011.19+654319.0,
   J194046.45+804155.2) et pilote NIRSpec re-chiffré (J102420 en propre,
   ≈ 4,4 h, hors enveloppe DDT) ;
5. plan sol §6 : airmass par site recalculées (J011705 : 66,1°/1,09
   Paranal, 70,5°/1,06 Las Campanas ; J192528 : 25,9°/2,29, 30,3°/1,98) ;
6. couverture du document 4 : « Gemini North GNIRS » (et non ESO) ;
7. renvois de figures réalignés sur les légendes (permutation 3→8, 4→3,
   5→7, 6→4, 7→5, 8→6 ; « figure 12 » → 12b ; « La figure 4 » du
   croisement devient une figure réelle) ;
8. divulgation estampillée au tour 26, « Vingt figures », compteurs de
   mots §10.8 mis à jour (1 909/164), footer de la note « 21st
   revision », phrases corrompues par les indices réparées.

## Tests
- `test_regression_v26.py` : 21 OK — rejoue les deux bugs historiques
  (alignement d'index pandas, convention de rang inversée) et l'assertion
  de non-chevauchement des listes (chevauchement DDT ∩ T8–T9.5 = les deux
  cibles documentées, 15 chaudes disjointes).

## Non vérifié (liste explicite)
ETC officiel JWST non re-sourcé (réseau filtré) ; aucun spectre test ;
actes humains bloquants (courriel BYW, soumission Note I, dépôt Zenodo
v26+ depuis un réseau non filtré) ; réajustement du modèle hiérarchique
sur les 130 ancrages (objet du Prompt 4, v29) ; filtre w3snr ≥ 3 pour les
couleurs W2–W3 des W2-only (objet du Prompt 3, v28).

Auteur : Alexis Lopez — analyse assistée Z.ai (GLM). Tous les chiffres
sont recalculables depuis les fichiers du projet.
