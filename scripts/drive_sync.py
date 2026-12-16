#!/usr/bin/env python3
"""Synchronisation Google Drive via le jeton relais — API REST directe, sans approbation.

Le jeton OAuth (portée `drive`) vit dans upload/oauth_token_relais.json ; il
n'est jamais affiché ni versionné. Un access_token est obtenu par refresh_token
à chaque exécution (valide ~1 h), donc aucune confirmation utilisateur n'est
nécessaire pour téléverser.

Modes :
    python3 scripts/drive_sync.py                     # synchronise les livrables
    python3 scripts/drive_sync.py --list             # liste le dossier distant
    python3 scripts/drive_sync.py --link             # affiche l'URL d'autorisation
    python3 scripts/drive_sync.py --exchange "URL"    # échange le code de l'URL collée

Synchronisés : tout download/ (récursif, sauf README.md, doublon GitHub de la
fiche) + data/schneider2026/Table1.mrt. Les fichiers distants de même nom et
même taille sont inchangés ; taille différente -> mise à jour du contenu.
"""
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = "/home/z/my-project"
TOKEN_FILE = f"{ROOT}/upload/oauth_token_relais.json"
STATE_FILE = f"{ROOT}/data/drive_sync_state.json"
DEFAULT_FOLDER = "1MCE3NveJAbHxy7AgHP5rGOISsxW-DF7T"
FOLDER_NAME = "Backyard Worlds Planet 9 - Analyse"
EXCLUDE_NAMES = {"README.md"}
EXTRA_SOURCES = [f"{ROOT}/data/schneider2026/Table1.mrt",
                   f"{ROOT}/work/REPRISE_PROJET.md",
                   f"{ROOT}/work/scripts_byw.zip"]


# ---------------------------------------------------------------- jeton OAuth
def load_conf():
    with open(TOKEN_FILE, encoding="utf-8") as fh:
        return json.load(fh)


def save_conf(conf):
    tmp = TOKEN_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(conf, fh, indent=2, ensure_ascii=False)
    os.replace(tmp, TOKEN_FILE)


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
    return out["access_token"], out.get("expires_in", 3600)


def exchange_code(conf, code):
    data = urllib.parse.urlencode({
        "code": code,
        "client_id": conf["client_id"],
        "client_secret": conf["client_secret"],
        "redirect_uri": conf.get("redirect_uri", "http://localhost:1"),
        "grant_type": "authorization_code",
    }).encode()
    req = urllib.request.Request(conf["token_uri"], data=data, method="POST")
    with urllib.request.urlopen(req, timeout=60) as rep:
        out = json.load(rep)
    if out.get("refresh_token"):
        conf["refresh_token"] = out["refresh_token"]
    conf["saved_at"] = time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime())
    save_conf(conf)
    return out.get("access_token")


def auth_link(conf):
    return ("https://accounts.google.com/o/oauth2/v2/auth?"
            + urllib.parse.urlencode({
                "client_id": conf["client_id"],
                "redirect_uri": conf.get("redirect_uri", "http://localhost:1"),
                "response_type": "code",
                "scope": conf.get("scope", "https://www.googleapis.com/auth/drive"),
                "access_type": "offline",
                "prompt": "consent",
                "login_hint": conf.get("account", ""),
            }))


