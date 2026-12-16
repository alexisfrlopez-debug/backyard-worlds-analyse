#!/usr/bin/env python3
"""Tour 16 — Sync Google Drive : dossier d'évaluation réduit à 5 documents.

1) Téléverse les 5 PDF fusionnés (16e session) dans le dossier d'évaluation
   ET dans le dossier parent ; met à jour le LISEZMOI (structure 5 documents)
   dans les deux dossiers et le REPRISE dans le parent.
2) Met à la corbeille — dans le DOSSIER D'ÉVALUATION UNIQUEMENT — les 15 PDF
   originaux et les 3 doublons/stubs repérés (ancien t9 76,7 Ko, LISEZMOI
   1,2 Ko) ; corbeille aussi le stub REPRISE 9,7 Ko du dossier parent
   (doublon homonyme périmé du fichier mis à jour). Les originaux restent
   intacts dans le dossier parent, sur GitHub et dans Zenodo v15.
3) Liste les deux dossiers pour vérification finale.
"""
import json
import os
import sys

sys.path.insert(0, '/home/z/my-project/scripts')
import drive_sync as ds  # noqa: E402

ROOT = '/home/z/my-project'
DL = f'{ROOT}/download'
FOLDER_PDF = '1DxCfVRALvVF2QHldZjKhPKKn9gVONusC'      # « PDF - évaluation du projet »
FOLDER_PARENT = '1MCE3NveJAbHxy7AgHP5rGOISsxW-DF7T'   # « Backyard Worlds Planet 9 - Analyse »

MERGED = [
    '01_reponses_evaluations_journaux_execution.pdf',
    '02_rapport_analyse_note_rnaas.pdf',
    '03_proposition_jwst_cycle7_fr_en.pdf',
    '04_demandes_temps_ddt_2027_plan_sol.pdf',
    '05_preparation_phase1_coordination.pdf',
]

# mises à jour de contenu (id explicites : deux homonymes existent parfois)
PATCH = [
    (f'{DL}/LISEZMOI-evaluation-projet.txt', '1V1dG-8Lc4TQzYzOUTfsfuKfKLIW5zdpk',
     'éval/LISEZMOI'),
    (f'{DL}/LISEZMOI-evaluation-projet.txt', '15bCjlBQcAzpUMYfl_s9SlrjCB0Xzgi6X',
     'parent/LISEZMOI'),
    (f'{ROOT}/work/repo/download/REPRISE_PROJET.md', '174Tamo5O8CWAlGszABQ6pihqETPTw3QU',
     'parent/REPRISE'),
]

# corbeille — dossier d'évaluation uniquement (15 originaux + 2 doublons)
TRASH_EVAL = {
    'journal_suites_empilements_2026-12-16.pdf': '1ENj50xCbj1HGTBns8BWc8ZMOgmt43FOA',
    'rapport_backyard_worlds_analyse.pdf': '1boDn-uyEoTxVBuBKiNTHlAWo1ZnkkVab',
    'journal_empilements_science_gratuite_2026-12-16.pdf': '1SauIKpYPa2q498erqkUyPL3-ora242DX',
    'reponse_evaluation_2026-12-16_tour13.pdf': '1Y7yZMa5FcY62wL3EtxGMNjmjgFIs8TD7',
    'reponse_evaluation_2026-12-14_tour9.pdf': '14UpvsOhkRW9qYN-GdnnWgcefsfu8bhK0',
    'draft_note_rnaas_gaia_dr4_en.pdf': '1mXO-j_cBCJz8FkDpQkMY7P03u_ia26Tj',
    'preparation_phase1_etc_apt_mast.pdf': '1uTYUKMtT12xlitCDO5Jx7_lgAQ7jvVaN',
    'plan_suivi_sol_metallicite_gnirs.pdf': '1t9BbFkOoWrS5sfYJ9gYIueN69qb8whSL',
    'demande_ddt_2027_top3_en.pdf': '14l-RETWamCMCFvc_Pld1fAaCcdcK1LkI',
    'proposition_jwst_cycle7_en_draft.pdf': '1pcX2slGFjtDV8wOPAw0jdHRrf61VsQTL',
    'proposition_jwst_cycle7_brouillon.pdf': '1_4Y07lXTS3cdg1YXi-c1N4jHZuyVOH-4',
    'reponse_evaluation_2026-12-16_tour12.pdf': '1FuSyea9w5ugyuLOa3Ev_r2YQXlD8i4Jx',
    'reponse_evaluation_2026-12-15_tour11.pdf': '1UsZ0NUijxtGB0zgINIjQdclpjONET1Ix',
    'reponse_evaluation_2026-12-15_tour10.pdf': '18Sr9ihUbL9HXWSefkTlftssaRUpHB9sM',
    'reponse_evaluation_2026-12-14_tour9.pdf (doublon 76,7 Ko)':
        '1cpgJTa_B33P162pLphCQSER1LuZtjEhF',
    'reponse_evaluation_externe.pdf': '1upizZACeD12ozTUH_bri9DNmeSRnjs2v',
    'LISEZMOI-evaluation-projet.txt (stub 1,2 Ko)': '1WxYz7t21s2xdNtS6sQAeCPyOFVyWnemn',
}
# corbeille — dossier parent : stub REPRISE périmé homonyme
TRASH_PARENT = {
    'REPRISE_PROJET.md (stub 9,7 Ko)': '1mIdBevWDpYpApmVBUznrCQwau0wQfTQx',
}

conf = ds.load_conf()
token = ds.refresh_access(conf)[0]
print('jeton OAuth obtenu')

# 1) uploads
ok_uploads = True
for name in MERGED:
    p = f'{DL}/{name}'
    for folder_id, label in [(FOLDER_PDF, 'éval'), (FOLDER_PARENT, 'parent')]:
        try:
            ds.upload(token, p, folder_id)
            print(f'+ {label}/{name} ({os.path.getsize(p) / 1e6:.2f} Mo)')
        except Exception as e:  # noqa: BLE001
            ok_uploads = False
            print(f'  ÉCHEC {label}/{name} :', str(e)[:140])

for path, rid, label in PATCH:
    try:
        ds.upload(token, path, None, remote_id=rid)
        print(f'~ {label} mis à jour')
    except Exception as e:  # noqa: BLE001
        ok_uploads = False
        print(f'  ÉCHEC {label} :', str(e)[:140])

if not ok_uploads:
    sys.exit('abandon : corbeille reportée (uploads en échec)')

# 2) corbeille (soft delete)
def trash(fid, label):
    try:
        ds.drive(token, f'/files/{fid}', json.dumps({'trashed': True}).encode(),
                 method='PATCH')
        print(f'x corbeille : {label}')
    except Exception as e:  # noqa: BLE001
        print(f'  ÉCHEC corbeille {label} :', str(e)[:140])

for label, fid in TRASH_EVAL.items():
    trash(fid, f'éval/{label}')
for label, fid in TRASH_PARENT.items():
    trash(fid, f'parent/{label}')

# 3) vérification
for folder_id, label in [(FOLDER_PDF, 'DOSSIER D\'ÉVALUATION'),
                         (FOLDER_PARENT, 'DOSSIER PARENT')]:
    remote = ds.list_folder(token, folder_id)
    print(f'\n=== {label} : {len(remote)} fichiers ===')
    for name, f in sorted(remote.items()):
        print(f'  {name} ({int(f.get("size") or 0) / 1e6:.2f} Mo)')
print('\nSync tour 16 terminée')
