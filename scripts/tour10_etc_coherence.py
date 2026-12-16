"""Tour 10 — Réparation du « contrôle de cohérence » ETC (suggestion n°2).

Le dossier de préparation affirmait : « S/N = 10 par élément vers AB 24-25 en
10 ks, conformes aux sensibilités publiées NIRSpec ». Or le modèle photonique
du projet (S/N ≈ 103 par élément à 47,2 µJy en 2 h) implique, par mise à
l'échelle S/N ∝ F·√t, S/N = 10 à AB 22,4 en 10 ks — un écart de ~2 mag avec
le repère publié. Ce script documente l'incohérence et produit les valeurs
corrigées pour le générateur.

Sortie : data/tour10_etc_coherence.json
"""
import json
import math

ROOT = '/home/z/my-project'
OUT = f'{ROOT}/data/tour10_etc_coherence.json'

# entrées du modèle interne (dossier de préparation, tableau 2)
F0_UJY = 47.2          # flux médian des candidates à 4,44 µm
SNR0 = 103.0          # S/N par élément en 2 h sur source à F0
T0_S = 2 * 3600       # 2 h
T_REF = 10_000        # 10 ks


def ab_from_ujy(f_ujy):
    """Magnitude AB d'un flux en µJy."""
    f_jy = f_ujy * 1e-6
    return -2.5 * math.log10(f_jy / 3631.0)


def ujy_from_ab(m):
    f_jy = 3631.0 * 10 ** (-m / 2.5)
    return f_jy * 1e6


# 1) flux donnant S/N = 10 en 10 ks d'après le modèle interne
snr10_flux = F0_UJY * (10.0 / SNR0) * math.sqrt(T_REF / T0_S)
ab_model_snr10 = ab_from_ujy(snr10_flux)

# 2) S/N du modèle à AB 24,5 et AB 24,0 en 10 ks
f245 = ujy_from_ab(24.5)
f240 = ujy_from_ab(24.0)
snr_at_245 = SNR0 * (f245 / F0_UJY) * math.sqrt(T_REF / T0_S)
snr_at_240 = SNR0 * (f240 / F0_UJY) * math.sqrt(T_REF / T0_S)

# 3) écart avec le repère publié (JDox : S/N = 10 en ~10 ks à AB ≈ 24)
ecart_mag = 24.0 - ab_model_snr10

# 4) temps pour S/N = 25 (vérification : ~7 min médian annoncé)
t25 = T0_S * (25.0 / SNR0) ** 2
# 5) S/N en 2 h à AB 22,4 (contrôle croisé)
snr_224_2h = SNR0  # par construction à AB ~22,43

res = {
    'modele_interne': {
        'S/N_2h_a_47uJy': SNR0,
        'flux_median_uJy': F0_UJY,
        'AB_median': round(ab_from_ujy(F0_UJY), 2),
        'temps_S/N25_min': round(t25 / 60, 1),
    },
    'implication_du_modele': {
        'flux_S/N10_10ks_uJy': round(snr10_flux, 3),
        'AB_S/N10_10ks': round(ab_model_snr10, 2),
        'S/N_a_AB24.5_10ks': round(snr_at_245, 2),
        'S/N_a_AB24.0_10ks': round(snr_at_240, 2),
    },
    'repere_publie_jdox': {'AB_pour_S/N10_10ks': '≈ 24-24,5', 'origine': 'JDox NIRSpec sensibilité'},
    'ecart_mag': round(ecart_mag, 2),
    'lecture': (
        "Le modèle interne est ~2 mag plus conservateur que le repère JDox "
        "(S/N = 10 à AB 22,4 en 10 ks contre AB ≈ 24 publié ; à AB 24,5 il "
        "donne S/N ≈ 1,5). L'ancienne phrase « conforme aux sensibilités "
        "publiées » est retirée : les S/N du tableau sont des estimations "
        "prudentes (planchers), pas des mesures ; l'ETC officiel du STScI "
        "tranchera à l'ouverture de l'appel. Le budget (2 h sur source par "
        "spectre) est construit sur le modèle conservateur : il ne peut "
        "qu'être validé ou amélioré par l'ETC officiel."
    ),
}

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
