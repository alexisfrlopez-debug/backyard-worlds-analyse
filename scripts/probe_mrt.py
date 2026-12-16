"""Sonde : déterminer la structure exacte des lignes de donnees de Table1.mrt."""
import re

PATH = '/home/z/my-project/data/schneider2026/Table1.mrt'

with open(PATH, encoding='utf-8') as fh:
    lines = fh.read().splitlines()

data_lines = [l for l in lines[162:] if l.strip()]
print(f"Nb lignes de donnees: {len(data_lines)}")

# 1) Test : expansion des tabulations -> alignement sur la spec byte-by-byte ?
line = data_lines[0]
print("\n== Test expandtabs vs spec bytes (ligne 0) ==")
print("brute:", repr(line[:60]))
for tw in (1, 2, 4, 8):
    exp = line.expandtabs(tw)
    checks = {
        'Name(1-20)': exp[0:20],
        'pmRA(22-30)': exp[21:30],
        'phot-type(357-362)': exp[356:362] if len(exp) >= 362 else 'TROP COURT',
        'W2(308-315)': exp[307:315] if len(exp) >= 315 else 'TROP COURT',
        'len': len(exp),
    }
    print(f" tabwidth={tw}: {checks}")

# 2) Champs separes par tabulation pour la ligne la plus remplie
def numeric_count(l):
    return sum(1 for f in l.split('\t') if re.fullmatch(r'-?\d+\.\d+', f.strip()))

full = max(data_lines, key=numeric_count)
print("\n== Ligne la plus remplie (%d valeurs numeriques) ==" % numeric_count(full))
for i, f in enumerate(full.split('\t')):
    s = f.strip()
    mark = ' <<<' if s else ''
    print(f"{i:3d} {repr(f)}{mark}")

# 3) Repartition des valeurs de phot-type et Note
types = {}
notes = {}
for l in data_lines:
    toks = l.split('\t')
    t = toks[62].strip() if len(toks) > 62 else '?'
    n = toks[66].strip() if len(toks) > 66 else '?'
    types[t] = types.get(t, 0) + 1
    notes[n] = notes.get(n, 0) + 1
print("\n== phot-type (tok 62):", dict(sorted(types.items(), key=lambda kv: kv[0])))
print("\n== Note (tok 66):", notes)
