#!/usr/bin/env bash
# Re-synchronise le projet vers GitHub (dépôt public alexisfrlopez-debug/backyard-worlds-analyse).
# Usage : bash scripts/sync_git.sh "message du commit"
# Utilise le jeton local "upload/token_git (1).txt" — jamais commité, jamais affiché ;
# après clonage, le jeton est retiré de .git/config (remote nettoyé).
set -euo pipefail

ROOT="/home/z/my-project"
LOGIN="alexisfrlopez-debug"
REPO="backyard-worlds-analyse"
TOKEN_FILE="$ROOT/upload/token_git (1).txt"
STAGE="$ROOT/git_sync"
MSG="${1:-Mise à jour du $(date +%d/%m/%Y)}"

[ -f "$TOKEN_FILE" ] || { echo "Jeton GitHub introuvable : $TOKEN_FILE"; exit 1; }
TOKEN="$(cat "$TOKEN_FILE")"
AUTH_URL="https://x-access-token:${TOKEN}@github.com/${LOGIN}/${REPO}.git"

rm -rf "$STAGE"
git clone -q "$AUTH_URL" "$STAGE"
git -C "$STAGE" remote set-url origin "https://github.com/${LOGIN}/${REPO}.git"

printf 'upload/\n*.token\ntoken_git*\noauth_token*\n' > "$STAGE/.gitignore"
mkdir -p "$STAGE/scripts" "$STAGE/download/donnees" "$STAGE/download/graphiques" "$STAGE/data/schneider2026"
cp "$ROOT"/scripts/*.py "$ROOT"/scripts/sync_git.sh "$STAGE/scripts/"
cp "$ROOT"/download/rapport_backyard_worlds_analyse.pdf "$ROOT"/download/couverture_backyard_worlds.html \
   "$ROOT"/download/proposition_jwst_cycle7_brouillon.pdf "$ROOT"/download/couverture_proposition_jwst.html \
   "$ROOT"/download/proposition_jwst_cycle7_en_draft.pdf "$ROOT"/download/couverture_proposition_jwst_en.html \
   "$ROOT"/download/preparation_phase1_etc_apt_mast.pdf "$ROOT"/download/couverture_preparation_phase1.html \
   "$ROOT"/download/plan_suivi_sol_metallicite_gnirs.pdf "$ROOT"/download/couverture_plan_sol.html \
   "$ROOT"/download/demande_ddt_2027_top3_en.pdf "$ROOT"/download/couverture_ddt_2027.html \
   "$ROOT"/download/draft_note_rnaas_gaia_dr3_en.pdf \
   "$ROOT"/download/reponse_evaluation_externe.pdf "$ROOT"/download/couverture_reponse_evaluation.html \
   "$ROOT"/download/evaluation_qwen_texte_integral.md "$STAGE/download/"
cp "$ROOT"/download/donnees/*.csv "$STAGE/download/donnees/"
cp "$ROOT"/download/graphiques/*.png "$STAGE/download/graphiques/"
cp "$ROOT"/work/REPRISE_PROJET.md "$STAGE/README.md"
cp "$ROOT"/data/schneider2026/Table1.mrt "$ROOT"/data/schneider2026/main.tex \
   "$ROOT"/data/schneider2026/references1.bib "$ROOT"/data/schneider2026/00README.json "$STAGE/data/schneider2026/"
cp "$ROOT"/data/stats_byw.json "$STAGE/data/"
cp "$ROOT"/data/mc_summary.json "$ROOT"/data/mc_biais_2026.json "$STAGE/data/" 2>/dev/null || true
cp "$ROOT"/data/recalibration_2026.json "$ROOT"/data/mast_pending_t8.json "$STAGE/data/" 2>/dev/null || true

# Garde-fou : aucun fichier ressemblant à un secret ne doit être versionné
if git -C "$STAGE" ls-files | grep -qiE 'token|oauth|physichong'; then
    echo "ALERTE : fichier suspect dans le staging — abandon du push."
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
rm -rf "$STAGE"
