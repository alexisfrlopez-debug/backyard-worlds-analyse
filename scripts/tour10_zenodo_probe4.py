#!/usr/bin/env python3
"""Sonde les endpoints versions + spec OpenAPI de Zenodo (lecture seule)."""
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
            body = rep.read().decode()
            try:
                return rep.status, json.loads(body)
            except Exception:
                return rep.status, body[:400]
    except urllib.error.HTTPError as exc:
        body = exc.read().decode()[:400]
        try:
            return exc.code, json.loads(body)
        except Exception:
            return exc.code, body
    except Exception as exc:
        return "EXC", str(exc)[:200]


tests = [
    "https://zenodo.org/api/records/25227975/versions",
    "https://zenodo.org/api/records/25224682/versions",
    "https://zenodo.org/api/records/25224683/versions",
    "https://zenodo.org/api/records/25224683/draft",
    "https://zenodo.org/api/docs",
    "https://zenodo.org/api/swagger.json",
]
for url in tests:
    code, obj = get(url)
    print(f"--- {url} -> {code}")
    s = json.dumps(obj, ensure_ascii=False) if not isinstance(obj, str) else obj
    print("   ", s[:600])
    print()
