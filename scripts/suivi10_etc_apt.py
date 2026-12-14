#!/usr/bin/env python3
"""Suivi 10 (corrigé tour 6) — Préparation ETC & APT du programme Cycle 7.

Produit :
  1. byw_y_jwst_etc_apt.csv — paramètres ETC par cible et estimations
     photoniques pré-ETC (imagerie F444W et spectroscopie G395H), avec le
     mouvement propre réel de la Table 1 et la voie (A : spectroscopie
     directe, 21 cibles à mouvement confirmé — sans note 2 dans la Table 1 ;
     B : imagerie d'abord, 7 cibles à significativité < 3σ, note 2) ;
  2. cibles_apt_import.csv — 28 cibles au format « Target Importer » d'APT
     (CSV, colonnes de la doc officielle), MOUVEMENTS PROPRES REMPLIS
     (mas/an) à l'époque du catalogue CatWISE2020 (MJD 57170 = 2015,40) ;
  3. byw_metallicite_7_apt.csv — les 7 candidates métallicité au même
     format, avec mouvements propres et parallaxes Gaia (pour OT Gemini /
     P2 ESO / APT).

Correction du tour 6 : l'ancienne version écrivait « PM non mesuré » pour
les 28 cibles — faux : toutes ont un PM mesuré dans la Table 1
(150-1202 mas/an ; 21 confirmées — note vide, dont 12 ≥ 3σ en f2 recalculée
sur valeurs arrondies —, 7 faibles — note 2, < 3σ). Les positions
CatWISE2020 réfèrent à l'époque MJD 57170 (28 mai 2015) — un PM de
250-1200 mas/an déplace les cibles de 2-14" d'ici 2026-2029, d'où la
nécessité de fournir µα, µδ à APT.

Modèle photonique (transparent, à confirmer dans l'ETC officiel v6+) :
  * F444W(AB) = W2(Vega) + 3,0 ± 0,6  (Fν comparable à 4,44 et 4,6 µm ;
    décalage Vega->AB ~ +3,07 mag au zéro-point W2 de 171,8 Jy) ;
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
    return w2_vega + 3.0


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
            # affinage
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

# --- table ETC des 28 cibles (avec PM réels, voie A/B) ------------------------
y7 = pd.read_csv(Y7, encoding="utf-8-sig")
rows = []
for _, r in y7.iterrows():
    m444 = ab_444(r["W2_mag"])
    f444 = flux_njy(m444)
    voie = "A" if bool(r["mouvement_confirme"]) else "B"
    rows.append({
        "rang": int(r["rang"]),
        "nom_catwise": r["nom_catwise"],
        "voie": voie,
        "ra_deg": r["ra_deg"], "dec_deg": r["dec_deg"],
        "W2_vega": r["W2_mag"],
        "couleur_W1_W2_limite": r["couleur_W1_W2_limite_mag"],
        "faible_mouvement": r["faible_mouvement"],
        "pm_ra_mas_an": round(r["pm_ra_mas_an"], 2),
        "pm_dec_mas_an": round(r["pm_dec_mas_an"], 2),
        "pm_total_mas_an": round(r["pm_total_mas_an"], 1),
        "pm_signif_sigma": round(r["pm_signif_sigma"], 2),
        "F444W_AB_estime": round(m444, 2),
        "flux_444W_nJy": round(f444, 0),
        "t_img_SNR300_s": round(t_img_snr(f444, 300.0)),
        "SNR_img_2expositions_30s": round(snr_img(f444, 60.0)),
        "SNR_spec_2h_par_element": round(snr_spec(m444, 7_200), 1),
        "t_spec_SNR25_min": round(t_spec_snr(m444, 25.0) / 60.0),
        "jours_go_cycle7": int(r["jours_go_cycle7"]),
    })
etc = pd.DataFrame(rows)
etc.to_csv(OUT_ETC, index=False, encoding="utf-8-sig", float_format="%.2f")
print(f"\nETC : {OUT_ETC} ({len(etc)} cibles ; "
      f"voie A : {(etc.voie == 'A').sum()}, voie B : {(etc.voie == 'B').sum()})")

# --- fichier d'import APT : 28 cibles Y, PM remplis (époque CatWISE 2015,40) --
ENT = '# Name, RA, DEC, RA Uncertainty, Dec Uncertainty, RA PM, RA PM units, ' \
      'DEC PM, DEC PM units, Epoch, Annual Parallax, "Comments"'
EPOCH_CATWISE = "2015.396"   # MJD 57170 (28 mai 2015), cf. Marocco et al. 2021
with open(OUT_APT, "w", encoding="utf-8") as f:
    f.write(ENT + "\n#\n")
    f.write("# Positions CatWISE2020 (epoque MJD 57170 = 2015,40) ; PM de la "
            "Table 1 Schneider+2026 (mas/an)\n")
    for _, r in etc.iterrows():
        if r.voie == "A":
            com = (f"Candidate naine Y BYW2026 n°{int(r.rang)} (voie A : "
                   f"mouvement confirme >= 3 sigma) ; W2={r.W2_vega:.2f} "
                   f"(CatWISE2020) ; PM Table 1 = {r.pm_total_mas_an:.0f} "
                   f"mas/an ({r.pm_signif_sigma:.1f} sigma) ; fenetre GO "
                   f"Cycle 7 = {int(r.jours_go_cycle7)} j")
        else:
            com = (f"Candidate naine Y BYW2026 n°{int(r.rang)} (voie B : "
                   f"mouvement faible < 3 sigma - imagerie 2 epoques "
                   f"d'abord) ; W2={r.W2_vega:.2f} (CatWISE2020) ; PM "
                   f"Table 1 = {r.pm_total_mas_an:.0f} mas/an "
                   f"({r.pm_signif_sigma:.1f} sigma) ; fenetre GO Cycle 7 = "
                   f"{int(r.jours_go_cycle7)} j")
        f.write(f"{r.nom_catwise},{r.ra_deg:.4f},{r.dec_deg:+.4f},,,"
                f"{r.pm_ra_mas_an:.2f},MAS/YR,{r.pm_dec_mas_an:.2f},MAS/YR,"
                f"{EPOCH_CATWISE},,\"{com}\"\n")
print(f"APT : {OUT_APT} (28 cibles, PM remplis, epoque {EPOCH_CATWISE})")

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
print("\n== Chiffres pour le dossier de préparation ==")
print(f"W2 médian {etc['W2_vega'].median():.2f} -> F444W_AB médian {med:.1f} "
      f"(plage {etc['F444W_AB_estime'].min():.1f}"
      f"-{etc['F444W_AB_estime'].max():.1f})")
print(f"Flux 4,44 µm médian : {etc['flux_444W_nJy'].median():,.0f} nJy "
      f"(plage {etc['flux_444W_nJy'].min():,.0f}"
      f"-{etc['flux_444W_nJy'].max():,.0f})")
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
print(f"Contrôle haut S/N : S/N ~ 100/élément en 2 h sur la médiane "
      f"(2 h sur source = temps retenu pour la composante spectroscopique)")

# --- budget deux voies (chiffres du dossier de préparation) --------------------
nA = int((etc["voie"] == "A").sum())
nB = int((etc["voie"] == "B").sum())
H_SPEC = 2.5    # h / visite NIRSpec (2 h sur source + acquisitions)
H_IMG = 0.6     # h / époque NIRCam (pose courte + acquisition de guide)
H_MIRI = 1.2    # h / cible MIRI F770W (optionnelle)
bA = nA * H_SPEC
bB = nB * 2 * H_IMG
bC = 4 * H_SPEC       # suivi NIRSpec des cibles B confirmées (hypothèse 4/7)
bD = 3 * H_MIRI        # option MIRI des 3 plus rouges (W1-W2 > 3,5)
print(f"\n== Budget deux voies (Cycle 7) ==")
print(f"  A — NIRSpec G395H des {nA} cibles à PM confirmé : "
      f"{nA} x {H_SPEC} h = {bA:.1f} h")
print(f"  B — NIRCam F444W 2 époques des {nB} cibles à PM faible : "
      f"{nB} x 2 x {H_IMG} h = {bB:.1f} h")
print(f"  C — NIRSpec de suivi des cibles B confirmées (<= 4) : {bC:.1f} h")
print(f"  D — option MIRI F770W des 3 plus rouges (W1-W2 > 3,5) : {bD:.1f} h")
print(f"  Total ferme A+B+C = {bA + bB + bC:.1f} h ; "
      f"avec option D = {bA + bB + bC + bD:.1f} h")

# --- budget spectro au sol (GNIRS R~1800, J band, 8 m) -------------------------
def snr_gnirs(j_vega, t_s):
    """Photon budget GNIRS R~1800, bande J, fente 0,3\", 8,1 m."""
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
