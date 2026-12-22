#!/usr/bin/env python3
"""Download files from Google Drive using the OAuth refresh relay.
Credentials are read from the upload folder and NEVER printed.
Usage: python3 drive_dl.py <file_id> <dest_path> [<file_id> <dest_path> ...]
"""
import json, sys, os, urllib.request, urllib.parse

CRED = '/home/z/my-project/upload/1-oauth_token_relais.json'

def get_access_token():
    with open(CRED) as f:
        c = json.load(f)
    data = urllib.parse.urlencode({
        'client_id': c['client_id'],
        'client_secret': c['client_secret'],
        'refresh_token': c['refresh_token'],
        'grant_type': c.get('grant_type') or 'refresh_token',
    }).encode()
    req = urllib.request.Request(c['token_uri'], data=data, method='POST')
    with urllib.request.urlopen(req, timeout=60) as r:
        resp = json.load(r)
    return resp['access_token']

def download(token, file_id, dest):
    url = f'https://www.googleapis.com/drive/v3/files/{file_id}?alt=media'
    req = urllib.request.Request(url, headers={'Authorization': f'Bearer {token}'})
    os.makedirs(os.path.dirname(dest) or '.', exist_ok=True)
    with urllib.request.urlopen(req, timeout=900) as r, open(dest, 'wb') as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
    print(f'OK {dest} ({os.path.getsize(dest)} bytes)')

if __name__ == '__main__':
    args = sys.argv[1:]
    if not args or len(args) % 2 != 0:
        sys.exit('need pairs of <file_id> <dest>')
    tok = get_access_token()
    print('access token acquired (len', len(tok), ')')
    for i in range(0, len(args), 2):
        download(tok, args[i], args[i+1])
