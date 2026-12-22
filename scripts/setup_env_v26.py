#!/usr/bin/env python3
"""Mise en place de l'environnement de génération v26.

- copie les CSV/JSON/PNG sources depuis work/lot/download vers
  download/donnees et download/graphiques ;
- reconstruit data/mc_summary.json (valeurs du §10.6 du rapport courant) ;
- crée data/tour12_programme.json / tour12_yield_regen.json (chargés mais
  non consommés par generate_proposition_en.py) ;
- extrait les couvertures (page 1) des parties actuelles -> data/cover_*.pdf
  pour la fusion corps+couverture des générateurs.
"""
import json
import os
import shutil

from pypdf import PdfReader, PdfWriter

ROOT = '/home/z/my-project'
SRC = f'{ROOT}/work/lot/download'
PARTS = f'{ROOT}/work/parts'
DONNEES = f'{ROOT}/download/donnees'
GRAPH = f'{ROOT}/download/graphiques'
DATA = f'{ROOT}/data'

for d in (DONNEES, GRAPH, DATA):
    os.makedirs(d, exist_ok=True)

# ------------------------------------------------------------------ sources
for f in sorted(os.listdir(SRC)):
    if f.endswith(('.csv', '.json')):
        dst = os.path.join(DONNEES, f)
        if not os.path.exists(dst):
            shutil.copy2(os.path.join(SRC, f), dst)
for f in sorted(os.listdir(SRC)):
    if f.endswith('.png'):
        dst = os.path.join(GRAPH, f)
        if not os.path.exists(dst):
            shutil.copy2(os.path.join(SRC, f), dst)
print('CSV/JSON copiés :', len(os.listdir(DONNEES)),
      '· PNG copiés :', len(os.listdir(GRAPH)))

# -------------------------------------------------- mc_summary.json (§10.6)
mc = {
    "sous_naines": {
        "P_sup200_ge_090": 4,
        "P_sup200_ge_050": 18,
        "detail": {
            "J133928.30-513546.8": {"v_tan_nominal": 910, "v_tan_p16": 688,
                                     "v_tan_p84": 1202, "P_vtan_sup_200": 1.00},
            "J123908.72+073226.1": {"v_tan_nominal": 545, "v_tan_p16": 418,
                                     "v_tan_p84": 710, "P_vtan_sup_200": 1.00},
            "J232218.67-790754.9": {"v_tan_nominal": 381, "v_tan_p16": 280,
                                     "v_tan_p84": 519, "P_vtan_sup_200": 0.98},
            "J084405.60-105250.4": {"v_tan_nominal": 295, "v_tan_p16": 220,
                                     "v_tan_p84": 397, "P_vtan_sup_200": 0.91},
            "J022605.11-682322.9": {"v_tan_nominal": 262, "v_tan_p16": 197,
                                     "v_tan_p84": 350, "P_vtan_sup_200": 0.82},
            "J204626.36-223819.5": {"v_tan_nominal": 261, "v_tan_p16": 201,
                                     "v_tan_p84": 339, "P_vtan_sup_200": 0.85},
        },
    },
    "classement": {
        "spearman_median": 0.939, "spearman_p5": 0.936, "spearman_p95": 0.942,
        "drang_median": 19, "top50_conserve": 48,
    },
}
with open(f'{DATA}/mc_summary.json', 'w', encoding='utf-8') as fh:
    json.dump(mc, fh, ensure_ascii=False, indent=1)
print('mc_summary.json reconstruit (valeurs §10.6 du rapport du 25e tour)')

# ------------------------------------------- JSONs chargés mais non consommés
for name in ('tour12_programme.json', 'tour12_yield_regen.json'):
    path = f'{DATA}/{name}'
    if not os.path.exists(path):
        with open(path, 'w', encoding='utf-8') as fh:
            json.dump({"note": "reconstruit v26 — chargé mais non consommé "
                              "par generate_proposition_en.py"}, fh)

# ------------------------------------------------ couvertures depuis parties
COVERS = {
    'rapport_backyard_worlds_analyse.pdf': 'cover_rapport.pdf',
    'proposition_jwst_cycle7_brouillon.pdf': 'cover_proposition.pdf',
    'proposition_jwst_cycle7_en_draft.pdf': 'cover_proposition_en.pdf',
    'demande_ddt_2027_top3_en.pdf': 'cover_ddt_2027.pdf',
    'plan_suivi_sol_metallicite_gnirs.pdf': 'cover_plan_sol.pdf',
    'preparation_phase1_etc_apt_mast.pdf': 'cover_preparation.pdf',
}
for src, dst in COVERS.items():
    w = PdfWriter()
    w.add_page(PdfReader(f'{PARTS}/{src}').pages[0])
    with open(f'{DATA}/{dst}', 'wb') as fh:
        w.write(fh)
    print('couverture :', dst,
          f'({os.path.getsize(f"{DATA}/{dst}") // 1024} Ko)')
print('ENV v26 PRÊT')