# -------------------------------------------------------------------- API v3
def drive(token, path, data=None, method="GET", content_type="application/json",
          timeout=60):
    url = "https://www.googleapis.com/drive/v3" + path
    headers = {"Authorization": f"Bearer {token}"}
    if data is not None:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(url, headers=headers, data=data, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as rep:
        body = rep.read()
    return json.loads(body) if body else {}


def list_folder(token, folder_id):
    files, page = {}, None
    while True:
        q = urllib.parse.quote(f"'{folder_id}' in parents and trashed = false")
        path = f"/files?pageSize=200&q={q}&fields=nextPageToken,files(id,name,size,mimeType)"
        if page:
            path += f"&pageToken={page}"
        out = drive(token, path)
        for f in out.get("files", []):
            files[f["name"]] = f
        page = out.get("nextPageToken")
        if not page:
            return files


def multipart_body(boundary, metadata, path):
    with open(path, "rb") as fh:
        blob = fh.read()
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    body = f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n".encode()
    body += json.dumps(metadata).encode() + b"\r\n"
    body += f"--{boundary}\r\nContent-Type: {mime}\r\n\r\n".encode()
    body += blob + b"\r\n" + f"--{boundary}--\r\n".encode()
    return body


def upload(token, path, folder_id, remote_id=None):
    boundary = "byw" + str(time.time()).replace(".", "")
    name = os.path.basename(path)
    meta = {"name": name} if remote_id else {"name": name, "parents": [folder_id]}
    body = multipart_body(boundary, meta, path)
    if remote_id is None:
        url = ("https://www.googleapis.com/upload/drive/v3/files"
               "?uploadType=multipart&supportsAllDrives=true")
        method = "POST"
    else:
        url = (f"https://www.googleapis.com/upload/drive/v3/files/{remote_id}"
               "?uploadType=multipart&supportsAllDrives=true")
        method = "PATCH"
    req = urllib.request.Request(url, data=body, method=method, headers={
        "Authorization": f"Bearer {token}",
        "Content-Type": f"multipart/related; boundary={boundary}",
    })
    with urllib.request.urlopen(req, timeout=300) as rep:
        out = json.load(rep)
    return out


# ----------------------------------------------------------------- manifeste
def manifest():
    items = []
    for dirpath, _, files in os.walk(f"{ROOT}/download"):
        for fn in sorted(files):
            if fn in EXCLUDE_NAMES:
                continue
            items.append(os.path.join(dirpath, fn))
    items += [p for p in EXTRA_SOURCES if os.path.exists(p)]
    return sorted(set(items))


# ----------------------------------------------------------------------- main
def main():
    conf = load_conf()
    args = sys.argv[1:]

    if args and args[0] == "--link":
        print("1) Ouvrir cette URL dans un navigateur (compte Google du dossier Drive) :")
        print("  " + auth_link(conf))
        print("2) Accepter l'autorisation ; le navigateur tombera sur une page localhost")
        print("   en erreur — c'est normal.")
        print("3) Me transmettre l'URL complète de cette page (elle contient code=…).")
        return

    if args and args[0] == "--exchange":
        if len(args) < 2:
            print("Usage : drive_sync.py --exchange \"https://localhost:1/?code=…\"")
            sys.exit(1)
        m = re.search(r"[?&]code=([^&]+)", args[1])
        if not m:
            print("Aucun paramètre code= dans l'URL fournie.")
            sys.exit(1)
        exchange_code(conf, urllib.parse.unquote(m.group(1)))
        print("Jeton mis à jour dans upload/oauth_token_relais.json.")
        print("Relancer maintenant : python3 scripts/drive_sync.py")
        return

    try:
        token, expires_in = refresh_access(conf)
    except urllib.error.HTTPError as exc:
        print(f"ÉCHEC du rafraîchissement du jeton (HTTP {exc.code}) — jeton probablement expiré/révoqué.")
        print("→ Lancer : python3 scripts/drive_sync.py --link   puis me redonner l'URL finale.")
        sys.exit(2)
    print(f"access_token obtenu (valide {expires_in} s) — aucune approbation requise.")

    folder_id = DEFAULT_FOLDER
    try:
        remote = list_folder(token, folder_id)
    except urllib.error.HTTPError:
        out = drive(token, "/files",
                    json.dumps({"name": FOLDER_NAME,
                                "mimeType": "application/vnd.google-apps.folder"}).encode(),
                    "POST")
        folder_id = out["id"]
        remote = {}
        print(f"Dossier existant inaccessible — nouveau dossier créé : « {FOLDER_NAME} »")

    if args and args[0] == "--list":
        print(f"\nContenu du dossier ({len(remote)} fichiers) :")
        for name, f in sorted(remote.items()):
            mo = int(f.get("size") or 0) / 1e6
            print(f"  {name}  ({mo:.2f} Mo)")
        print(f"\nLien : https://drive.google.com/drive/folders/{folder_id}")
        return

    print(f"Dossier distant : {len(remote)} fichiers déjà présents.")

    created = updated = skipped = 0
    for path in manifest():
        name = os.path.basename(path)
        size = os.path.getsize(path)
        rem = remote.get(name)
        if rem is not None and int(rem.get("size") or -1) == size:
            skipped += 1
            continue
        if rem is None:
            upload(token, path, folder_id)
            created += 1
            print(f"  + {name}  ({size / 1e6:.2f} Mo)")
        else:
            upload(token, path, folder_id, remote_id=rem["id"])
            updated += 1
            print(f"  ~ {name} mis à jour  ({size / 1e6:.2f} Mo)")

    remote = list_folder(token, folder_id)
    print(f"\nSynchro Drive : +{created} créés, ~{updated} mis à jour, {skipped} inchangés.")
    print(f"Dossier : {len(remote)} fichiers — "
          f"https://drive.google.com/drive/folders/{folder_id}")

    with open(STATE_FILE, "w", encoding="utf-8") as fh:
        json.dump({"folder_id": folder_id,
                   "last_run": time.strftime("%Y-%m-%dT%H:%M:%S+00:00", time.gmtime()),
                   "files": {n: int(f.get("size") or 0) for n, f in remote.items()}},
                  fh, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
