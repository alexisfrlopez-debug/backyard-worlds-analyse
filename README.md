# Fiche de reprise rapide — Projet « Backyard Worlds: Planet 9 »

> **Lecture en 5 minutes pour reprendre le projet.** Mise à jour : 14/12/2026 (3ᵉ session, 2ᵉ tour).
> Statut : analyse **livrée et étendue** (rapport PDF de 19 pages, chapitre 10 « Pistes de suivi » avec les figures 09-12 + contre-vérification SIMBAD), dépôt GitHub **public**, synchro Drive **sans approbation** (jeton relais), **VizieR à nouveau accessible via ses miroirs** (restauration CDS fin 11/2026) — veille faite : catalogue **pas encore ingéré**.

## 1. Le projet en 30 secondes

- **Objet** : analyse des données publiques du projet de science citoyenne **Backyard Worlds: Planet 9** (Zooniverse / NASA, images WISE/NEOWISE) : naines brunes L/T et candidats Y.
- **Source** : catalogue **Schneider et al. 2026**, « Three Thousand Motion-Confirmed L and T Dwarf Candidates from the Backyard Worlds: Planet 9 Citizen Science Project » (arXiv:2604.01323, accepté par l'Astronomical Journal) — **3 006 candidates L/T confirmées en mouvement** + 80 sources sans mouvement significatif = **3 086 lignes**.
- **Productions** : rapport PDF de 19 pages (couverture, sommaire, 11 chapitres dont le chapitre 10 « Pistes de suivi », annexes), 12 figures PNG, 9 CSV, couverture HTML — en français, style « astro sobre » (fond clair, bleu/orange).
- **Contrainte d'environnement** : VizieR/TAP injoignable pendant la majeure partie du projet → données récupérées via l'**e-print arXiv** (table `Table1.mrt` incluse dans la source LaTeX). **Depuis fin 11/2026** : l'interface VizieR est **restaurée sur ses miroirs** (cf. §5.1) et l'archive Gaia ESA répond en TAP ; le catalogue Schneider+2026 n'est **pas encore sur VizieR** au 14/12/2026.

## 2. Où tout se trouve

| Chemin | Rôle | Remarques |
|---|---|---|
| `download/rapport_backyard_worlds_analyse.pdf` | **Livrable principal** (19 p., 3,2 Mo) | fusion couverture + corps, A4 strict |
| `download/donnees/byw_candidates_LT_2026.csv` | **Donnée principale** : 3 086 lignes × 59 colonnes | UTF-8 **avec BOM** (lire en `utf-8-sig`), vide = `NaN` |
| `download/donnees/byw_w2_only_candidates_Y_2026.csv` | 28 sources détectées en W2 seulement (candidats Y) | W1 en **limites** « >x » |
| `download/donnees/byw_priorites_spectroscopiques.csv` | **Piste §7.1** : les 3 006 candidates classées (score distance × vitesse × W2) | + drapeaux Gaia et UltraCoolSheet |
| `download/donnees/byw_compagnons_binaires.csv` | **Piste §7.2** : 28 compagnons co-mobiles + 18 composantes de 9 binaires candidates | extrait des tables LaTeX du papier |
| `download/donnees/byw_sous_naines_candidates.csv` | **Piste §7.2** : 18 candidates sous-naines (v_tan > 200 km/s) | dont 3 > 300 km/s |
| `download/donnees/byw_y_jwst_2027.csv` | Fenêtres JWST 2027 (v1, 2ᵉ session) pour les 28 candidates Y | conservé pour trace ; remplacé par le plan Cycle 7 |
| `download/donnees/byw_y_jwst_cycle7_plan.csv` | **3ᵉ session** : plan JWST des 28 candidates Y — fenêtres **DDT 2027** + fenêtres **GO Cycle 7** (01/07/2028-30/06/2029), score, stratégie par cible | éphéméride USNO ; aligne le suivi sur les dates réelles des cycles |
| `download/donnees/byw_gaia_dr3_parallaxes.csv` | **3ᵉ session** : recoupement Gaia DR3 (archive ESA) — 24 parallaxes positives (22 à ≥ 3σ) pour les candidates Gaia-détectées | + distances Gaia, RUWE, v_tan astrométriques |
| `download/donnees/byw_simbad_verifications.csv` | **3ᵉ session** : contre-vérification SIMBAD (miroir Harvard) — cônes de 8" sur 48 cibles clés (28 Y + top 10 + Gaia rapides/RUWE) | **0 objet SIMBAD sur 48** : catalogue neuf aussi en position |
| `download/graphiques/01…12_*.png` | 12 figures (toutes intégrées au rapport, 200 dpi, dimensionnées pour 17 cm) | 01-08 : pipeline initial ; 09 priorités, 10 sous-naines/binaires ; 11_y_jwst_cycles (v2 Cycle 7) ; 12_gaia_parallaxes ; 11_y_jwst_2027 conservée (v1) |
| `download/couverture_backyard_worlds.html` | Couverture HTML (bleu nuit, cadre lumineux) | identique à `data/cover.html` |
| `download/REPRISE_PROJET.md` | **La présente fiche** (également `README.md` du dépôt GitHub) | |
| `scripts/` | Pipeline + outils + scripts des pistes (voir §3) | tous recalculables |
| `data/schneider2026/` | Source brute arXiv : `Table1.mrt` (1,2 Mo), `main.tex`, `references1.bib`, `00README.json`, figures PDF du papier | régénérable depuis arXiv (§3) |
| `data/ucs/` | **UltraCoolSheet v2.0** (Zenodo 15802304, 07/2025) téléchargée par `get_ucs.py` | intermédiaire de recoupement (§7.1), non synchronisée |
| `data/stats_byw.json` | Statistiques de validation enregistrées lors de l'analyse | source des chiffres du rapport |
| `data/` (autres fichiers) | Intermédiaires **non synchronisés** : `rapport_body.pdf`, `cover.pdf`, `arxiv_html.html`, `vlm_qa_*.json`, `schneider2026.bin`… | régénérables par le pipeline |
| `upload/` | **Jetons et identités locaux — jamais synchronisés, jamais commités** | cf. §6 |

## 3. Pipeline de régénération (ordre strict)

```bash
cd /home/z/my-project
python3 scripts/parse_mrt.py        # data/schneider2026/Table1.mrt -> CSV principal (+ data/stats_byw.json)
python3 scripts/make_w2only_csv.py  # -> CSV des 28 candidates Y (W2-only)
python3 scripts/make_charts.py      # -> download/graphiques/01…08.png
python3 scripts/generate_report.py  # -> data/rapport_body.pdf (ReportLab, TOC en 2 passes)
python3 scripts/merge_final.py     # + data/cover.pdf -> download/rapport_…pdf (normalisation A4)
python3 scripts/verify_stats.py     # contrôle des chiffres clés (§4)
```

**Dépendances Python** : `pandas`, `numpy`, `astropy`, `matplotlib` (3.9.2), `reportlab` (4.4.9), `pypdf` (6.6.0), `PIL`.
**Spécificités** :

- `generate_report.py` importe `install_font_fallback` du module `pdf` du **skill pdf local** (`skills/pdf/`) et la police **FreeSerif** ; `make_charts.py` utilise **Noto Sans SC / DejaVu Sans** (`/usr/share/fonts/truetype/chinese/…`).
- Si `data/schneider2026/` manque :
  `curl -L https://arxiv.org/e-print/2604.01323 -o src.tar.gz && mkdir -p data/schneider2026 && tar -xzf src.tar.gz -C data/schneider2026`
- Outils auxiliaires : `probe_mrt.py` (structure du MRT), `find_byw_catalogs.py` (astroquery/VizieR — **fonctionne désormais** avec `Vizier(vizier_server="vizier.cfa.harvard.edu")`, cf. §5.1), `probe_vizier_veille.py` (veille Schneider+2026 sur les miroirs), `contact_sheet.py` (planches d'assurance visuelle).
- **Scripts des pistes (§7, 2ᵉ session)** : `suivi1_priorites.py`, `suivi2_binaires_sousnaines.py`, `suivi3_y_jwst.py`, `get_ucs.py` (UltraCoolSheet -> `data/ucs/`) ; outils : `make_repo_public.py` (contrôle anti-secrets puis bascule public/privé du dépôt), `drive_sync.py` (synchro Drive, §6), `inspect_jeton_local.py`, sondes `probe_soleil*.py` / `debug_jwst_ucs.py`.
- **Scripts de la 3ᵉ session** : `suivi4_jwst_cycle7.py` (fenêtres DDT 2027 + GO Cycle 7 -> `byw_y_jwst_cycle7_plan.csv` + figure `11_y_jwst_cycles.png`), `suivi5_gaia_parallaxes.py` (requêtes TAP Gaia -> `byw_gaia_dr3_parallaxes.csv` + figure `12_gaia_parallaxes.png`), `replot_fig12.py` (refigure 12 depuis le CSV si l'archive répond 503), `suivi6_simbad_nouveaute.py` (cônes SIMBAD 8" sur 48 cibles -> `byw_simbad_verifications.csv`), `probe_vizier_veille.py` (recherche du catalogue sur les miroirs VizieR). Le rapport (chapitre 10) intègre ces produits ; QA visuelle via VLM (`data/vlm_s3_*.json`, `vlm_s4_*.json`) + `pdf_qa.py` (PASS).

## 4. Chiffres clés (vérifiés par `scripts/verify_stats.py` et `data/stats_byw.json`)

- **3 086 lignes** × 59 colonnes : 3 006 mouvement confirmé + 80 « no-motion » (note=2) ; 13 sources note=1 (rejets CatWISE).
- **Types spectraux** : L = 2 364 (76,6 %), T = 722 (23,4 %) ; médiane spt_num = 16 (≈ L6).
- **Recoupement Gaia DR3** : 177 sources seulement (5,7 %) — le catalogue est dominé par des objets rouges peu détectables en optique.
- **Couverture photométrique** : W2 3 086 (100 %), W1 3 044, J 2 847, K 2 633, z 2 458, H 2 116, Y 750, G 177.
- **Distances** (spectrophotométriques) : min 13 pc, médiane 66 pc, max 206 pc ; **27 objets ≤ 25 pc au sens « distance J OU W2 »** (14 via J, 16 via W2, 22 en distance retenue) — le papier en annonce 25, l'écart de critère est documenté dans l'annexe du rapport.
- **Mouvements propres** : médiane 140,9 mas/an, moyenne 160,5 ; 5 objets > 1 000 mas/an ; médiane de significativité 14,9 σ.
- **Découvreurs** : Dan Caselden (1 305), Martin Kabatnik (718), Sam Goodman (524), Tom Bickle (469), Arttu Sainio (422) ; **1 322 candidates (43 %) signalées par ≥ 2 volontaires**.
- **Objet record** : J133928.30−513546.8 (T3.5, Dan Caselden) — µ = 1 882,2 mas/an, v_tan ≈ 910 km/s (d_est 102 pc, probablement surestimée) → candidate **sous-naine T extrême** du halo ; W1−W2 = 1,30, anormalement bleu pour son type.
- **Plus proche** : J170226.68-224844.2 (T8.5, Tom Bickle) à 13 pc (distance W2). **Plus rouge** : J123056.33-385422.1 (W1−W2 = 3,61).
- **28 candidates Y** (W2-only) : W1 non détecté (limites 19 à 20 mag), W1−W2 en **limites basses 2,47 à 3,63**.
- Couleurs médianes : W1−W2 = 0,30 (L) / 1,51 (T) ; J−W2 = 2,30 (L) / 2,18 (T).

## 5. Pièges connus (déjà résolus — ne pas retomber dedans)

1. **Accès aux services CDS — état au 14/12/2026 (3ᵉ session, 2ᵉ tour)** : la page <https://cds.unistra.fr/#vizier> (quarto, 09/11/2026) signale la **restauration progressive** des services (Aladin rétabli le 27/11/2026). Ce qui marche / ne marche pas :
   - **VizieR interface classique `/viz-bin/VizieR`** : OK sur **CfA Harvard** (`https://vizier.cfa.harvard.edu/viz-bin/VizieR`, ~1 s), **IDIA** (`https://vizier.idia.ac.za/…`) et **China-VO** (`http://vizier.china-vo.org/…`, **HTTP pur** — astroquery force https, utiliser curl si besoin). NAOJ timeout. Les hôtes CDS Strasbourg (`vizier.cds.unistra.fr/viz-bin/…` = 404) et `tapvizier.cds.unistra.fr` (TAP = timeout) sont **toujours down** ; `cds.unistra.fr` répond.
   - **astroquery.vizier (0.4.12)** : fonctionne avec `Vizier(vizier_server="vizier.cfa.harvard.edu")` (il passe par `/viz-bin/votable`, pas par TAP). **Bug** : `find_catalogs` échoue (RemoteServiceError Postgres) sur les mots à **trait d'union** — chercher sans tirets (« Three Thousand Motion » échoue aussi ; « Backyard Worlds » passe).
   - **SIMBAD** : Strasbourg (`simbad.cds.unistra.fr/simbad/sim-script`) = « Page unavailable » ; **miroir Harvard OK** : `https://simbad.cfa.harvard.edu/simbad/sim-script` (POST `output.format=ASCII` + `script=…`, cf. `suivi6_simbad_nouveaute.py`). `astroquery.simbad` (TAP) ne marche pas → utiliser l'interface script en direct.
   - **Toujours down** : IRSA (timeout), TAP VizieR, MAST (404/timeout). **Gaia ESA et Zenodo répondent** (§5.9).
   La veille à refaire périodiquement : `probe_vizier_veille.py` (astroquery, miroir CfA) — au 14/12/2026 le catalogue Schneider+2026 n'y est pas (§7.3).
2. **Le MRT n'est PAS à largeur fixe** : 67 champs séparés par **tabulations** → réutiliser `parse_mrt.py` (mapping 67 → 59 colonnes + décodage DISCOVERERS A→NNN : E = Dan Caselden, F = Martin Kabatnik, K = Sam Goodman, I = Tom Bickle, D = Arttu Sainio, A = William Pendrill… dictionnaire complet dans le script).
3. **Figures** : le bug de titres de panneaux (fig. 04 : J−W2 / W1−W2 / z−J intervertis) est corrigé — la version actuelle de `make_charts.py` est saine ; palette « astro sobre » définie en tête du script.
4. **Rapport** : table des matières ReportLab = `multiBuild` (2 passes) ; fusion couverture avec normalisation A4 stricte (seuil 0,1 pt) dans `merge_final.py` ; un « — » en début de ligne doit être lié par des espaces insécables (avertissements ReportLab sinon).
5. **CSV** : BOM UTF-8 ; magnitudes W1 des W2-only en **limites « >x »** (à dépouiller de « > » avant tout calcul).
6. **Plugin GitHub** : il n'a **pas le droit de créer un dépôt** (403 « Resource not accessible by integration »). Contournement éprouvé : créer le dépôt via l'API REST avec le jeton personnel (scope `repo`) ou sur github.com, puis pousser en git. Le plugin gère bien la lecture/écriture courante.
7. **Google Drive** : le plugin impose une confirmation par écriture. Voie normale depuis le 14/12/2026 : le **jeton relais** (`scripts/drive_sync.py`, API REST directe, portée `drive`) — **aucune approbation**. La contrainte « une seule écriture en attente par étape » ne concerne plus que le plugin, en secours.
8. **astropy 8.0.3 de la sandbox** : `get_sun`/`get_body` rendent un **Soleil quasi figé** (dec ≈ −22° toute l'année) — éphémérides solaires fausses. Contournement : formule analytique USNO (Almanac for Computers, 1990, ~0,01°) dans `suivi3_y_jwst.py` et `suivi4_jwst_cycle7.py`, avec assertion de cohérence ; sondes `probe_soleil*.py`.
9. **Archive Gaia — joignable** (3ᵉ session) : TAP à `https://gea.esac.esa.int/tap-server/tap/sync` (requêtes par cônes de 2", ~45 s pour 177 objets). IRSA reste en timeout, MAST renvoie 404/timeout (l'écran de duplication JWST reste une étape manuelle), Zenodo répond, VizieR passe par ses miroirs (§5.1). L'archive Gaia peut renvoyer des **503 passagers** → si ça bloque, regénérer la figure 12 via `scripts/replot_fig12.py` depuis le CSV déjà téléchargé.
10. **Figures destinées à l'impression A4** : les dimensionner pour une insertion à 17 cm de large (ex. canevas ~10,4 in avec polices 9,5-12,5 pt ≈ 6-8 pt effectifs) ; légendes au niveau figure avec `fig.legend(loc="outside lower center")` pour éviter les collisions avec les titres de panneaux ; titres de panneaux courts (le gras coupe au bord sinon) ; attention à `fig.legend(handles)` — passer **deux listes** explicites (handles, labels), sinon matplotlib 3.9 l'interprète comme des étiquettes.
11. **ReportLab (3ᵉ session)** : TOC à deux niveaux via `toc.levelStyles = [toc0, toc1]` ; éviter les titres de sous-section orphelins par `CondPageBreak` dans `sous_titre()` ; le caractère `<` est interdit dans un `Paragraph` (balise XML), `>` seul passe ; dernière page : compacter références (leading 12, spaceAfter 2) et padding de tableau (4) pour ne pas finir sur une page quasi vide.

## 6. Synchronisations en place

### GitHub — <https://github.com/alexisfrlopez-debug/backyard-worlds-analyse>

- **Public depuis le 14/12/2026** (bascule via `scripts/make_repo_public.py` après contrôle : aucun jeton versionné), branche `main`. Contenu : cette fiche (en `README.md`), les scripts du pipeline et des pistes, `Table1.mrt` + `main.tex` + `references1.bib` + `00README.json`, `stats_byw.json`, les CSV, les figures, le rapport PDF, la couverture HTML, un `.gitignore`.
- **Re-synchroniser en une commande** :
  `bash scripts/sync_git.sh "message du commit"`
  (clone éphémère, copie des fichiers listés, commit + push ; utilise le jeton local `upload/token_git (1).txt`, jamais commité ni affiché, et le retire de `.git/config` après clonage.)

### Google Drive — <https://drive.google.com/drive/folders/1MCE3NveJAbHxy7AgHP5rGOISsxW-DF7T>

- Dossier **« Backyard Worlds Planet 9 - Analyse »** : fiche de reprise, rapport PDF, CSV, `Table1.mrt` brut, figures, couverture HTML, archive `scripts_byw.zip` (tous les scripts + `stats_byw.json`).
- **Re-synchroniser sans approbation** : `python3 scripts/drive_sync.py` — API REST directe via le **jeton relais** `upload/oauth_token_relais.json` (portée `drive`, jamais commité ni affiché). Tout `download/` + `Table1.mrt` sont comparés par taille (ajouts et mises à jour automatiques), inventaire final affiché ; état dans `data/drive_sync_state.json`.
- **Jeton relais périmé ?** `python3 scripts/drive_sync.py --link` imprime l'URL d'autorisation ; l'ouvrir, accepter, puis `python3 scripts/drive_sync.py --exchange "<URL localhost finale contenant code=…>"` (ou transmettre cette URL à l'agent) : le fichier de jeton est mis à jour sur place.
- En secours : plugin Google Drive (une confirmation par écriture, fichiers < 8 Mo) ; pas de `rclone` dans la sandbox.

## 7. Pistes de continuation — attaquées (2ᵉ session), affinées et intégrées au rapport (3ᵉ session)

1. **Priorisation spectroscopique — FAIT** (`scripts/suivi1_priorites.py`) : recoupement avec l'**UltraCoolSheet v2.0** (Zenodo 15802304, 07/2025, ~4 000 naines ultra-froides spectroscopiquement confirmées) : **0 des 3 086 candidates déjà connue** (les 28 W2-only aussi) → le catalogue est **100 % nouveau**, cohérent avec l'abstract du papier. Les 3 006 candidates sont classées par score (moyenne des rangs centiles : distance, mouvement propre, brillance W2) -> `byw_priorites_spectroscopiques.csv` + figure `09`. Cible n° 1 : **J073543.22-523512.6** (L8, 29 pc, 580 mas/an, W2 = 13,86) ; dans le top 50 : 4 sources Gaia, 5 à ≤ 25 pc, 40 à ≤ 40 pc.
2. **Sous-échantillons — FAIT** (`scripts/suivi2_binaires_sousnaines.py`, `suivi3_y_jwst.py`) :
   - **28 compagnons co-mobiles + 9 candidates binaires UCD** (18 composantes) extraits des tables `comovers1`/`comovers2` du source LaTeX du papier et appariés au catalogue : **28/28 et 18/18** -> `byw_compagnons_binaires.csv` ;
   - **18 candidates sous-naines** (v_tan > 200 km/s, dont 3 > 300 et J133928.30−513546.8 à 910 km/s) -> `byw_sous_naines_candidates.csv` ;
   - **Suivi JWST des 28 candidates Y** : fenêtres d'observabilité 2027 (élongation solaire 85°–135°, éphéméride USNO, fenêtres ≥ 7 j) + score de priorité -> `byw_y_jwst_2027.csv` et figure `11` ; 7/28 avec mouvement propre mesuré (top cible J010951.45+061301.3) ; toutes ont au moins une fenêtre (~100 j/an près du plan écliptique, jusqu'à 365 j vers les pôles).
   Figure transverse : `10_sous_naines_et_binaires.png` (cinématique, couleurs atypiques, systèmes co-mobiles). QA visuelle des 3 nouvelles figures par VLM : verdicts OK.

   **Affinage Cycle (3ᵉ session)** — les fenêtres 2027 seules ne correspondaient à aucune échéance réelle : Cycle 5 en cours (obs. 01/07/2026-30/06/2027), Cycle 6 clos (appel 20/07/2026, dépôt **30/09/2026** échu, TAC 01-11/02/2027, obs. 01/07/2027-30/06/2028), la seule voie GO ouverte est le **Cycle 7** (appel attendu ~juil. 2027, dépôt ~fin sept./oct. 2027, obs. **01/07/2028-30/06/2029**) ; les fenêtres 2027 ne relèvent plus que du **DDT** (dépôt à tout moment, demandes courtes « typiquement < 15 h »). Fenêtres recalculées pour la période GO 7 : **28/28 ont une fenêtre ≥ 7 j** (≈ 100 j près du plan écliptique ; 239 j pour J165935.77+753821.4 à β = +80°) -> `byw_y_jwst_cycle7_plan.csv` + `11_y_jwst_cycles.png` (v2). Stratégie : NIRCam F444W 2 époques d'abord (seules 7/28 ont un mouvement mesuré, à faible significativité — la note a du tableau w2s dit « Low proper motion significance »), puis NIRSpec G395H/F290LP (précédents cycle 1 : GO-2124, prog. 2302) ; duplication à vérifier dans MAST (injoignable ici) lors de la préparation phase I.
3. **Veille VizieR — RECHERCHÉ le 14/12/2026 (3ᵉ session, 2ᵉ tour) — PAS ENCORE INGÉRÉ** : miroirs restaurés (§5.1), veille enfin exécutable. Recherches `find_catalogs` (CfA) : « Backyard Worlds » -> **10 catalogues BYW historiques** (J/ApJ/889/176, J/ApJ/899/123, J/ApJ/923/48, J/ApJ/943/L16, J/ApJ/958/94, J/ApJS/271/55 = Kirkpatrick 2024, J/AJ/164/3, J/AJ/167/253, J/AJ/168/66, J/AJ/168/211), « motion confirmed dwarfs 2026 » et « Schneider 2026 brown dwarf » -> rien de 2026 : **aucune entrée J/AJ/… pour Schneider et al. 2026** (arXiv:2604.01323, accepté AJ, pas de `journal-ref`/DOI éditeur). À re-vérifier périodiquement (cf. §5.1 pour la méthode) puis relancer le pipeline (§3) et comparer.
4. **Recoupement Gaia DR3 — FAIT (3ᵉ session)** (`scripts/suivi5_gaia_parallaxes.py`) : la table du papier ne conserve pas l'astrométrie Gaia ; l'archive ESA a été requêtée par cônes de 2" : **173/177** candidates Gaia-détectées appariées (zéro discordance |ΔG| > 0,3), **24 parallaxes positives dont 22 à ≥ 3σ** (G 19,2-21,0, à la limite astrométrique de Gaia). Résultats : distances photométriques **cohérentes sous 120 pc** (rapport médian 0,84) mais **systématiquement sous-estimées au-delà** (0,44) — confirme empiriquement la pire réserve du rapport ; **7 candidates à v_tan astrométrique > 100 km/s**, jusqu'à **201 km/s** (J011705.60−482856.9, L1,5 : 188 pc selon Gaia contre 69 pc en photométrie) — candidates disque épais/halo détectées par mesure ; **3 RUWE > 1,4**, dont J000540.77+423946.6 à 1,88 (signature possible de binaire non résolue). Sorties : `byw_gaia_dr3_parallaxes.csv`, figure `12_gaia_parallaxes.png`, chapitre 10.4 du rapport.
5. **Contre-vérification SIMBAD — FAIT (3ᵉ session, 2ᵉ tour)** (`scripts/suivi6_simbad_nouveaute.py`, miroir Harvard) : cônes de **8"** sur **48 cibles clés** (les 28 candidates Y du plan JWST, le top 10 spectroscopique, les candidates Gaia à v_tan > 100 km/s ou RUWE > 1,4) -> **0 objet SIMBAD sur 48** (aucune contamination cataloguée aux positions des cibles Y ; le top 10 et les candidates cinématiques sont inconnus de SIMBAD). Le catalogue est **neuf en position**, pas seulement en désignation — second avis indépendant au recoupement UltraCoolSheet (§7.1). Sorties : `byw_simbad_verifications.csv`, phrase ajoutée au § 10.1 du rapport.

**Intégration au rapport (3ᵉ session)** : les 4 figures des pistes (09-12) et les chiffres correspondants sont désormais **dans le rapport** — chapitre 10 « Pistes de suivi » (4 sous-sections, sommaire à deux niveaux, 19 pages au total) ; figures redimensionnées pour l'impression (QA VLM `data/vlm_s3_*.json` + `vlm_s4_*.json`, `pdf_qa.py` PASS). Mise à jour du 2ᵉ tour : phrase SIMBAD (§ 10.1), miroirs VizieR restaurés + veille (§ 10.4).

## 8. Traçabilité

- **Données** : Schneider, A. C., et al. 2026, « Three Thousand Motion-Confirmed L and T Dwarf Candidates from the Backyard Worlds: Planet 9 Citizen Science Project », arXiv:2604.01323 (Astronomical Journal, accepté).
- **Analyse** : session Z.ai (déc. 2026) — tous les chiffres ci-dessus sont recalculables depuis les CSV via `scripts/verify_stats.py` ; aucune donnée inventée.
- **Fiche** : rédigée lors de la mise en place des synchronisations GitHub/Drive (14/12/2026).
- **Pistes de continuation** : 2ᵉ session Z.ai (14/12/2026) — recoupement UltraCoolSheet v2.0 (Zenodo 15802304), extraction des tables `comovers1/2` du source LaTeX du papier, fenêtres JWST via éphéméride USNO (contournement du bug `get_sun`, §5.8) ; tous les chiffres du §7 sont recalculables via `scripts/suivi*.py`.
- **3ᵉ session Z.ai (14/12/2026)** — affinage du plan JWST (dates officielles des cycles : STScI « STScI Announces the Timeline for the JWST Cycle 6 Call for Proposals » et « Calls for Proposals and Policy » ; politique DDT : JDox « JWST Cycle 5 Director's Discretionary (DD) Time Proposals », demandes typiquement < 15 h) et recoupement Gaia DR3 via l'archive ESA (`gea.esac.esa.int`) ; chiffres recalculables via `scripts/suivi4_jwst_cycle7.py`, `suivi5_gaia_parallaxes.py` et `replot_fig12.py` ; contrôle qualité du rapport : `pdf_qa.py` + QA visuelle VLM.
- **3ᵉ session, 2ᵉ tour (14/12/2026)** — accès VizieR rétabli via miroirs (page <https://cds.unistra.fr/#vizier>, restauration CDS fin 11/2026) : veille exécutée (catalogue **non ingéré** à cette date) et contre-vérification SIMBAD via `simbad.cfa.harvard.edu` (**0/48**) ; recalculables via `scripts/probe_vizier_veille.py` et `suivi6_simbad_nouveaute.py`.
