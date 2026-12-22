#!/usr/bin/env python3
"""Upload files to Google Drive using the CACHED access token (no refresh
per call — avoids the invalid_grant rate limit). Refreshes only when the
cache is older than 50 minutes.

Usage: python3 drive_up.py <file> <folder_id> [<file> <folder_id> ...]
"""
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = '/home/z/my-project'
CRED = f'{ROOT}/upload/1-oauth_token_relais.json'
CACHE = f'{ROOT}/data/access_token_cache.json'


def get_token():
    if os.path.exists(CACHE):
        c = json.load(open(CACHE))
        age = time.time() - time.mktime(time.strptime(c['obtained'],
                                                      '%Y-%m-%dT%H:%M:%S'))
        if age < 50 * 60:
            return c['access_token']
    conf = json.load(open(CRED))
    data = urllib.parse.urlencode({
        'client_id': conf['client_id'], 'client_secret': conf['client_secret'],
        'refresh_token': conf['refresh_token'],
        'grant_type': 'refresh_token'}).encode()
    req = urllib.request.Request(conf['token_uri'], data=data, method='POST')
    with urllib.request.urlopen(req, timeout=60) as rep:
        out = json.load(rep)
    tok = out['access_token']
    json.dump({'access_token': tok, 'obtained':
               time.strftime('%Y-%m-%dT%H:%M:%S'),
               'expires_in': out.get('expires_in', 3600)},
              open(CACHE, 'w'))
    return tok


def upload(token, path, folder_id):
    name = os.path.basename(path)
    mime = mimetypes.guess_type(path)[0] or 'application/octet-stream'
    size = os.path.getsize(path)
    # resumable upload session
    meta = {'name': name, 'parents': [folder_id]}
    req = urllib.request.Request(
        'https://www.googleapis.com/upload/drive/v3/files'
        '?uploadType=resumable&supportsAllDrives=true',
        data=json.dumps(meta).encode(),
        headers={'Authorization': f'Bearer {token}',
                 'Content-Type': 'application/json'}, method='POST')
    with urllib.request.urlopen(req, timeout=120) as rep:
        loc = rep.headers['Location']
    # send content
    with open(path, 'rb') as fh:
        data = fh.read()
    req = urllib.request.Request(
        loc, data=data,
        headers={'Content-Type': mime,
                 'Content-Length': str(len(data))}, method='PUT')
    with urllib.request.urlopen(req, timeout=1800) as rep:
        out = json.load(rep)
    print(f'OK {name} ({size/1e6:.1f} Mo) -> id {out.get("id")}')
    return out.get('id')


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args or len(args) % 2 != 0:
        sys.exit('pairs <file> <folder_id>')
    tok = get_token()
    for i in range(0, len(args), 2):
        try:
            upload(tok, args[i], args[i + 1])
        except urllib.error.HTTPError as e:
            print(f'FAIL {args[i]}: HTTP {e.code} {e.read()[:120]}')
