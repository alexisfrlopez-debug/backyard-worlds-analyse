#!/usr/bin/env python3
"""Assemblage du lot v25 — téléchargement des composants depuis Drive
via le compte de service (jeton jamais imprimé)."""
import sys

import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request as GRequest

SA_JSON = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
LOT = "/home/z/my-project/work/lot"

# (file_id, chemin relatif sous work/lot)
FILES = [
    # --- 38 CSV corrigés (06-donnees-csv-corriges) ---
    ("1y1zDDDZ3QzrCeHGgzQoJ_oSvNGVGqByM", "download/cibles_apt_import.csv"),
    ("1h3KtCnsuDuj2yum4cWBf1wQpG6U97t4-", "download/byw_y_rendement_modele.csv"),
    ("1b2YylbCQM-7b8nZjuHRoiYihP-0XXYQ5", "download/byw_y_jwst_etc_apt.csv"),
    ("1bbBE1QyVXLcL2cjWKz-1hqoVmZhxRQu_", "download/byw_y_jwst_cycle7_plan.csv"),
    ("1nlBuhDqfm5uekDf5UTykc5VZVOx92Iea", "download/byw_y_jwst_2027.csv"),
    ("1im3uYgWB6GyTfcudZidSceuqlSEsgJBN", "download/byw_w2_only_candidates_Y_2026.csv"),
    ("1Lu5WqQzSepAjoiCbPyw7tqgRAn1LKyGu", "download/byw_vtan_montecarlo.csv"),
    ("1_uMi1TwxCuM69U-PVDLZvJ8noa4R9Gky", "download/byw_voieB_epoques_parallaxe.csv"),
    ("1VJhL8hNkPU1ZYkAt4djD0zgOR_g8EgVn", "download/byw_spherex_dr1_empilement.csv"),
    ("1O5ioS_JAIrj5BvAMgUWWEI1KHxt201dc", "download/byw_spherex_couleur_type.csv"),
    ("1uXTEmWqGRlDdXPuC7SE62j6aM4fxyAT9", "download/byw_spherex_completude_PY.csv"),
    ("1lKsuZRVt-vaQePwbhT8l8f-hVueFj1tz", "download/byw_sous_naines_candidates.csv"),
    ("1j21d2JPPoJoIlZifEaZYMTp8zxTA9y1j", "download/byw_simbad_verifications.csv"),
    ("1Dlsi84aXT9HwENSLJz33pKw4tZmXwoIB", "download/byw_rendement_calibration.csv"),
    ("1j5Xu8-IgZhFTkUd_xSkIorkxEDQa6YSF", "download/byw_priorites_spectroscopiques.csv"),
    ("1LGGjp3xhU2h-69VW36wIFPMgXJ-RgVa-", "download/byw_metallicite_file_dr4.csv"),
    ("1oLQd0ro8S__4Mv7GSSHFdalvIhYNuIJR", "download/byw_metallicite_7_candidates.csv"),
    ("1HAfB5hWRIho1wQWZbtANzW5KezvfJyLr", "download/byw_metallicite_7_apt.csv"),
    ("1iSlUnjyfzQPx7CsQUcIlBaKNSitRWbZD", "download/byw_mast_ecran.csv"),
    ("1AnKCNxvyxL5HYf2TXYssexo_mtZn9pUW", "download/byw_j133928_arbitrage.csv"),
    ("1nR1aRsMFtZ-xVtErZXaX0JE4Lw4aN57d", "download/byw_honaker_2026b_recoupement.csv"),
    ("1IdxTywopXJddrtBRUcZlTBDQPGdxFQeE", "download/byw_gaia_dr4_parallaxes.csv"),
    ("1DNa9dqO8QCBtB9LcDWXcVOW7gPQRXLVt", "download/byw_gaia_dr4_balayage_complet.csv"),
    ("1-FQVM7ujSznInSz6DYcg4wMNjegW54pO", "download/byw_gaia_dr3_parallaxes.csv"),
    ("10H9F-U9Bgalvu9TKfEsSD_oJjlfTFGhU", "download/byw_euclid_q1_empilement.csv"),
    ("16xKl4xNmvnll4mdCXABAkEzJMaS4bw1e", "download/byw_etc_jdox_saisie.csv"),
    ("1brARxzsj8UH77V5hktrTYVB1WTkfW6CN", "download/byw_essai2026_recoupement.csv"),
    ("1iNu6v7VHYMNz0jegucgdyHurha4E18m2", "download/byw_cycle7_liste_tour17.csv"),
    ("1QWwIpr4QfYO9gys-V2QvM2MtuBT9SZGr", "download/byw_cycle7_liste_tour12.csv"),
    ("1V7hXYvwItim09rPPhFltcjuXuPDHp6lH", "download/byw_compagnons_binaires.csv"),
    ("1n6NKtgwmXZKFr9XGKuagqpADoXCNiHiq", "download/byw_comobiles_parallaxes.csv"),
    ("1OqMlKO7Vae64qs6G8htQQnEzEekVdb9p", "download/byw_champs_references_gaia.csv"),
    ("1NRr4UtxPegCPhAJqf0ddp0wnBbpWGWCv", "download/byw_candidates_LT_2026.csv"),
    ("1tHjmlfwwYpBMBrmD-ASK27udMIsQtdXT", "download/byw_bruit_par_cible.csv"),
    ("1NLUDOiKpcw5iQr8ron5Ws4EpgFjh_-Us", "download/byw_audit_nouveaute_2026.csv"),
    ("13y7FVjXO8ip3ync0lraS0FANAyDHfiis", "download/byw_allwise_empilement.csv"),
    ("1pevD2q5Va4bdw63kRAeu78XUl4ykyeiK", "download/audit_biblio.csv"),
    # --- 23 figures (07-figures) ---
    ("1xYnmOdCHNWdE2xnphGUft2f_dFSocsQK", "download/20_dr4_balayage_complet.png"),
    ("1bNd6IGPuIcvCudBzUViBgmjTmUx3ZrGa", "download/19_suites_veille.png"),
    ("16zBb2RP2z7MHrjrujev9zWTbyCCsX2r_", "download/18_empilements_science_gratuite.png"),
    ("1e-TbaOnpmAkYOgt0votMcFk19rMM2pfv", "download/17_calibration_rendement.png"),
    ("1x3Y60QYQ41M8QUOe-N2VMC4TjuYHvtxJ", "download/16_hierarchique_dr4.png"),
    ("142GnjHtDDv6wT-GfI5DniZQzdP7Ns93v", "download/15_rendement_y_calibration.png"),
    ("1AJObS5N2K5PWWnmOazHhEtKmKekf19h_", "download/14_montecarlo_vtan_scores.png"),
    ("1_umGOE664gpmyQeNj36zt1z_fBrFdmpT", "download/13_parallaxes_classement.png"),
    ("1f53CZ2_pa8tus_tVqvU_IT6dNpQMBp4u", "download/12c_fonction_selection.png"),
    ("1eAVfoWE3bvkgFPpazFI-vOX3epUueyJ_", "download/12b_gaia_dr4.png"),
    ("1eAVhrK9Wteb-QgoTSpogol-0-tpxhcL", "download/12_gaia_parallaxes.png"),
    ("1GKWiqxKr96_G0OGGlnjmqUSg1-DZ-kSM", "download/11_y_jwst_cycles.png"),
    ("1mE0PYm1csm_-m4lt1oEKwgBQ_ZoZCf1v", "download/11_y_jwst_2027.png"),
    ("1CGdOpQO_0ZaQs_nxOYIf8dScPHzQ5ZMD", "download/10_sous_naines_et_binaires.png"),
    ("1pK_AeUYs1A0g2UWFbgkMwPgEFgB339E7", "download/09_priorites_spectroscopiques.png"),
    ("1N_5axDo09Ok0u9GCLB21oevyw3_uWty-", "download/08_couverture_catalogues.png"),
    ("1f0uelrv4ehzKP6awgulKOM-leAq9jd8a", "download/07_cinematique.png"),
    ("1curtilJAHWAUZ9QHuDD0iEZRbu9S1Z40", "download/06_benevoles.png"),
    ("17mm_kkZ2qUi_wgnJaQAm_r5n6yG8-T--", "download/05_distances.png"),
    ("1ZtVkJwLXQctWHtXKTmblCE6m9DU1sOP-", "download/04_couleur_type.png"),
    ("1JH98svtZ2AzmAq_Bim4emiY1EALpsyYf", "download/03_mouvements_propres.png"),
    ("1k5o0u4hbXaaTz1HnQR6gFXEapyF5OX_w", "download/02_carte_ciel.png"),
    ("1E8ROxN8OT3q7_pS8XmaQvYcPlSqBLphx", "download/01_types_spectraux.png"),
    # --- 123 spectres SPHEREx recoupés (tour 14) ---
    ("1_RAioNkTSluaMJPImq_nh498F2wInWUE", "download/byw_spherex_spectres_recoupes.zip"),
    # --- CSV/JSON de l'ère SPHEREx (tours 22-25, petits dérivés) ---
    ("1QxMD7UQdq87QF8GOvHSxYxOL48OMiqI5", "download/spherex_empilement_par_cible.csv"),
    ("1xz6JGRk_DufcwUEqPNpGuhj1wy3P-Unl", "download/spherex_empilement_par_bande.csv"),
    ("1K6FIKToEucTgbzFBZt2oPcIKnJEMoPfX", "download/spherex_resume_par_cible.csv"),
    ("18cP1T_TsW21IsbmiyXFYJzFZjJoBEJsT", "download/spherex_echecs.csv"),
    ("1e86LgmC7uvja2qVyEkv32qA2Moe9aQBd", "download/cutouts_par_cible.csv"),
    ("1AOUEIdGr3YtGpqXWkvu49FlEZ3pgqCVl", "download/croisement_complet.csv"),
    ("14mdkNDyY3W--zOSAiT5B_ZUT8hJi2sa4", "download/kmeans_par_cible.csv"),
    ("1F4Z0VPCuvTlhxOQWtQUZ9X2VU01QO86O", "download/kmeans_resume.json"),
    ("1NTiaSEw7mKwDUxghpjjArWkvabvkr2Jx", "download/croisement_spherex_allwise_gaia.xlsx"),
    ("1GUqb9UEKKqmBWLs35VLN7TrgnVr8Vbys", "download/kmeans_spherex_discriminant.xlsx"),
    ("1V6oUCjPK9Od8q_qVoMSYtvTKl7oE2Mf5", "download/reprise_dr2_cibles_priorisees.csv"),
    ("1_WsI9UAti0baMyHkY8Zh_usPer0jgWd4", "download/reprise_dr2_cibles.xlsx"),
    ("1QQ_yl6Xt-VqQr9eBe-U3oD9NunkHKKWU", "download/byw_euclid_mer_cones.csv"),
    ("1xLmiY6AuGntNX7Tz2_rnFR43iVxeZx0j", "download/journal_spherex_photo.json"),
    # --- scripts de la suite v22 (run SPHEREx) ---
    ("1werlBaZiTjzeFjrKYWEIc4u-xg6RxLT8", "scripts_suite_v22/untimely_batch.py"),
    ("1-RteYwN7jFdhrcOMdcFmAP2O84zBqojB", "scripts_suite_v22/spherex_photometrie.py"),
    ("1AfEnWLxWcxwFrFLXNZg0VWciApULn6Kc", "scripts_suite_v22/test_spherex_photometrie.py"),
    ("1FWyKnODh6cF-BtJcK_DJwLFszibbmbSK", "scripts_suite_v22/test_untimely_batch.py"),
    ("181YDTq7KMcCzSKy-alsG9RuUDx15hBUv", "scripts_suite_v22/irsa_batch_v2_2.py"),
    ("1x4N9ssIAQm5wcmt4HQl5Mczcp3TO8uT6", "scripts_suite_v22/cutouts_porteurs.py"),
    ("191Ky0Pr7hrua5UwTNKrvL9BVshw_xWfS", "scripts_suite_v22/fits_bintable_test.py"),
    ("1nMPhxcjwwD0yYG2ZMH0UfDbiw1cUJ1Ay", "scripts_suite_v22/test_cutouts_porteurs.py"),
    ("1bteznOXDza60FqhTFByB9_VT48QR8nQ8", "scripts_suite_v22/cibles_163.csv"),
    ("1oH7s9ZLTGW9jaKyJkAcSQqdNAuFCjmL1", "scripts_suite_v22/lancer_tout.bat"),
    ("1AVTPh4BNf9qGI7I_xMIUNBDDCcU9uWlf", "scripts_suite_v22/README_suite_v22.md"),
    # --- zips par tour (inspection) ---
    ("1d2CRu_4B0chiXgdyEssT5DazxLlzbQhX", "../zips_tours/backyard_worlds_tour20_cloture_run_spherex.zip"),
    ("1mb_P7FYCOHKTwqmMTVRUUGuzfnLtmBij", "../zips_tours/backyard_worlds_tour21_empilement.zip"),
    ("1Rc-WSDJSzuQ_-yb6qK6fmDxxHeN3sCF6", "../zips_tours/backyard_worlds_tour22_croisement.zip"),
    ("1lO-q0lBTq7QBlZffXwav2RCeBaYh_RsO", "../zips_tours/backyard_worlds_tour23_rnaas_kmeans.zip"),
    ("1rd2tmnNOpj9d02M2Nj8SRiV38Aux4Nux", "../zips_tours/backyard_worlds_tour24_actions_tableau2.zip"),
    ("1B-Cehjr8xyPQdBessLtOlYfwib6xMyrW", "../zips_tours/backyard_worlds_tour25_pack_evaluation.zip"),
]


def main():
    creds = service_account.Credentials.from_service_account_file(
        SA_JSON, scopes=["https://www.googleapis.com/auth/drive"])
    creds.refresh(GRequest())
    token = creds.token  # jamais imprimé
    hdr = {"Authorization": f"Bearer {token}"}
    ok, errs = 0, []
    for fid, rel in FILES:
        out = f"{LOT}/{rel}"
        import os
        os.makedirs(os.path.dirname(out), exist_ok=True)
        r = requests.get(
            f"https://www.googleapis.com/drive/v3/files/{fid}?alt=media",
            headers=hdr, timeout=180)
        if r.status_code == 200 and r.content:
            with open(out, "wb") as fh:
                fh.write(r.content)
            ok += 1
            print(f"OK  {rel} ({len(r.content)} o)")
        else:
            errs.append((rel, r.status_code))
            print(f"ERR {rel} -> HTTP {r.status_code}")
    print(f"\n{ok} fichiers téléchargés, {len(errs)} erreurs")
    for rel, code in errs:
        print("  ERREUR :", rel, code)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
