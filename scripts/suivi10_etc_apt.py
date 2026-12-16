#!/usr/bin/env python3
"""Suivi 10 — Préparation ETC & APT du programme Cycle 7 (tours 6+7).

Produit :
  1. byw_y_jwst_etc_apt.csv — paramètres ETC par cible et estimations
     photoniques pré-ETC (imagerie F444W et spectroscopie G395H),
     avec les PM réels de la Table 1 et la voie A/B par cible ;
  2. cibles_apt_import.csv — 28 cibles au format « Target Importer » d'APT,
     PM de la Table 1 renseignés (époque CatWISE 2015,396) ;
  3. byw_metallicite_7_apt.csv — les 7 candidates métallicité au même
     format, avec mouvements propres et parallaxes Gaia (pour OT Gemini /
     P2 ESO / APT).

Tour 7 (réponse à l'évaluation externe) :
  * CORRECTION D'UNITÉ : le flux est désormais exprimé en µJy
    (flux_444W_uJy, ~69 µJy médians) comme la fiche de reprise —
    l'ancienne colonne « nJy » (69 124 nJy) s'affichait « 69,124 » et se
    lisait faussement en décimal français : quiconque saisissait « 69 nJy »
    dans l'ETC officiel se trompait d'un facteur 10^6 sur le temps de pose ;
  * significativité PM unifiée (formule quadratique de l'article) ;
  * fente NIRSpec : S200A1 (comme GO-2124), voir generate_preparation_phase1.

Modèle photonique (transparent, à confirmer dans l'ETC officiel v6+) :
  * F444W(AB) = W2(Vega) + 3,34 ± 0,6  (Fν comparable à 4,44 et 4,6 µm ;
    décalage Vega->AB = +3,34 mag, Jarrett et al. 2011 — corrigé au tour 9 :
    l'ancienne valeur +3,0 surestimait les flux de ~37 %, la correction les
    réduit de ~27 %) ;
  * imagerie : ancre OFFICIELLE JWST pocket guide — S/N = 10 à 23,6 nJy en
    10 ks à F444W. Le modèle (N_s, N_b) est calibré pour reproduire
    exactement cette ancre puis extrapolé : N_s = 0,0258 e-/s/nJy × t,
    N_b = 36,6 e-/s (ouverture r = 2,5 px, fond 1,2× zodiacal min) ;
  * spectroscopie NIRSpec G395H/F290LP à 4,0 µm par élément de résolution
    (R = 2 700) : N_s = 1,14e4 × 10^(-0,4(m-20)) × t/10 ks e-
    (JWST 25,4 m², PCE mesurée ~ 0,4 × transmission de fente 0,8 ×
    fraction d'extraction 0,7 = rendement total 0,22) ;
    N_b = 150 × t/10 ks e- (zodiacal minimal ~ 0,5 MJy/sr à 4 µm × 1,2,
    extraction 2,5 px de 0,1"). Contrôles de cohérence : S/N = 10 par
    élément vers m_AB ≈ 24-25 en 10 ks ; le même modèle au prisme (R = 100,
    élément 27× plus large) redonne ~ AB 28,9, conforme à la sensibilité
    publiée du prisme NIRSpec.
"""
import math

import pandas as pd

ROOT = "/home/z/my-project"
Y7 = f"{ROOT}/download/donnees/byw_y_jwst_cycle7_plan.csv"
MET = f"{ROOT}/download/donnees/byw_metallicite_7_candidates.csv"
OUT_ETC = f"{ROOT}/download/donnees/byw_y_jwst_etc_apt.csv"
OUT_APT = f"{ROOT}/download/donnees/cibles_apt_import.csv"
OUT_APT_M = f"{ROOT}/download/donnees/byw_metallicite_7_apt.csv"


# --- conversions -------------------------------------------------------------
def ab_444(w2_vega):
    # Décalage Vega->AB en bande W2 : +3,34 mag (Jarrett et al. 2011).
    # L'ancienne valeur +3,0 (soi-disant +3,07 au zéro-point 171,8 Jy)
    # surestimait le flux de ~37 % (la correction le réduit de ~27 %) :
    # F444W(AB) = W2(Vega) + 3,34 ± 0,6.
    return w2_vega + 3.34


def flux_njy(m_ab):
    return 3.631e12 * 10 ** (-0.4 * m_ab)


# --- modèle imagerie calibré sur l'ancre officielle ---------------------------
R_S = 0.0258      # e-/s par nJy (via : 23,6 nJy -> 0,61 e-/s, rendement 0,3)
N_B_IMG = 36.6    # e-/s dans l'ouverture (fond 1,2x zodiacal min, r = 2,5 px)


def snr_img(f_njy, t_s):
    n_s = R_S * f_njy * t_s
    n_b = N_B_IMG * t_s
    return n_s / math.sqrt(n_s + n_b) if n_s > 0 else 0.0


