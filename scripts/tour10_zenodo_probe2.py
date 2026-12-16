#!/usr/bin/env python3
"""Sonde l'état réel des records Zenodo v9/v10 (lecture seule, API publique + jeton)."""
import json
import ssl
import urllib.error
import urllib.request

tok = open("/home/z/my-project/upload/zenodo.txt", encoding="utf-8").read().strip()
CTX = ssl.create_default_context()


def get(url, use_token=True, timeout=60):
    headers = {"Authorization": f"Bearer {tok}"} if use_token else {}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as rep:
            return rep.status, json.load(rep)
    except urllib.error.HTTPError as exc:
        try:
            body = json.load(exc)
        except Exception:
            body = exc.read().decode()[:300]
        return exc.code, body
    except Exception as exc:
        return "EXC", str(exc)


def show(tag, code, obj):
    print(f"=== {tag} : HTTP {code}")
    if isinstance(obj, dict):
        m = obj.get("metadata", obj)
        if "title" in m:
            print("  title:", str(m.get("title"))[:90])
            print("  version:", m.get("version"), "| pub_date:", m.get("publication_date"))
            print("  conceptdoi:", obj.get("conceptdoi"), "| conceptrecid:", obj.get("conceptrecid"))
            print("  doi:", obj.get("doi"), "| id:", obj.get("id"))
            rel = m.get("related_identifiers", [])
            for r in rel:
                print("  related:", r.get("relation"), r.get("identifier"))
            print("  files:", [f.get("key", f.get("filename")) for f in obj.get("files", [])][:8])
            print("  created:", obj.get("created"), "| updated:", obj.get("updated"))
        else:
            keys = {k: obj[k] for k in list(obj)[:8]}
            print("  keys:", json.dumps(keys, ensure_ascii=False)[:500])
    else:
        print("  ", str(obj)[:300])
    print()


# records publics
for rid in ["25224683", "25224682", "25227977", "25227975"]:
    code, obj = get(f"https://zenodo.org/api/records/{rid}", use_token=False)
    show(f"record {rid} (sans jeton)", code, obj)

# endpoints InvenioRDM avec jeton
for ep in ["https://zenodo.org/api/user/records?size=20",
           "https://zenodo.org/api/user/drafts?size=20",
           "https://zenodo.org/api/deposits?size=5"]:
    code, obj = get(ep)
    show(ep, code, obj)
