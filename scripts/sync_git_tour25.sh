#!/usr/bin/env bash
# 26e session (22/12/2026) : GitHub remis à niveau au 25e tour.
# Depot : alexisfrlopez-debug/backyard-worlds-analyse (public).
# Jeton local "upload/token_git (1).txt" — jamais commité, jamais affiché ;
# le remote est nettoyé après clonage (comme scripts_byw/sync_git.sh).
set -euo pipefail

ROOT="/home/z/my-project"
LOGIN="alexisfrlopez-debug"
REPO="backyard-worlds-analyse"
TOKEN_FILE="$ROOT/upload/token_git (1).txt"
STAGE="$ROOT/git_sync"

MSG_1="26e session (22/12/2026) : GitHub remis a niveau au 25e tour"
MSG_2='
- le depot etait arrete au 16/12 (18e session) ; ce push aligne le public
  sur letat du 25e tour (era SPHEREx, 17-21 decembre)
- cinq documents fusionnes regeneres : 01 (66 p., journaux du run SPHEREx),
  02 (49 p., note RNAAS rev. 21 avec sequences de couleurs SPHEREx),
  03 (25 p.), 04 (16 p., + demande de spectres T8-T9.5 rouges), 05 (11 p.)
- pieces individuelles nouvelles : reponse_evaluation tours 19-20,
  rapport_run_spherex_termine.pdf (163/163 cibles, 119 695 epoques, zero echec),
  rapport_empilement_spherex.pdf (159/163 au SNR >= 5, gain x8,5 median),
  rapport_croisement_spherex.pdf (k-means ARI ~ 0, LOOCV 79-84 %),
  pack_evaluation_projet.pdf (66 p., 16 entrees),
  draft_note_rnaas_gaia_dr4_en_rev21.pdf, demande_spectres_t8_t9_rouges.pdf
- donnees : 48 CSV (byw_spherex_*, kmeans_*, cibles_163, ...) ;
  graphiques : 35 PNG ; indicateurs : kpi_projet.json, resume_run_spherex.json,
  resume_empilement.json, kmeans_resume.json, journal_spherex_photo.json,
  pack_evaluation_indicateurs.xlsx, croisement_spherex_allwise_gaia.xlsx
- docs : LISEZMOI-evaluation-projet.txt (MAJ 22/12, miroir 02-documents-correctes
  resynchronise), CITATION.cff v25, zenodo_v25_metadata.json (pousseur 1-clic
  PUSHER-ZENODO-V25.zip pret sur Drive pour le minting depuis un reseau non
  filtre — Zenodo reste 403 depuis le bac a sable)
- archives : backyard_worlds_analyse_tour25.zip ; scripts : scripts_byw
  complet (tours 9-25) + scripts de la session 25 ; README restampe 25e tour
- Drive verifie le 22/12 : cinq fusionnes a jour a la racine et dans
  Livrables 19e tour/01-dossier-evaluation ; doublons obsolletes mis a la corbeille'

MSG="${MSG_1}${MSG_2}"

[ -f "$TOKEN_FILE" ] || { echo "Jeton GitHub introuvable : $TOKEN_FILE"; exit 1; }
TOKEN="$(cat "$TOKEN_FILE")"
AUTH_URL="https://x-access-token:${TOKEN}@github.com/${LOGIN}/${REPO}.git"

rm -rf "$STAGE"
git clone -q "$AUTH_URL" "$STAGE"
git -C "$STAGE" remote set-url origin "https://github.com/${LOGIN}/${REPO}.git"

LOT="$ROOT/work/lot/download"
DL="$STAGE/download"
mkdir -p "$DL/donnees" "$DL/graphiques" "$DL/archives" "$STAGE/scripts"

# --- README / REPRISE (restampes 25e tour) ---
cp "$ROOT/work/REPRISE_PROJET.md" "$STAGE/README.md"
cp "$ROOT/work/REPRISE_PROJET.md" "$DL/REPRISE_PROJET.md"

