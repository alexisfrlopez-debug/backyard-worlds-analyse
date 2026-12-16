#!/usr/bin/env python3
"""Re-sonde : record v9 avec reprises, liste complete des records utilisateur."""
import json
import ssl
import time
import urllib.error
import urllib.request

tok = open("/home/z/my-project/upload/zenodo.txt", encoding="utf-8").read().strip()
CTX = ssl.create_default_context()


def get(url, use_token=True, timeout=90, tries=3):
    headers = {"Authorization": f"Bearer {tok}"} if use_token else {}
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout, context=CTX) as rep:
                return rep.status, json.load(rep)
        except urllib.error.HTTPError as exc:
            try:
                body = json.load(exc)
            except Exception:
                body = exc.read().decode()[:300]
            return exc.code, body
        except Exception as exc:
            if i == tries - 1:
                return "EXC", str(exc)
            time.sleep(5)


# record v9 (reprises)
for rid in ["25224683"]:
    code, obj = get(f"https://zenodo.org/api/records/{rid}", use_token=False, tries=4)
    print(f"=== record {rid} : HTTP {code}")
    if isinstance(obj, dict) and "metadata" in obj:
        m = obj["metadata"]
        print("  title:", str(m.get("title"))[:90])
        print("  version:", m.get("version"), "| pub:", m.get("publication_date"))
        print("  conceptdoi:", obj.get("conceptdoi"))
        print("  files:", [f.get("key") for f in obj.get("files", [])][:5])
        print("  related:", [(r.get("relation"), r.get("identifier")) for r in m.get("related_identifiers", [])])
    else:
        print("  ", json.dumps(obj, ensure_ascii=False)[:400])
    print()

# tous les records du compte (jeton)
code, obj = get("https://zenodo.org/api/user/records?size=100")
print(f"=== /api/user/records : HTTP {code}")
if isinstance(obj, dict):
    hits = obj.get("hits", {})
    total = hits.get("total")
    print("total:", total)
    for h in hits.get("hits", []):
        m = h.get("metadata", {})
        print(f"  id={h['id']} concept={h.get('conceptrecid')} version={m.get('version')} "
              f"| {str(m.get('title'))[:70]}")
        print(f"    doi={h.get('doi')} pub={m.get('publication_date')} "
              f"files={[f.get('key') for f in h.get('files', [])][:3]}")
        print(f"    related={[(r.get('relation'), r.get('identifier')) for r in m.get('related_identifiers', [])]}")
else:
    print(json.dumps(obj, ensure_ascii=False)[:300])
