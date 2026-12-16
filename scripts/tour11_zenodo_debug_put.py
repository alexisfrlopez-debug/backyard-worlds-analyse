#!/usr/bin/env python3
"""Débogage : teste des variantes de PUT sur le draft v9 (sans publication)."""
import json
import ssl
import urllib.error
import urllib.request

tok = open("/home/z/my-project/upload/zenodo.txt", encoding="utf-8").read().strip()
CTX = ssl.create_default_context()
HDR = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
BASE = "https://zenodo.org/api/records/25224683"


def call(url, method="GET", payload=None, timeout=90):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=HDR, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as rep:
            return rep.status, json.load(rep)
    except urllib.error.HTTPError as exc:
        try:
            return exc.code, json.load(exc)
        except Exception:
            return exc.code, exc.read().decode()[:600]
    except Exception as exc:
        return "EXC", str(exc)[:300]


code, draft = call(f"{BASE}/draft")
print("GET draft:", code)
orig = draft["metadata"]

# variante A : metadata seule, sans relations ni doi, sans files
metaA = {k: v for k, v in orig.items() if k not in ("relations", "doi")}
metaA["version"] = "9.0"
codeA, respA = call(f"{BASE}/draft", "PUT", {"metadata": metaA})
print("PUT A (sans relations/doi/files):", codeA)
print("   resp:", json.dumps(respA, ensure_ascii=False)[:300])

if codeA not in (200, 201):
    # variante B : on garde relations et doi
    metaB = dict(orig)
    metaB["version"] = "9.0"
    codeB, respB = call(f"{BASE}/draft", "PUT", {"metadata": metaB})
    print("PUT B (avec relations+doi):", codeB)
    print("   resp:", json.dumps(respB, ensure_ascii=False)[:300])
    if codeB not in (200, 201):
        # variante C : que les champs minimaux + version
        metaC = {"title": orig["title"], "publication_date": orig["publication_date"],
                 "description": orig["description"], "access_right": orig["access_right"],
                 "creators": orig["creators"], "resource_type": orig["resource_type"],
                 "version": "9.0"}
        codeC, respC = call(f"{BASE}/draft", "PUT", {"metadata": metaC})
        print("PUT C (minimal):", codeC)
        print("   resp:", json.dumps(respC, ensure_ascii=False)[:300])