# --- cinq documents fusionnes (etat 25e tour, identiques octet/octet au Drive racine) ---
for f in 01_reponses_evaluations_journaux_execution.pdf \
         02_rapport_analyse_note_rnaas.pdf \
         03_proposition_jwst_cycle7_fr_en.pdf \
         04_demandes_temps_ddt_2027_plan_sol.pdf \
         05_preparation_phase1_coordination.pdf; do
  cp "$ROOT/download/$f" "$DL/$f"
done

# --- pieces individuelles (PDF hors 01-05) ---
for p in "$LOT"/*.pdf; do
  b="$(basename "$p")"
  case "$b" in 01_*|02_*|03_*|04_*|05_*) ;; *) cp "$p" "$DL/$b" ;; esac
done

# --- CSV / PNG / JSON / xlsx / courriel ---
cp "$LOT"/*.csv "$DL/donnees/"
cp "$LOT"/*.png "$DL/graphiques/"
cp "$LOT"/*.json "$LOT"/*.xlsx "$DL/"
cp "$LOT"/courriel_byw_equipe_en.txt "$DL/"

# --- docs de tete + archives + pousseur (script brut) ---
cp "$ROOT/work/lot/LISEZMOI-evaluation-projet.txt" "$DL/"
cp "$ROOT/work/lot/CITATION.cff" "$DL/CITATION.cff"
cp "$ROOT/work/lot/zenodo_v25_metadata.json" "$DL/zenodo_v25_metadata.json"
cp "$ROOT/work/lot/backyard_worlds_analyse_tour25.zip" "$DL/archives/"
cp "$ROOT/work/pousseur/pousseur_zenodo.py" "$STAGE/scripts/"
cp "$ROOT/work/pousseur/LISEZMOI-POUSSEUR.txt" "$DL/"
cp "$ROOT/work/pousseur/lancer_windows.bat" "$ROOT/work/pousseur/lancer_mac_linux.sh" "$DL/"

# --- scripts : scripts_byw (tours 9-25) + scripts session courante ---
cp "$ROOT"/work/scripts_byw/*.py "$STAGE/scripts/"
cp "$ROOT"/scripts/*.py "$STAGE/scripts/"
cp "$ROOT"/work/scripts_byw/sync_git.sh "$STAGE/scripts/"
rm -rf "$STAGE/scripts/__pycache__"

# --- garde-fou : aucun secret REEL versionne (contenu, pas nom de fichier ;
#     scripts/inspect_jeton_local.py inspecte la structure des jetons sans valeur) ---
TOKEN_PLAIN="$(cat "$TOKEN_FILE" | tr -d '[:space:]')"
if grep -rq -- "$TOKEN_PLAIN" "$STAGE" --exclude-dir='.git' 2>/dev/null; then
  echo "ALERTE : valeur du jeton GitHub présente dans le staging — abandon du push."
  exit 1
fi
if grep -rql "PRIVATE KEY" "$STAGE" --exclude-dir='.git' --include='*.py' \
     --include='*.txt' --include='*.json' --include='*.md' --include='*.sh' 2>/dev/null; then
  echo "ALERTE : clé privée présente dans le staging — abandon du push."
  exit 1
fi
if git -C "$STAGE" ls-files | grep -qiE '^(upload/|.*oauth_token|.*token_git|.*physichong)'; then
  echo "ALERTE : fichier de jeton versionné — abandon du push."
  exit 1
fi

git -C "$STAGE" add -A
if git -C "$STAGE" diff --cached --quiet; then
  echo "Rien à synchroniser (dépôt déjà à jour)."
else
  git -C "$STAGE" -c user.name="$LOGIN" -c user.email="${LOGIN}@users.noreply.github.com" \
      commit -q -m "$MSG"
  git -C "$STAGE" push -q "$AUTH_URL" main
  echo "Poussé : $(git -C "$STAGE" log -1 --oneline)"
fi
echo "Fichiers suivis : $(git -C "$STAGE" ls-files | wc -l)"
git -C "$STAGE" ls-files | sed 's|/[^/]*$||' | sort | uniq -c | sort -rn | head -6
rm -rf "$STAGE"
