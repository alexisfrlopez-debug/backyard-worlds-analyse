#!/usr/bin/env python3
"""Diff normalisé baseline (générateur brut) vs PDF courant du rapport.

Retire l'ameublement de page (en-têtes/pieds/numéros), puis diff par
paragraphes pour identifier les écarts (patches des tours 13-18 non portés
dans le générateur + corrections v26 à appliquer).
"""
import difflib
import re
import sys

FURNITURE = re.compile(
    r'^(Alexis Lopez — .{0,60}|Backyard Worlds : Planet 9 · .{0,60}'
    r'|\d{1,2}|Page \d+.*)$')


def paragraphs(path):
    txt = open(path, encoding='utf-8').read()
    # fusionne les lignes coupées ; sépare sur lignes vides
    blocks, cur = [], []
    for ln in txt.split('\n'):
        if FURNITURE.match(ln.strip()):
            continue
        if not ln.strip():
            if cur:
                blocks.append(' '.join(cur))
                cur = []
            continue
        cur.append(ln.strip())
    if cur:
        blocks.append(' '.join(cur))
    return [re.sub(r'\s+', ' ', b).strip() for b in blocks if b.strip()]


def norm(s):
    s = re.sub(r'(\d)\s(\d{3})', r'\1\2', s)      # 137 095 -> 137095
    s = re.sub(r'\s+', ' ', s)
    return s.lower()


a = paragraphs(sys.argv[1])
b = paragraphs(sys.argv[2])
sm = difflib.SequenceMatcher(None, [norm(x) for x in a],
                             [norm(x) for x in b], autojunk=False)
n_missing = n_extra = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal':
        continue
    for line in a[i1:i2]:
        if len(line) > 60:
            n_missing += 1
            print(f'--- BASELINE[{i1}] : {line[:180]}')
    for line in b[j1:j2]:
        if len(line) > 60:
            n_extra += 1
            print(f'+++ COURANT  [{j1}] : {line[:180]}')
    print()
print(f'== blocs baseline absents du courant : {n_missing} ; '
      f'blocs courants absents de la baseline : {n_extra}')
