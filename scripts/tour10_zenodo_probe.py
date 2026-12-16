#!/usr/bin/env python3
"""Teste le jeton Zenodo sur production et sandbox (lecture seule)."""
import json
import ssl
import urllib.error
import urllib.request

tok = open("/home/z/my-project/upload/zenodo.txt", encoding="utf-8").read().strip()
CTX = ssl.create_default_context()


def probe(base):
    url = f"{base}/api/deposits?size=5"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}"})
    try:
        with urllib.request.urlopen(req, timeout=45, context=CTX) as rep:
            code, body = rep.status, rep.read().decode()[:1500]
    except urllib.error.HTTPError as exc:
        code, body = exc.code, exc.read().decode()[:1500]
    except Exception as exc:
        code, body = "EXC", str(exc)
    print(f"--- {base} : HTTP {code}")
    print(body)
    print()


probe("https://zenodo.org")
probe("https://sandbox.zenodo.org")
