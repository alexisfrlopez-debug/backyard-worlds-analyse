#!/usr/bin/env python3
"""Explore GitHub with the provided token (token never printed)."""
import json
import urllib.request
import urllib.parse

TOKEN = open('/home/z/my-project/upload/token_git.txt').read().strip()
HDRS = {'Authorization': f'token {TOKEN}', 'User-Agent': 'zcode-agent', 'Accept': 'application/vnd.github+json'}


def gh(path, base='https://api.github.com'):
    req = urllib.request.Request(base + path, headers=HDRS)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or '{}')


if __name__ == '__main__':
    st, user = gh('/user')
    print('GET /user ->', st)
    if st == 200:
        print('  login:', user.get('login'), '| name:', user.get('name'), '| email:', user.get('email'))
        print('  bio:', user.get('bio'))

    st, repos = gh('/user/repos?per_page=100&sort=updated')
    print('GET /user/repos ->', st, '| count:', len(repos) if isinstance(repos, list) else repos)
    if st == 200:
        for r in repos:
            print(f"  - {r['full_name']} | private={r['private']} | updated={r['updated_at']} | default_branch={r['default_branch']} | desc={r.get('description')}")