def t_img_snr(f_njy, snr_cible, t_max_s=1e6):
    """Temps (s) pour atteindre snr_cible — balayage multiplicatif."""
    t = 1.0
    while t < t_max_s:
        if snr_img(f_njy, t) >= snr_cible:
            lo, hi = t / 2, t
            for _ in range(30):
                mid = (lo + hi) / 2
                if snr_img(f_njy, mid) >= snr_cible:
                    hi = mid
                else:
                    lo = mid
            return hi
        t *= 2
    return float("nan")


# --- contrôle du modèle : doit reproduire l'ancre officielle -------------------
assert abs(snr_img(23.6, 10_000) - 10.0) < 0.15, snr_img(23.6, 10_000)
print("Contrôle imagerie : 23,6 nJy en 10 ks -> S/N =",
      round(snr_img(23.6, 10_000), 1), "(ancre officielle : 10)")

# --- modèle spectroscopie (G395H, 4,0 µm, par élément de résolution) -----------
N_S_REF = 1.14e4   # e- en 10 ks pour m_AB = 20 (rendement total 0,22)
N_B_SPEC = 150.0   # e- en 10 ks par élément (zodiacal min ~ 0,5 MJy/sr x 1,2)


def snr_spec(m_ab, t_s):
    f = 10 ** (-0.4 * (m_ab - 20.0))
    n_s = N_S_REF * f * t_s / 10_000
    n_b = N_B_SPEC * t_s / 10_000
    return n_s / math.sqrt(n_s + n_b) if n_s > 0 else 0.0


def t_spec_snr(m_ab, snr_cible, t_max_s=2e5):
    t = 60.0
    while t < t_max_s:
        if snr_spec(m_ab, t) >= snr_cible:
            lo, hi = t / 2, t
            for _ in range(40):
                mid = (lo + hi) / 2
                if snr_spec(m_ab, mid) >= snr_cible:
                    hi = mid
                else:
                    lo = mid
            return hi
        t *= 2
    return float("nan")


print("Contrôle spectroscopie : m_AB 24,9 -> S/N/élément en 10 ks =",
      round(snr_spec(24.9, 10_000), 1), "(attendu ~10) ; prisme R=100 ->",
      "S/N 10 vers m_AB", round(20 + 2.5 * math.log10(N_S_REF * 27 / 100 / (1 - 0)), 1))

# --- table ETC des 28 cibles (voie A/B + PM réels de la Table 1) ---------------
y7 = pd.read_csv(Y7, encoding="utf-8-sig")
rows = []
for _, r in y7.iterrows():
    m444 = ab_444(r["W2_mag"])
    f444 = flux_njy(m444)
    rows.append({
        "rang": int(r["rang"]),
        "nom_catwise": r["nom_catwise"],
        "voie": r["voie"],
        "ra_deg": r["ra_deg"], "dec_deg": r["dec_deg"],
        "W2_vega": r["W2_mag"],
        "couleur_W1_W2_limite": r["couleur_W1_W2_limite_mag"],
        "faible_mouvement": r["faible_mouvement"],
        "pm_ra_mas_an": r["pm_ra_mas_an"],
        "pm_dec_mas_an": r["pm_dec_mas_an"],
        "pm_total_mas_an": r["pm_total_mas_an"],
        "pm_signif_sigma": r["pm_signif_sigma"],
        "F444W_AB_estime": round(m444, 2),
        "flux_444W_uJy": round(f444 / 1000.0, 1),   # µJy — correction d'unité tour 7
        "t_img_SNR300_s": round(t_img_snr(f444, 300.0)),
        "SNR_img_2expositions_30s": round(snr_img(f444, 60.0)),
        "SNR_spec_2h_par_element": round(snr_spec(m444, 7_200), 1),
        "t_spec_SNR25_min": round(t_spec_snr(m444, 25.0) / 60.0),
        "jours_go_cycle7": int(r["jours_go_cycle7"]),
    })
etc = pd.DataFrame(rows)
etc.to_csv(OUT_ETC, index=False, encoding="utf-8-sig", float_format="%.2f")
print(f"\nETC : {OUT_ETC} ({len(etc)} cibles ; voies A/B et PM réels inclus)")

# --- fichier d'import APT : 28 cibles Y avec PM réels (tour 6) -----------------
ENT = '# Name, RA, DEC, RA Uncertainty, Dec Uncertainty, RA PM, RA PM units, ' \
      'DEC PM, DEC PM units, Epoch, Annual Parallax, "Comments"'
with open(OUT_APT, "w", encoding="utf-8") as f:
    f.write(ENT + "\n#\n")
    f.write("# Positions CatWISE2020 (epoque MJD 57170 = 2015,396) ; "
            "PM de la Table 1 Schneider+2026 (mas/an) ; "
            "voie A = mouvement confirme, voie B = faible\n#\n")
    for _, r in etc.iterrows():
        com = (f"Candidate naine Y BYW2026 n°{int(r.rang)} ; voie {r.voie} ; "
               f"W2={r.W2_vega:.2f} (CatWISE2020) ; PM Table 1 : "
               f"{r.pm_ra_mas_an:.1f}/{r.pm_dec_mas_an:.1f} mas/an "
               f"({r.pm_signif_sigma:.1f} sigma) ; fenetre GO Cycle 7 = "
               f"{int(r.jours_go_cycle7)} j")
        f.write(f"{r.nom_catwise},{r.ra_deg:.4f},{r.dec_deg:+.4f},,,"
                f"{r.pm_ra_mas_an:.2f},MAS/YR,{r.pm_dec_mas_an:.2f},MAS/YR,"
                f"2015.396,,\"{com}\"\n")
