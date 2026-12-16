#!/usr/bin/env python3
"""Clone the backyard-worlds-analyse repo via API (raw media) into /home/z/my-project/byw.
Skips per-object spectra CSVs and __pycache__ (recoverable / not needed)."""
import concurrent.futures as cf
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gh_explore import gh  # noqa: E402

DEST = '/home/z/my-project/byw'

st, tree = gh('/repos/alexisfrlopez-debug/backyard-worlds-analyse/git/trees/main?recursive=1')
assert st == 200
todo = []
for e in tree['tree']:
    if e['type'] != 'blob':
        continue
    p = e['path']
    if 'spectres_recoupes' in p or '__pycache__' in p or p.endswith('.pyc'):
        continue
    todo.append(p)
print('to fetch:', len(todo))


def fetch(p):
    out = os.path.join(DEST, p)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    url = f'https://raw.githubusercontent.com/alexisfrlopez-debug/backyard-worlds-analyse/main/{p}'
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'zcode-agent'})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            with open(out, 'wb') as f:
                f.write(data)
            return p, len(data)
        except Exception as ex:
            if attempt == 3:
                return p, f'FAIL {ex}'
    return p, '?'


fails = []
with cf.ThreadPoolExecutor(max_workers=8) as ex:
    for p, res in ex.map(fetch, todo):
        if isinstance(res, str) and res.startswith('FAIL'):
            print(' ', res, '->', p)
            fails.append(p)
print('done. failures:', len(fails))
for p in fails:
    print('  FAILED:', p)
