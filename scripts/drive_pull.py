#!/usr/bin/env python3
"""Téléchargement du dossier Drive « Backyard Worlds » vers la structure locale.

Réutilise le jeton relais (upload/oauth_token_relais.json) comme drive_sync.py,
mais en sens inverse : GET /files/{id}?alt=media pour chaque fichier du dossier.
Aucune credential n'est affichée.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = "/home/z/my-project"
TOKEN_FILE = f"{ROOT}/upload/oauth_token_relais.json"
DEFAULT_FOLDER = "1MCE3NveJAbHxy7AgHP5rGOISsxW-DF7T"

# mapping nom -> destination locale (None = ignorer)
DEST = {}
for csv_name in [
    "cibles_apt_import.csv", "byw_y_jwst_etc_apt.csv", "byw_y_jwst_cycle7_plan.csv",
    "byw_candidates_LT_2026.csv", "byw_y_jwst_2027.csv", "byw_vtan_montecarlo.csv",
    "byw_sous_naines_candidates.csv", "byw_mast_ecran.csv",
    "byw_metallicite_7_candidates.csv", "byw_metallicite_7_apt.csv",
    "byw_parallaxes_classement_spt.csv", "byw_simbad_verifications.csv",
    "byw_gaia_dr3_parallaxes.csv", "byw_priorites_spectroscopiques.csv",
    "byw_gaia_dr4_parallaxes.csv", "byw_audit_nouveaute_2026.csv",
    "byw_y_rendement_modele.csv",
    "byw_compagnons_binaires.csv", "byw_w2_only_candidates_Y_2026.csv",
]:
    DEST[csv_name] = f"{ROOT}/download/donnees/{csv_name}"

for png_name in [
    "01_types_spectraux.png", "02_carte_ciel.png", "03_mouvements_propres.png",
    "04_couleur_type.png", "05_distances.png", "06_benevoles.png",
    "07_cinematique.png", "08_couverture_catalogues.png",
    "09_priorites_spectroscopiques.png", "10_sous_naines_et_binaires.png",
    "11_y_jwst_cycles.png", "11_y_jwst_2027.png", "12_gaia_parallaxes.png",
    "13_parallaxes_classement.png", "14_montecarlo_vtan_scores.png",
]:
    DEST[png_name] = f"{ROOT}/download/graphiques/{png_name}"

DEST["Table1.mrt"] = f"{ROOT}/data/schneider2026/Table1.mrt"

for pdf_name in ["rapport_backyard_worlds_analyse.pdf",
                 "proposition_jwst_cycle7_en_draft.pdf",
                 "proposition_jwst_cycle7_brouillon.pdf",
                 "preparation_phase1_etc_apt_mast.pdf",
                 "plan_suivi_sol_metallicite_gnirs.pdf"]:
    DEST[pdf_name] = f"{ROOT}/work/reference_pdfs/{pdf_name}"

for html_name in ["couverture_proposition_jwst_en.html", "couverture_proposition_jwst.html",
                  "couverture_preparation_phase1.html", "couverture_plan_sol.html",
                  "couverture_backyard_worlds.html"]:
    DEST[html_name] = f"{ROOT}/download/{html_name}"

IGNORE = {"scripts_byw.zip", "REPRISE_PROJET.md", "README.md"}


def load_conf():
    with open(TOKEN_FILE, encoding="utf-8") as fh:
        return json.load(fh)


def refresh_access(conf):
    data = urllib.parse.urlencode({
        "client_id": conf["client_id"],
        "client_secret": conf["client_secret"],
        "refresh_token": conf["refresh_token"],
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request(conf["token_uri"], data=data, method="POST")
    with urllib.request.urlopen(req, timeout=60) as rep:
        out = json.load(rep)
    return out["access_token"]


def drive(token, path, timeout=120):
    url = "https://www.googleapis.com/drive/v3" + path
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=timeout) as rep:
        return rep.read()


def list_folder(token, folder_id):
    files, page = [], None
    while True:
        q = urllib.parse.quote(f"'{folder_id}' in parents and trashed = false")
        path = (f"/files?pageSize=200&q={q}"
                "&fields=nextPageToken,files(id,name,size,mimeType)")
        if page:
            path += f"&pageToken={page}"
        out = json.loads(drive(token, path))
        files.extend(out.get("files", []))
        page = out.get("nextPageToken")
        if not page:
            return files


def main():
    conf = load_conf()
    try:
        token = refresh_access(conf)
    except urllib.error.HTTPError as exc:
        print(f"ÉCHEC du rafraîchissement du jeton (HTTP {exc.code})")
        sys.exit(2)
    print("access_token obtenu.")
    files = list_folder(token, DEFAULT_FOLDER)
    print(f"{len(files)} fichiers distants.")
    n = 0
    for f in files:
        name = f["name"]
        if name in IGNORE:
            continue
        dest = DEST.get(name)
        if dest is None:
            print(f"  ? {name} — non mappé, ignoré")
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        blob = drive(token, f"/files/{f['id']}?alt=media")
        with open(dest, "wb") as fh:
            fh.write(blob)
        n += 1
        print(f"  ↓ {name} ({len(blob)} octets)")
    print(f"Téléchargés : {n}")


if __name__ == "__main__":
    main()