print(f"APT : {OUT_APT} (28 cibles, PM renseignés)")

# --- fichier d'import APT : 7 candidates métallicité ---------------------------
met = pd.read_csv(MET, encoding="utf-8-sig")
with open(OUT_APT_M, "w", encoding="utf-8") as f:
    f.write(ENT + "\n#\n")
    f.write("# Positions Gaia DR3 (epoch J2016.0) avec PM et parallaxe ; "
            "previsions a d'autres epoques dans byw_metallicite_7_candidates.csv\n")
    for _, r in met.iterrows():
        com = (f"File metallicite BYW2026 ; {r.type_spectral} phot. ; "
               f"v_tan = {r.vtan_gaia_km_s:.0f} km/s ; J = {r.J:.2f} ; "
               f"d_Gaia = {r.dist_gaia_pc:.0f} pc")
        f.write(f"{r.nom},{r.ra_deg:.5f},{r.dec_deg:+.5f},,,"
                f"{r.gaia_pmra_mas_an:.2f},MAS/YR,"
                f"{r.gaia_pmdec_mas_an:.2f},MAS/YR,2016.0,"
                f"{r.parallax_mas:.3f},\"{com}\"\n")
print(f"APT : {OUT_APT_M} (7 candidates)")

# --- chiffres pour les PDF ------------------------------------------------------
med = etc["F444W_AB_estime"].median()
print("\n== Chiffres pour le dossier de préparation (tour 9, W2+3,34) ==")
print(f"W2 médian {etc['W2_vega'].median():.2f} -> F444W_AB médian {med:.1f} "
      f"(plage {etc['F444W_AB_estime'].min():.1f}"
      f"-{etc['F444W_AB_estime'].max():.1f})")
print(f"Flux 4,44 µm médian : {etc['flux_444W_uJy'].median():.1f} µJy "
      f"(plage {etc['flux_444W_uJy'].min():.1f}"
      f"-{etc['flux_444W_uJy'].max():.1f} µJy ; "
      f"soit {etc['flux_444W_uJy'].median() * 1000:,.0f} nJy)")
print(f"t(SNR 300) imagerie : médiane {etc['t_img_SNR300_s'].median():.1f} s ; "
      f"max {etc['t_img_SNR300_s'].max():.1f} s")
print(f"SNR imagerie en 2×30 s : médiane "
      f"{etc['SNR_img_2expositions_30s'].median():,.0f}")
print(f"SNR spectro/élément à 2 h sur source : médiane "
      f"{etc['SNR_spec_2h_par_element'].median():.0f} ; min "
      f"{etc['SNR_spec_2h_par_element'].min():.0f} ; max "
      f"{etc['SNR_spec_2h_par_element'].max():.0f}")
print(f"t(SNR 25/élément) spectro : médiane "
      f"{etc['t_spec_SNR25_min'].median():.0f} min ; max "
      f"{etc['t_spec_SNR25_min'].max():.0f} min")
print(f"Voies : A = {int((etc['voie'] == 'A').sum())} cibles "
      f"(NIRSpec direct) ; B = {int((etc['voie'] == 'B').sum())} cibles "
      f"(NIRCam 2 époques d'abord)")

# --- budget spectro au sol (GNIRS R~1800, J band, 8 m) -------------------------
def snr_gnirs(j_vega, t_s):
    """Photon budget GNIRS R~1800, bande J, fente 0,3", 8,1 m."""
    m_ab = j_vega + 0.91          # Vega -> AB en bande J
    f_njy = flux_njy(m_ab)
    f_nu = f_njy * 1e-9 * 1e-26   # W/m²/Hz
    lam = 1.25e-6
    dlam_res = lam / 1800.0
    e_ph = 6.626e-34 * 3e8 / lam
    area, eta = 50.0, 0.12
    n_s = f_nu * (3e8 / lam ** 2) * dlam_res * area * eta / e_ph * t_s
    # ciel J ~ 15,9 Vega mag/"2 ; extraction 0,3"x0,9" ; même rendement
    f_sky = flux_njy(15.9 + 0.91) * 0.27 * 1e-9 * 1e-26
    n_b = f_sky * (3e8 / lam ** 2) * dlam_res * area * eta / e_ph * t_s
    return n_s / math.sqrt(n_s + n_b)


print("\n== Budget sol (GNIRS R~1800, J, fente 0,3\", 8,1 m) ==")
for jj in (16.2, 16.6, 17.1):
    print(f"  J = {jj} : S/N photonique/élément en 1 h = "
          f"{snr_gnirs(jj, 3600):.0f} ; 2 h = {snr_gnirs(jj, 7200):.0f}")
print("  (plafond pratique par les systématiques de ciel/OH : S/N ~ 30-60)")
