#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""POUSSEUR ZENODO 1-CLIC — Backyard Worlds : minting de la version 25 du
concept 10.5281/zenodo.25227975 (protocole éprouvé des tours 11-15).

Le moteur fait TOUT, dans l'ordre, et s'arrête au premier problème :
  1. résout la dernière version publiée du concept (v15 = record 25277692) ;
  2. crée le brouillon de nouvelle version (POST /records/{id}/versions) ;
  3. déclare, dépose et commit l'archive backyard_worlds_analyse_tour25.zip ;
  4. pose les métadonnées v25 LUES de zenodo_v25_metadata.json (rien à
     recopier à la main) ;
  5. publie (PUBLISH) — le DOI de version naît de CE clic ;
  6. vérifie le md5 du bord contre l'archive locale, deux lectures espacées.

Le moteur est IDEMPOTENT : relancer reprend le brouillon existant, et saute
tout si la v25 est déjà publiée. Le jeton n'est jamais imprimé : il est lu
de zenodo.txt posé à côté du script, ou demandé à la console.

Bibliothèque standard uniquement (Python 3.8+). Réseau requis non filtré :
si l'API répond 403 « unusual traffic », changer de réseau ou attendre une
heure, puis relancer.
"""
import hashlib
import json
import os
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
ARCHIVE = os.path.join(ICI, "backyard_worlds_analyse_tour25.zip")
META = os.path.join(ICI, "zenodo_v25_metadata.json")
JETON = os.path.join(ICI, "zenodo.txt")
JOURNAL = os.path.join(ICI, "PUSHER-ZENODO-V25-JOURNAL.log")

BASE = "https://zenodo.org"
CONCEPT = "25227975"        # DOI de concept : 10.5281/zenodo.25227975
DERNIER = "25277692"        # v15 — dernière version publiée du concept
KEY = "backyard_worlds_analyse_tour25.zip"
VERSION_ATTENDUE = "25.0"
CTX = ssl.create_default_context()


def log(msg):
    ligne = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(ligne, flush=True)
    try:
        with open(JOURNAL, "a", encoding="utf-8") as fh:
            fh.write(ligne + "\n")
    except OSError:
        pass


def charge_jeton():
    if os.path.exists(JETON):
        tok = open(JETON, encoding="utf-8").read().strip()
        if tok:
            return tok
    print("Jeton Zenodo introuvable (zenodo.txt absent à côté du script).")
    tok = input("Collez le jeton Zenodo, puis Entrée : ").strip()
    if not tok:
        sys.exit("aucun jeton fourni — abandon")
    return tok


def appel(url, method="GET", payload=None, timeout=300, jeton=None):
    hdr = {"Authorization": f"Bearer {jeton}"}
    body = None
    if payload is not None:
        hdr["Content-Type"] = "application/json"
        body = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=body, headers=hdr, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as rep:
            brut = rep.read()
            try:
                return rep.status, json.loads(brut)
            except Exception:
                return rep.status, brut.decode(errors="replace")[:400]
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, json.loads(exc.read())
        except Exception:
            return exc.code, exc.read().decode(errors="replace")[:600]
    except Exception as exc:
        return "EXC", f"{type(exc).__name__}: {exc}"[:300]


def curl_depose(url, chemin, jeton):
    """Dépose le gros corps via curl ; le jeton passe par un fichier de
    configuration temporaire (jamais en argument de ligne de commande)."""
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".cfg") as cf:
        cf.write(f'header = "Authorization: Bearer {jeton}"\n')
        cfg = cf.name
    try:
        os.chmod(cfg, 0o600)
        r = subprocess.run(
            ["curl", "-s", "-w", "\n%{http_code}", "-X", "PUT", "-K", cfg,
             "-H", "Content-Type: application/octet-stream",
             "--data-binary", f"@{chemin}", "--max-time", "1800", url],
            capture_output=True, text=True, timeout=1900)
        out = r.stdout.strip().rsplit("\n", 1)
        code = int(out[-1]) if len(out) > 1 and out[-1].isdigit() else "EXC"
        return code, "\n".join(out[:-1])[:400]
    except FileNotFoundError:
        return "NOCURL", "curl introuvable"
    finally:
        os.unlink(cfg)


def etape(nom, f, *a, codes_ok=(200, 201, 202), essais=8, **k):
    for i in range(essais):
        code, resp = f(*a, **k)
        detail = resp if isinstance(resp, str) else json.dumps(
            resp, ensure_ascii=False)
        log(f"{nom} (essai {i + 1}) -> {code} {detail[:220]}")
        if code in codes_ok:
            return code, resp
        if code == 403:
            log("  403 « unusual traffic » — réseau filtré : relancer ce "
                "même pousseur depuis un réseau non filtré (ou attendre "
                "~1 h). Le moteur est idempotent, rien n'est perdu.")
            sys.exit(2)
        if code == "NOCURL":
            return code, resp
        time.sleep(min(15 * (i + 1), 90))
    sys.exit(f"échec persistant : {nom}")


def md5_local(chemin):
    h = hashlib.md5()
    with open(chemin, "rb") as fh:
        for bloc in iter(lambda: fh.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def main():
    sec = sys.argv[1:] if len(sys.argv) > 1 else []
    if "--dry" in sec:
        print("MODE DRY — plan sans réseau :")
        print(f"  archive  : {ARCHIVE}"
              + (f" ({os.path.getsize(ARCHIVE) / 1e6:.1f} Mo)" if os.path.exists(ARCHIVE) else " ABSENTE"))
        print(f"  md5      : {md5_local(ARCHIVE) if os.path.exists(ARCHIVE) else '?'}")
        meta = json.load(open(META, encoding="utf-8"))["metadata"] if os.path.exists(META) else None
        print(f"  méta     : {META}"
              + (f" — v{meta['version']}, « {meta['title'][:70]}… »" if meta else " ABSENTE"))
        print(f"  jeton    : {'zenodo.txt présent' if os.path.exists(JETON) else 'sera demandé à la console'}")
        print(f"  concept  : 10.5281/zenodo.{CONCEPT} (dernière publiée : v15 = record {DERNIER})")
        print(f"  séquence : newversion -> déclare -> dépose -> commit -> métadonnées -> PUBLISH -> md5")
        return 0

    # 0) pré-vérifications
    if not os.path.exists(ARCHIVE):
        sys.exit(f"archive absente : {ARCHIVE}")
    if not os.path.exists(META):
        sys.exit(f"métadonnées absentes : {META}")
    meta = json.load(open(META, encoding="utf-8"))["metadata"]
    if meta.get("version") != VERSION_ATTENDUE:
        sys.exit(f"version inattendue dans les métadonnées : {meta.get('version')}")
    jeton = charge_jeton()
    taille = os.path.getsize(ARCHIVE)
    empreinte = md5_local(ARCHIVE)
    log(f"POUSSEUR ZENODO v25 — archive {taille / 1e6:.1f} Mo, md5 {empreinte}")
    log(f"concept 10.5281/zenodo.{CONCEPT} — cible : version {VERSION_ATTENDUE}")

    # 1) dernière version publiée du concept
    code, rec = appel(f"{BASE}/api/records/{DERNIER}", jeton=jeton)
    if code != 200:
        log(f"record v15 ({DERNIER}) -> {code} ; tentative de résolution du concept…")
        code, rec = appel(f"{BASE}/api/records/{CONCEPT}", jeton=jeton)
    if code != 200:
        log(f"résolution impossible -> {code} {str(rec)[:200]}")
        if code == 403:
            log("403 « unusual traffic » — réseau filtré : relancer depuis un "
                "réseau non filtré (ou attendre ~1 h). Le moteur est idempotent.")
            return 2
        return 1
    base_id = rec.get("id", DERNIER)
    conceptdoi = rec.get("conceptdoi", "")
    version_en_ligne = rec.get("metadata", {}).get("version", "?")
    log(f"parent résolu : record {base_id} (v{version_en_ligne}, concept "
        f"{conceptdoi})")
    if conceptdoi and conceptdoi != f"10.5281/zenodo.{CONCEPT}":
        sys.exit(f"concept inattendu {conceptdoi} — abandon (vérifier les identifiants)")
    if version_en_ligne == VERSION_ATTENDUE:
        log(f"la version {VERSION_ATTENDUE} est DÉJÀ en ligne — DOI "
            f"{rec.get('doi')} ; rien à faire.")
        log(f"RESULTAT|byw25|VERT|{rec.get('doi')}|{base_id}")
        return 0

    # 2) brouillon de nouvelle version (idempotent)
    code, resp = appel(f"{BASE}/api/records/{base_id}/versions", "POST", jeton=jeton)
    if code in (200, 201):
        draft_id = resp["id"]
        log(f"newversion : brouillon {draft_id}")
    else:
        log(f"newversion -> {code} ; reprise du brouillon existant…")
        code, resp = appel(f"{BASE}/api/records/{base_id}/draft", jeton=jeton)
        if code == 200:
            draft_id = resp["id"]
            log(f"brouillon existant repris : {draft_id}")
        else:
            log(f"reprise impossible -> {code} {str(resp)[:200]}")
            log("(si un brouillon non publié bloque : le supprimer sur "
                "zenodo.org → Deposits, puis relancer ce pousseur)")
            return 1
    DRAFT = f"{BASE}/api/records/{draft_id}/draft"

    # 3) déclaration + 4) dépôt + commit
    etape("déclare fichier", appel, f"{DRAFT}/files", "POST",
          payload=[{"key": KEY}], codes_ok=(200, 201, 400), jeton=jeton)
    code, resp = etape("dépose contenu", curl_depose, f"{DRAFT}/files/{KEY}/content",
                       ARCHIVE, jeton=jeton)
    if code == "NOCURL":
        log("curl absent — repli urllib (l'archive fait ~25 Mo, cela peut échouer)")
        data = open(ARCHIVE, "rb").read()
        req = urllib.request.Request(
            f"{DRAFT}/files/{KEY}/content", data=data, method="PUT",
            headers={"Authorization": f"Bearer {jeton}",
                     "Content-Type": "application/octet-stream"})
        try:
            with urllib.request.urlopen(req, timeout=1800, context=CTX) as rep:
                log(f"dépose contenu (urllib) -> {rep.status}")
        except urllib.error.HTTPError as exc:
            log(f"dépose contenu (urllib) -> {exc.code}")
            if exc.code != 201:
                return 1
    code, resp = etape("commit", appel, f"{DRAFT}/files/{KEY}/commit", "POST",
                       jeton=jeton)
    fm = resp if isinstance(resp, dict) else {}
    log(f"  status: {fm.get('status')} | size: {fm.get('size')} "
        f"| checksum: {fm.get('checksum')}")

    # 5) métadonnées v25 — LUES du json, aucune transcription manuelle
    code, resp = etape("métadonnées", appel, DRAFT, "PUT",
                       payload={"metadata": meta}, jeton=jeton)
    m = resp.get("metadata", {}) if isinstance(resp, dict) else {}
    log(f"  version: {m.get('version')} | titre: {str(m.get('title', ''))[:60]}")

    # 6) publication — le DOI naît ici
    etape("publication", appel, f"{DRAFT}/actions/publish", "POST", jeton=jeton)

    # 7) vérification (deux lectures espacées, md5 du bord == local)
    time.sleep(8)
    for lecture in (1, 2):
        code, rec = appel(f"{BASE}/api/records/{draft_id}", jeton=jeton)
        if code == 200:
            break
        time.sleep(6)
    if code != 200:
        log(f"vérification -> {code} (publication posée, relire le record "
            f"{draft_id} sur zenodo.org)")
        return 0
    fichiers = rec.get("files", [])
    log(f"vérification -> {code} | doi: {rec.get('doi')} | conceptdoi: "
        f"{rec.get('conceptdoi')} | version: "
        f"{rec.get('metadata', {}).get('version')}")
    for f in fichiers:
        log(f"  fichier: {f.get('key')} | {f.get('size')} o | {f.get('checksum')}")
    md5_bord = ""
    for f in fichiers:
        if f.get("key") == KEY:
            md5_bord = str(f.get("checksum", "")).replace("md5:", "")
    vert = md5_bord == empreinte
    log(f"md5 bord == local : {'VERT byte-byte' if vert else 'À RELIRE (' + md5_bord + ' vs ' + empreinte + ')'}")
    log(f"À CITER (concept) : https://doi.org/10.5281/zenodo.{CONCEPT}")
    if vert:
        log(f"RESULTAT|byw25|VERT|{rec.get('doi')}|{draft_id}")
        return 0
    log(f"RESULTAT|byw25|A_RELIRE|{rec.get('doi')}|{draft_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
