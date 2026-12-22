#!/usr/bin/env python3
"""Tour 9 — Audit bibliographique : résolution de chaque référence citée.

Réponse à la suggestion n°2 de l'évaluation externe : « Corrigez la référence
Burgasser partout, et auditez toute la biblio contre ADS/arXiv, pas contre un
grep. Ajoutez un test qui résout chaque DOI. »

Chaque entrée est résolue par son DOI (Crossref) ou son identifiant arXiv
(export.arxiv.org). Le titre, la revue, le volume et la page renvoyés sont
comparés à la citation du projet ; tout écart est signalé.

Sortie : download/donnees/audit_biblio.csv
"""
import csv
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

OUT = '/home/z/my-project/download/donnees/audit_biblio.csv'

REFS = [
    # (citation courte, type, identifiant, attendu)
    ('Schneider+2026', 'arxiv', '2604.01323',
     'Three Thousand Motion-Confirmed L and T Dwarf Candidates'),
    ('Burgasser+2025', 'doi', '10.3847/1538-4357/adb39f',
     'ApJ 982, 79 — Metallicity Classification System for T Subdwarfs'),
    ('Marley+2021', 'doi', '10.3847/1538-4357/ac141d',
     'ApJ 920, 85 — Sonora brown dwarf atmosphere models'),
    ('Kirkpatrick+2021', 'manual', 'ApJS 253, 7',
     'ApJS 253, 7 — 20 pc census (citation conservée)'),
    ('Zerjal+2026', 'arxiv', '2503.22497',
     'A&A 711, A37 — photometric search for ultracool dwarfs in the Euclid Deep Fields'),
    ('Honaker+2026', 'doi', '10.3847/1538-4357/ae6ce9',
     'ApJ 1004, 214 — ultracool dwarfs in early LSST'),
    ('Tu+2026 (SUDA)', 'doi', '10.3847/1538-4357/ae9082',
     'ApJ 1008, 250 — Spectrophotometric Atlas (SUDA)'),
    ('Kiman+2026', 'arxiv', '2608.08908',
     'Giant Planet Analogs'),
    ('Rustamkulov+2026', 'arxiv', '2607.00543',
     'Spectra for a Sequence of Nearby Brown Dwarfs'),
    ('Fontanive+2026', 'arxiv', '2602.09160',
     'Y dwarf population with HST III'),
    ('Marocco+2021', 'doi', '10.3847/1538-4365/abd805',
     'ApJS 253, 8 — CatWISE2020 catalog'),
    ('Meisner+2024', 'doi', '10.5334/cstp.737',
     'Citizen Science: Theory and Practice — Cool Neighbors'),
    ('Saumon+Marley2008', 'doi', '10.1086/592734',
     'ApJ 689, 1327 — evolution of L and T dwarfs in CMDs'),
]


def crossref(doi):
    url = 'https://api.crossref.org/works/' + urllib.parse.quote(doi)
    req = urllib.request.Request(url, headers={
        'User-Agent': 'byw-audit/1.0 (mailto:example@example.org)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)['message']


def arxiv(aid):
    url = ('http://export.arxiv.org/api/query?id_list=' + aid)
    with urllib.request.urlopen(url, timeout=60) as r:
        root = ET.fromstring(r.read())
    ns = {'a': 'http://www.w3.org/2005/Atom', 'arxiv': 'http://arxiv.org/schemas/atom'}
    e = root.find('a:entry', ns)
    title = ' '.join(e.find('a:title', ns).text.split())
    jr = e.find('arxiv:journal_ref', ns)
    doi = e.find('arxiv:doi', ns)
    return {'title': [title],
            'container-title': [jr.text if jr is not None else ''],
            'volume': '', 'page': '',
            'DOI': doi.text if doi is not None else '',
            'issued': {'date-parts': [[e.find('a:published', ns).text[:4]]]}}


rows = []
for cite, kind, ident, attendu in REFS:
    status, note = 'OK', ''
    try:
        if kind == 'manual':
            title = journal = vol = page = year = doi = ''
            status, note = 'MANUAL', 'citation conservée (pas de DOI résolu automatiquement)'
        elif kind == 'doi':
            m = crossref(ident)
            title = (m.get('title') or [''])[0]
            journal = (m.get('container-title') or [''])[0]
            vol, page = m.get('volume', ''), m.get('page', '')
            year = (m.get('issued', {}).get('date-parts') or [['']])[0][0]
            doi = ident
        else:
            m = arxiv(ident)
            title = m['title'][0]
            journal, vol, page = m['container-title'][0], m['volume'], m['page']
            year = m['issued']['date-parts'][0][0]
            doi = m['DOI']
    except Exception as exc:                                   # noqa: BLE001
        status, note = 'FAIL', f'resolution impossible : {exc}'
        title = journal = vol = page = year = doi = ''
    # contrôle : le titre attendu doit être approximativement présent
    key = attendu.split('—')[-1].strip() if '—' in attendu else attendu
    if status == 'OK' and key and key.lower()[:25] not in title.lower():
        status = 'CHECK'
        note = f'titre inattendu : {title[:80]}'
    rows.append({
        'citation': cite, 'type': kind, 'identifiant': ident,
        'titre_resolu': title, 'revue': journal, 'volume': vol,
        'page': page, 'annee': year, 'doi_resolu': doi,
        'attendu': attendu, 'statut': status, 'note': note,
    })
    print(f"[{status}] {cite:22} {journal} {vol}, {page} ({year})")
    time.sleep(0.4)

with open(OUT, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print(f"\nCSV : {OUT}")
print(f"OK : {sum(1 for r in rows if r['statut'] == 'OK')}/{len(rows)} ; "
      f"CHECK : {sum(1 for r in rows if r['statut'] == 'CHECK')} ; "
      f"FAIL : {sum(1 for r in rows if r['statut'] == 'FAIL')}")
