#!/usr/bin/env python3
"""Tour 12 — Feuille de saisie ETC JDox régénérée (liste A-15 + snapshots + TA).

Étend la feuille du 11ᵉ tour (42 lignes) : 15 calculs NIRSpec Fixed Slit de la
liste resserrée + 15 snapshots NIRCam d'acquisition + 28 époques NIRCam
(voie B 4 époques phasées + snapshots A) + 15 tests WATA-CLEAR.
Sortie : download/donnees/byw_etc_jdox_saisie.csv (remplace, schéma étendu).
"""
import pandas as pd

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/download/donnees/byw_etc_jdox_saisie.csv"

liste = pd.read_csv(f"{ROOT}/download/donnees/byw_cycle7_liste_tour12.csv",
                    encoding="utf-8-sig")
plan = pd.read_csv(f"{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv",
                   encoding="utf-8-sig")
epochsB = pd.read_csv(f"{ROOT}/download/donnees/byw_voieB_epoques_parallaxe.csv",
                      encoding="utf-8-sig")
etc = pd.read_csv(f"{ROOT}/download/donnees/byw_y_jwst_etc_apt.csv",
                  encoding="utf-8-sig")
etc = etc.set_index("nom_catwise")

rows = []
n = 0
# 1) spectroscopie NIRSpec des 15 cibles A
for _, t in liste.iterrows():
    n += 1
    e = etc.loc[t["nom_catwise"]]
    rows.append({
        "n_calcul": f"{n:02d}", "classeur_etc": "NIRSpec Fixed Slit",
        "cible": t["nom_catwise"],
        "ra_deg": f"{plan[plan['nom_catwise']==t['nom_catwise']]['ra_deg'].iloc[0]:.4f}",
        "dec_deg": f"{plan[plan['nom_catwise']==t['nom_catwise']]['dec_deg'].iloc[0]:.4f}",
        "configuration": "G395H/F290LP (R ~ 2 700)",
        "fente_filtre": "S200A1", "type_source": "ponctuelle",
        "spectre_source": "continu plat en F_nu",
        "densite_flux_uJy_444W": e["flux_444W_uJy"],
        "mag_AB_F444W": e["F444W_AB_estime"],
        "fond": "1,2 x zodiacal minimal", "trame": "NRSIRS2",
        "temps_total_demande": "~10 ks (recette benchmark)",
        "snr_attendu_modele": f"S/N ~ {e['SNR_spec_2h_par_element']:.0f} / element apres 2 h",
        "temps_budget_sur_source": "2 h sur source",
        "observation_associee": "voie A : NIRSpec apres snapshot",
        "notes": f"voie A tour 12 (rang P(Y) {int(t['rang_PY'])}) ; acquisition par snapshot + pointage aveugle reference",
    })
# 2) snapshots d'acquisition NIRCam des 15 cibles A
for _, t in liste.iterrows():
    n += 1
    e = etc.loc[t["nom_catwise"]]
    rows.append({
        "n_calcul": f"{n:02d}", "classeur_etc": "NIRCam Imaging",
        "cible": t["nom_catwise"], "ra_deg": "", "dec_deg": "",
        "configuration": "F444W, trame complete",
        "fente_filtre": "F444W", "type_source": "ponctuelle",
        "spectre_source": "continu plat en F_nu",
        "densite_flux_uJy_444W": e["flux_444W_uJy"],
        "mag_AB_F444W": e["F444W_AB_estime"],
        "fond": "zodiacal minimal", "trame": "FULL",
        "temps_total_demande": "~2 x 30 s (S/N ~ 300 attendu)",
        "snr_attendu_modele": f"S/N ~ {e['SNR_img_2expositions_30s']:.0f} en 2 x 30 s",
        "temps_budget_sur_source": "~1 min",
        "observation_associee": "snapshot d'acquisition (voie A)",
        "notes": "mesure de position rappellee Gaia DR4 -> pointage NIRSpec",
    })
# 3) tests WATA-CLEAR par cible A (classeur NIRSpec Target Acquisition)
for _, t in liste.iterrows():
    n += 1
    e = etc.loc[t["nom_catwise"]]
    rows.append({
        "n_calcul": f"{n:02d}", "classeur_etc": "NIRSpec Target Acquisition",
        "cible": t["nom_catwise"], "ra_deg": "", "dec_deg": "",
        "configuration": "WATA, filtre CLEAR, NRSRAPID, SUB2048",
        "fente_filtre": "S1600A1", "type_source": "ponctuelle",
        "spectre_source": "SED ultrarouge (continu 3-5 um)",
        "densite_flux_uJy_444W": e["flux_444W_uJy"],
        "mag_AB_F444W": e["F444W_AB_estime"],
        "fond": "1,2 x zodiacal minimal", "trame": "NRSRAPID / SUB2048",
        "temps_total_demande": "sequence TA standard",
        "snr_attendu_modele": "a determiner (faisabilite)",
        "temps_budget_sur_source": "—",
        "observation_associee": "alternative au snapshot (a tester)",
        "notes": "precedent WISE 0855 (Luhman 2024, GTO 1230) ; nos cibles 2-3 mag plus faibles",
    })
# 4) époques NIRCam voie B (4 phasées par cible)
for _, t in epochsB.iterrows():
    for k in range(4):
        n += 1
        e = etc.loc[t["nom_catwise"]]
        rows.append({
            "n_calcul": f"{n:02d}", "classeur_etc": "NIRCam Imaging",
            "cible": t["nom_catwise"], "ra_deg": "", "dec_deg": "",
            "configuration": "F444W, trame complete, dither 4 pas",
            "fente_filtre": "F444W", "type_source": "ponctuelle",
            "spectre_source": "continu plat en F_nu",
            "densite_flux_uJy_444W": e["flux_444W_uJy"],
            "mag_AB_F444W": e["F444W_AB_estime"],
            "fond": "zodiacal minimal", "trame": "FULL",
            "temps_total_demande": "~2 x 30 s",
            "snr_attendu_modele": f"S/N ~ {e['SNR_img_2expositions_30s']:.0f} en 2 x 30 s",
            "temps_budget_sur_source": "~1 min",
            "observation_associee": f"voie B, epoque {k+1}/4 passee parallaxe ({t[f'epoque_{k+1}']})",
            "notes": f"sigma_pi attendu {t['sigma_pi_4ep_mas']:.1f} mas sur les 4 epoques",
        })

df = pd.DataFrame(rows)
df.to_csv(OUT, index=False, encoding="utf-8-sig")
print(f"feuille JDox : {len(df)} lignes -> {OUT}")
print(df["classeur_etc"].value_counts().to_string())
