#!/usr/bin/env python3
"""Probe 5 : draft v9 complet, OPTIONS sur v10, versions de v10 (lecture seule)."""
import json
import ssl
import urllib.error
import urllib.request

tok = open("/home/z/my-project/upload/zenodo.txt", encoding="utf-8").read().strip()
CTX = ssl.create_default_context()


def call(url, method="GET", use_token=True, timeout=60):
    headers = {"Authorization": f"Bearer {tok}"} if use_token else {}
    req = urllib.request.Request(url, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as rep:
            body = rep.read().decode()
            try:
                return rep.status, dict(rep.headers), json.loads(body)
            except Exception:
                return rep.status, dict(rep.headers), body[:500]
    except urllib.error.HTTPError as exc:
        body = exc.read().decode()[:500]
        try:
            return exc.code, dict(exc.headers), json.loads(body)
        except Exception:
            return exc.code, dict(exc.headers), body
    except Exception as exc:
        return "EXC", {}, str(exc)[:200]


# 1) Draft d'edition du record v9 — dump complet
code, hdr, obj = call("https://zenodo.org/api/records/25224683/draft")
print(f"=== draft v9 : HTTP {code}")
if isinstance(obj, dict):
    m = obj.get("metadata", {})
    print("  id:", obj.get("id"), "| conceptrecid:", obj.get("conceptrecid"))
    print("  title:", str(m.get("title"))[:80])
    print("  version:", m.get("version"), "| license:", m.get("license"))
    print("  related:", m.get("related_identifiers"))
    print("  files:", obj.get("files"))
    print("  links:", json.dumps({k: str(v)[:110] for k, v in obj.get("links", {}).items()},
                                ensure_ascii=False)[:600])
    print("  is_published:", obj.get("is_published"), "| status:", m.get("status", obj.get("status")))
print()

# 2) Methodes permises sur le record v10
for url in ["https://zenodo.org/api/records/25227977",
            "https://zenodo.org/api/records/25227977/versions",
            "https://zenodo.org/api/records/25227977/draft",
            "https://zenodo.org/api/records/25227977/versions/draft"]:
    code, hdr, obj = call(url, method="OPTIONS")
    allow = hdr.get("Allow", hdr.get("allow", "?"))
    print(f"OPTIONS {url} -> {code} | Allow: {allow}")

# 3) Versions du record v10 (id record, pas concept)
code, hdr, obj = call("https://zenodo.org/api/records/25227977/versions")
print(f"\n=== versions de 25227977 : HTTP {code}")
if isinstance(obj, dict) and "hits" in obj:
    hits = obj["hits"]
    print("total:", hits.get("total"))
    for h in hits.get("hits", []):
        print(f"  id={h['id']} concept={h.get('conceptrecid')} v={h.get('metadata',{}).get('version')}")
else:
    print(json.dumps(obj, ensure_ascii=False)[:300])
