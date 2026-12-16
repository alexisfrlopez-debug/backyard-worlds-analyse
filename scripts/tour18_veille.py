#!/usr/bin/env python3
"""Tour 18 — Veille : VizieR (Schneider+2026 ingere ?), Zenodo (403 attendu)."""
import json
import urllib.parse
import urllib.request

ROOT = "/home/z/my-project"
out = {"horodatage": "2026-12-16"}

# ---------------------------------------------------------------------------
# 1) VizieR CfA : Schneider+2026 ingere ? (recherche par mots-cles + par arXiv)
# ---------------------------------------------------------------------------
try:
    from astroquery.vizier import Vizier
    Viz = Vizier(vizier_server="vizier.cfa.harvard.edu")
    res = Viz.find_catalogs("Backyard Worlds", ["J/AJ"])
    out["vizier_backyard_worlds"] = sorted(res.keys())
    res2 = Viz.find_catalogs("Three Thousand Motion", ["J/AJ"])
    out["vizier_three_thousand"] = sorted(res2.keys())
except Exception as e:                       # noqa: BLE001
    try:
        # fallback : requete directe
        data = urllib.parse.urlencode({
            "-c": "0 0", "-c.rs": 0.1, "-source": "J/AJ",
            "-out.max": 1}).encode()
        req = urllib.request.Request(
            "https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ/164/3",
            headers={'User-Agent': 'zcode-agent'})
        with urllib.request.urlopen(req, timeout=60) as r:
            ok = r.status == 200
        out["vizier_fallback_direct"] = ok
        out["vizier_astroquery_error"] = str(e)[:200]
    except Exception as e2:                  # noqa: BLE001
        out["vizier_fallback_direct"] = f"ECHEC {str(e2)[:200]}"

# verification par mots-cles via l'interface texte (asu-tsv ne liste pas les
# catalogues) : chercher "Schneider" dans les catalogues recents de l'AJ
try:
    data = urllib.parse.urlencode({
        "-text": "Schneider 2026 Three Thousand",
        "-source": "J/AJ", "-out.max": 10}).encode()
    req = urllib.request.Request(
        "https://vizier.cfa.harvard.edu/viz-bin/VizieR?-source=J/AJ",
        data=data, headers={'User-Agent': 'zcode-agent'})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read().decode('utf-8', 'replace')
    out["vizier_aj_text_search_hits"] = body.count("Three Thousand")
except Exception as e:                       # noqa: BLE001
    out["vizier_aj_text_search_hits"] = f"ECHEC {str(e)[:150]}"

# ---------------------------------------------------------------------------
# 2) Zenodo : toujours 403 ? (deux essais espaces)
# ---------------------------------------------------------------------------
codes = []
for k in range(2):
    try:
        req = urllib.request.Request(
            "https://zenodo.org/api/records/25227975",
            headers={'User-Agent': 'zcode-agent'})
        with urllib.request.urlopen(req, timeout=30) as r:
            codes.append(r.status)
    except urllib.error.HTTPError as e:
        codes.append(e.code)
    except Exception as e:                   # noqa: BLE001
        codes.append(str(e)[:60])
out["zenodo_status"] = codes

with open(f"{ROOT}/data/tour18_veille.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(json.dumps(out, indent=1, ensure_ascii=False))
