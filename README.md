# Fiche de reprise rapide — Projet « Backyard Worlds: Planet 9 »

> **Lecture en 5 minutes pour reprendre le projet.** Mise à jour : 14/12/2026.
> Statut : analyse **livrée** (rapport PDF de 14 pages) + **synchronisations GitHub et Google Drive effectuées**.

## 1. Le projet en 30 secondes

- **Objet** : analyse des données publiques du projet de science citoyenne **Backyard Worlds: Planet 9** (Zooniverse / NASA, images WISE/NEOWISE) : naines brunes L/T et candidats Y.
- **Source** : catalogue **Schneider et al. 2026**, « Three Thousand Motion-Confirmed L and T Dwarf Candidates from the Backyard Worlds: Planet 9 Citizen Science Project » (arXiv:2604.01323, accepté par l'Astronomical Journal) — **3 006 candidates L/T confirmées en mouvement** + 80 sources sans mouvement significatif = **3 086 lignes**.
- **Productions** : rapport PDF de 14 pages (couverture, sommaire, 10 chapitres, annexes), 8 figures PNG, 2 CSV nettoyés, couverture HTML — en français, style « astro sobre » (fond clair, bleu/orange).
- **Contrainte d'environnement** : VizieR/TAP injoignable depuis la sandbox → données récupérées via l'**e-print arXiv** (table `Table1.mrt` incluse dans la source LaTeX).

## 2. Où tout se trouve

| Chemin | Rôle | Remarques |
|---|---|---|
| `download/rapport_backyard_worlds_analyse.pdf` | **Livrable principal** (14 p., 2 Mo) | fusion couverture + corps, A4 strict |
| `download/donnees/byw_candidates_LT_2026.csv` | **Donnée principale** : 3 086 lignes × 59 colonnes | UTF-8 **avec BOM** (lire en `utf-8-sig`), vide = `NaN` |
| `download/donnees/byw_w2_only_candidates_Y_2026.csv` | 28 sources détectées en W2 seulement (candidats Y) | W1 en **limites** « >x » |
| `download/graphiques/01…08_*.png` | 8 figures du rapport (300 dpi) | `01_types_spectraux`, `02_carte_ciel`, `03_mouvements_propres`, `04_couleur_type`, `05_distances`, `06_benevoles`, `07_cinematique`, `08_couverture_catalogues` |
| `download/couverture_backyard_worlds.html` | Couverture HTML (bleu nuit, cadre lumineux) | identique à `data/cover.html` |
| `download/REPRISE_PROJET.md` | **La présente fiche** (également `README.md` du dépôt GitHub) | |
| `scripts/` | Pipeline + outils : **10 fichiers** | voir §3 |
| `data/schneider2026/` | Source brute arXiv : `Table1.mrt` (1,2 Mo), `main.tex`, `references1.bib`, `00README.json`, figures PDF du papier | régénérable depuis arXiv (§3) |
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
- Outils auxiliaires : `probe_mrt.py` (structure du MRT), `find_byw_catalogs.py` (astroquery/VizieR — **ne fonctionne pas ici**, TAP bloqué), `contact_sheet.py` (planches d'assurance visuelle).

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

1. **VizieR/TAP injoignable** depuis la sandbox (timeouts des deux miroirs) : la voie éprouvée est l'e-print arXiv. Ne pas perdre de temps à retenter astroquery/TAP.
2. **Le MRT n'est PAS à largeur fixe** : 67 champs séparés par **tabulations** → réutiliser `parse_mrt.py` (mapping 67 → 59 colonnes + décodage DISCOVERERS A→NNN : E = Dan Caselden, F = Martin Kabatnik, K = Sam Goodman, I = Tom Bickle, D = Arttu Sainio, A = William Pendrill… dictionnaire complet dans le script).
3. **Figures** : le bug de titres de panneaux (fig. 04 : J−W2 / W1−W2 / z−J intervertis) est corrigé — la version actuelle de `make_charts.py` est saine ; palette « astro sobre » définie en tête du script.
4. **Rapport** : table des matières ReportLab = `multiBuild` (2 passes) ; fusion couverture avec normalisation A4 stricte (seuil 0,1 pt) dans `merge_final.py` ; un « — » en début de ligne doit être lié par des espaces insécables (avertissements ReportLab sinon).
5. **CSV** : BOM UTF-8 ; magnitudes W1 des W2-only en **limites « >x »** (à dépouiller de « > » avant tout calcul).
6. **Plugin GitHub** : il n'a **pas le droit de créer un dépôt** (403 « Resource not accessible by integration »). Contournement éprouvé : créer le dépôt via l'API REST avec le jeton personnel (scope `repo`) ou sur github.com, puis pousser en git. Le plugin gère bien la lecture/écriture courante.
7. **Google Drive** : une seule opération d'écriture « en attente de confirmation » par étape de dialogue — ne pas empiler plusieurs écritures (création de dossier, upload…) dans le même bloc : une seule par étape, séquentiellement.

## 6. Synchronisations en place

### GitHub — <https://github.com/alexisfrlopez-debug/backyard-worlds-analyse>

- **Privé**, branche `main`. Contenu : cette fiche (en `README.md`), les 10 scripts, `Table1.mrt` + `main.tex` + `references1.bib` + `00README.json`, `stats_byw.json`, les 2 CSV, les 8 figures, le rapport PDF, la couverture HTML, un `.gitignore`.
- **Re-synchroniser en une commande** :
  `bash scripts/sync_git.sh "message du commit"`
  (clone éphémère, copie des fichiers listés, commit + push ; utilise le jeton local `upload/token_git (1).txt`, jamais commité ni affiché, et le retire de `.git/config` après clonage.)

### Google Drive — <https://drive.google.com/drive/folders/1MCE3NveJAbHxy7AgHP5rGOISsxW-DF7T>

- Dossier **« Backyard Worlds Planet 9 - Analyse »** : fiche de reprise, rapport PDF, 2 CSV, `Table1.mrt` brut, 8 figures, couverture HTML, archive `scripts_byw.zip` (10 scripts + `stats_byw.json`).
- **Re-synchroniser** : via le plugin Google Drive (`GOOGLEDRIVE_UPLOAD_FILE`, fichiers < 8 Mo) — pas de `rclone` dans la sandbox.

## 7. Pistes de continuation (non entamées)

1. **Priorisation spectroscopique** : croiser les 3 006 candidates avec les parallaxes Gaia (177 déjà recoupées) et UltraCoolSheet pour cibler les objets les plus proches et les plus rapides.
2. **Sous-échantillons** : sous-naines (dont J133928.30−513546.8), binaires, et suivi des 28 candidates Y (imagerie JWST/MIRI).
3. **Veille VizieR** : le catalogue devrait être référencé sous un identifiant `J/AJ/…` — à ce moment, relancer le pipeline (§3) et comparer.

## 8. Traçabilité

- **Données** : Schneider, A. C., et al. 2026, « Three Thousand Motion-Confirmed L and T Dwarf Candidates from the Backyard Worlds: Planet 9 Citizen Science Project », arXiv:2604.01323 (Astronomical Journal, accepté).
- **Analyse** : session Z.ai (déc. 2026) — tous les chiffres ci-dessus sont recalculables depuis les CSV via `scripts/verify_stats.py` ; aucune donnée inventée.
- **Fiche** : rédigée lors de la mise en place des synchronisations GitHub/Drive (14/12/2026).
