#!/usr/bin/env python3
"""Tour 18 — sondage réseau : Zenodo, IRSA, Gaia ESA, VizieR CfA, MAST, Drive."""
import json
import socket
import ssl
import time
import urllib.error
import urllib.request

CTX = ssl.create_default_context()
RESULTS = {}


def probe(name, url, method='GET', payload=None, timeout=25, headers=None):
    t0 = time.time()
    try:
        hdr = {'User-Agent': 'zcode-agent'}
        if headers:
            hdr.update(headers)
        body = None
        if payload is not None:
            hdr['Content-Type'] = 'application/x-www-form-urlencoded'
            body = payload.encode()
        req = urllib.request.Request(url, data=body, headers=hdr, method=method)
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
            data = r.read(2048)
            RESULTS[name] = {'ok': True, 'status': r.status,
                             'ms': round((time.time() - t0) * 1000),
                             'snippet': data[:200].decode('utf-8', 'replace')}
    except urllib.error.HTTPError as e:
        RESULTS[name] = {'ok': False, 'status': e.code,
                         'ms': round((time.time() - t0) * 1000),
                         'snippet': e.read(200).decode('utf-8', 'replace')}
    except Exception as e:
        RESULTS[name] = {'ok': False, 'status': 'EXC',
                         'ms': round((time.time() - t0) * 1000),
                         'snippet': str(e)[:200]}


# Zenodo public (sans jeton) — le 17e tour rapportait 403 IP
probe('zenodo_api', 'https://zenodo.org/api/records/25227975')
probe('zenodo_site', 'https://zenodo.org/records/25277692')

# IRSA — timeout connu
try:
    socket.create_connection(('irsa.ipac.caltech.edu', 443), timeout=10)
    irsa_tcp = 'TCP OK'
except Exception as e:
    irsa_tcp = f'TCP FAIL: {e}'
print('IRSA TCP 443:', irsa_tcp)
probe('irsa_home', 'https://irsa.ipac.caltech.edu/', timeout=20)

# Gaia ESA TAP
probe('gaia_tap', 'https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=json&QUERY=SELECT+TOP+1+source_id+FROM+gaiadr4.gaia_source', timeout=40)

# VizieR CfA
probe('vizier_cfa', 'https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=II/328&-out.max=1', timeout=30)

# MAST
probe('mast_caom', 'https://mast.stsci.edu/api/v0.1/annotations?limit=1', timeout=30)

# SIMBAD Harvard
probe('simbad_cfa', 'https://simbad.cfa.harvard.edu/simbad/sim-script?output.format=ASCII&script=help', timeout=30)

# arXiv
probe('arxiv', 'https://arxiv.org/abs/2604.01323', timeout=20)

# Drive token
try:
    import subprocess
    tok = json.load(open('/home/z/my-project/upload/oauth_token_relais.json'))
    r = subprocess.run(
        ['curl', '-s', '-w', '\n%{http_code}', '-X', 'POST',
         tok['token_uri'],
         '-d', f"client_id={tok['client_id']}",
         '-d', f"client_secret={tok['client_secret']}",
         '-d', f"refresh_token={tok['refresh_token']}",
         '-d', 'grant_type=refresh_token'],
        capture_output=True, text=True, timeout=30)
    out = r.stdout.strip().rsplit('\n', 1)
    code = out[-1]
    body = json.loads(out[0]) if code == '200' else {}
    RESULTS['drive_token'] = {'ok': code == '200', 'status': code,
                              'has_access': bool(body.get('access_token')),
                              'expires_in': body.get('expires_in'),
                              'error': body.get('error')}
except Exception as e:
    RESULTS['drive_token'] = {'ok': False, 'status': 'EXC', 'snippet': str(e)[:200]}

for k, v in RESULTS.items():
    print(f"{k:14s} -> {'OK' if v.get('ok') else 'FAIL'} {v.get('status')} ({v.get('ms')} ms) {str(v.get('snippet',''))[:90]!r}")

with open('/home/z/my-project/data/tour18_probe_reseau.json', 'w') as f:
    json.dump({'horodatage': '2026-12-16', 'irsa_tcp': irsa_tcp, **RESULTS}, f, indent=2)
print('saved -> data/tour18_probe_reseau.json')
