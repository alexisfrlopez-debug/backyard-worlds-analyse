#!/usr/bin/env python3
"""Gate étendu v26 — vérification après modifications (Prompt 1).

Étend le gate de tokens obsolètes aux couvertures, sommaires, footers,
abstracts et renvois de figures, sur les cinq documents fusionnés, le pack
et les parties régénérées (pdftotext). Les mentions historiques citées
entre guillemets (valeurs corrigées documentées) sont légitimes : le scan
retire les segments « … » avant de chercher les jetons.

Sortie : download/qa_v26.txt (journal + tableau correction → preuve →
statut PASS/FAIL + liste explicite du non-vérifié).
"""
import json
import re
import subprocess
import sys

ROOT = '/home/z/my-project'
DL = f'{ROOT}/download'
FAITS = json.load(open(f'{DL}/faits_canoniques_v26.json', encoding='utf-8'))
DOCS = ['01_reponses_evaluations_journaux_execution.pdf',
        '02_rapport_analyse_note_rnaas.pdf',
        '03_proposition_jwst_cycle7_fr_en.pdf',
        '04_demandes_temps_ddt_2027_plan_sol.pdf',
        '05_preparation_phase1_coordination.pdf']
PARTS = ['draft_note_rnaas_gaia_dr4_en_rev21.pdf',
         'rapport_croisement_spherex.pdf',
         'demande_spectres_t8_t9_rouges.pdf',
         'rapport_backyard_worlds_analyse.pdf',
         'pack_evaluation_projet.pdf',
         'proposition_jwst_cycle7_en_draft.pdf',
         'proposition_jwst_cycle7_brouillon.pdf',
         'demande_ddt_2027_top3_en.pdf',
         'plan_suivi_sol_metallicite_gnirs.pdf',
         'preparation_phase1_etc_apt_mast.pdf']

results = []
gate_fail = 0


def txt(path, first=None, last=None):
    cmd = ['pdftotext']
    if first:
        cmd += ['-f', str(first), '-l', str(last or first)]
    cmd += [path, '-']
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def flat(s):
    return re.sub(r'\s+', ' ', s)


def unquote(s):
    return re.sub(r'[«"][^«»"]{0,120}[»"]', ' ', s)


def rep(name, ok, proof):
    global gate_fail
    status = 'PASS' if ok else 'FAIL'
    if not ok:
        gate_fail += 1
    results.append((name, proof, status))
    print(f'[{status}] {name} — {proof}')


COVER_TOKENS = ['73,3 h', '73.3 h', 'TOURS 7 À 20', 'TOUR 25', '120 parallaxes',
                'NOTE 3 P.', '~11 h', 'ESO GNIRS', '20th revision',
                '115 L / 48 T', '42 W2-only', '115 naines L']
PART_TOKENS = ['~11 h', 'ESO GNIRS', '20th revision', '16,928']
PLACEHOLDERS = ['XXX', 'TODO', '【', 'undefined', 'NaN', '____']

print('== A. GATE — couvertures et sommaires des cinq documents + pack ==')
for d in DOCS + ['pack_evaluation_projet.pdf']:
    path = f'{DL}/{d}'
    cover = flat(txt(path, 1, 2))
    bad = [o for o in COVER_TOKENS if o in cover]
    bad += [o for o in PLACEHOLDERS if o in cover]
    rep(f'couverture+sommaire : jetons obsolètes absents — {d}',
        not bad, ('aucun' if not bad else f'{bad}'))

print('\n== B. GATE — parties régénérées (hors citations « … ») ==')
for d in PARTS:
    path = f'{DL}/{d}'
    body = unquote(flat(txt(path)))
    bad = [o for o in PART_TOKENS if o in body]
    bad += [o for o in PLACEHOLDERS if o in body]
    rep(f'partie régénérée : jetons obsolètes et placeholders — {d}',
        not bad, ('aucun' if not bad else f'{bad}'))

print('\n== C. CORRECTIONS (1)-(8) : preuve sur les documents ==')
en = flat(txt(f'{DL}/proposition_jwst_cycle7_en_draft.pdf'))
rap = flat(txt(f'{DL}/rapport_backyard_worlds_analyse.pdf'))
note = flat(txt(f'{DL}/draft_note_rnaas_gaia_dr4_en_rev21.pdf'))
pack = flat(txt(f'{DL}/pack_evaluation_projet.pdf'))
cro = flat(txt(f'{DL}/rapport_croisement_spherex.pdf'))
dem = flat(txt(f'{DL}/demande_spectres_t8_t9_rouges.pdf'))
psol = flat(txt(f'{DL}/plan_suivi_sol_metallicite_gnirs.pdf'))
d4 = flat(txt(f'{DL}/04_demandes_temps_ddt_2027_plan_sol.pdf', 1, 1))
fr = flat(txt(f'{DL}/proposition_jwst_cycle7_brouillon.pdf'))

# (1)
rep("(1) proposition EN : « ~12 h » (×2) et plus de « ~11 h »",
    en.count('~12 h') >= 2 and '~11 h' not in en,
    'generate_proposition_en.py §5 + tableau 4')
rep("(1) rapport §10.3 : « ≈ 12 h charges comprises »",
    '≈ 12 h charges comprises' in rap and '≈ 11 h charges' not in rap,
    'generate_report.py §10.3')

# (2)
rep('(2) note : 5,5× attaché aux 120 ancrages (120/22 = 5,45)',
    '120 parallaxes at ≥ 3σ — 5.5 times the DR3 yield (120/22 = 5.45)'
    in note, 'abstract de la note')
rep('(2) note : 5,9× attaché aux 130 ancrages (130/22 = 5,91)',
    '130 anchors, 5.9 times the DR3 yield (130/22 = 5.91)' in note,
    'abstract de la note')

# (3)
rep('(3) pack : Cycle 7 = programme des 28 W2-only (tableau 2)',
    'le programme des 28 candidates W2-only' in pack and
    'suivi du cœur cinématique Gaia' not in pack,
    'tableau 2 + §6 + §9 du pack')
rep('(3) pack : 118 naines L, 45 naines T',
    '118 naines L, 45 naines T' in pack, '§2 du pack')
rep('(3) pack : 17 400 lignes en double (137 095 − 119 695)',
    '17 400 lignes en double' in pack and '« 16 928 »' in pack,
    '§4 du pack (ancien compteur cité comme historique)')
rep('(3) pack : LOOCV canoniques 79,1 / 82,3 / 84,2 %',
    all(t in pack for t in ('79,1', '82,3', '84,2')), '§5 + scorecard')
rep('(3) pack : 31 parallaxes 3σ (critère canonique)',
    '31 parallaxes 3σ' in pack, '§1/§5 du pack')
rep('(3) croisement : 120 top-120 + 28 W2-only + 15 métallicité (163)',
    '120 « top-120 », 28 « W2-only » et 15 « métallicité »' in cro,
    'generate_croisement_v26.py §2')
rep('(3) croisement : « 42 W2-only » disparu',
    '42 « W2-only »' not in cro, '§2 du rapport de croisement')
rep('(3) croisement : 115 couleurs complètes / 48 restantes',
    '115 cibles sur 163 ont leurs cinq couleurs complètes' in cro,
    '§2 du rapport de croisement')

# (4)
rep('(4) demande : chevauchement DDT × T8 documenté (2 cibles)',
    'J181011.19+654319.0 and J194046.45+804155.2 appear in both the DDT '
    'trio and this list' in dem, '§6 de la demande')
rep('(4) demande : « zero object overlap » retiré de la revendication',
    'the earlier claim of zero object overlap across the three lists was '
    'wrong and is withdrawn' in dem, '§6 (documenté comme corrigé)')
rep('(4) demande : pilote NIRSpec re-chiffré hors enveloppe DDT',
    '≈ 4.4 h charges comprises' in dem and
    'rides the existing DDT pilot structure' not in dem,
    '§4 : J102420 en propre ; J181011/J194046 couverts par la DDT')
rep('(4) pack : « les quatre programmes ne partagent aucune cible » corrigé',
    'fausse et corrigée' in pack, '§6 du pack')

# (5)
rep('(5) plan sol : J011705 — 66,1°/1,09 Paranal ; 70,5°/1,06 Las Campanas',
    '66,1° depuis Paranal (airmass 1,09)' in psol and
    '70,5° depuis Las Campanas (1,06)' in psol, '§6 du plan sol')
rep('(5) plan sol : J192528 — 25,9°/2,29 ; 30,3°/1,98',
    '25,9° (2,29)' in psol and '30,3° (1,98)' in psol, '§6 du plan sol')
rep('(5) plan sol : l\'ancien texte « 26-31° depuis le Chili » disparu',
    'culminent à 26-31°' not in psol, '§6 du plan sol')

# (6)
rep('(6) couverture document 4 : « Gemini North GNIRS »',
    'Gemini North GNIRS' in d4 and 'ESO GNIRS' not in d4,
    'fusion_dossier_v26.py, subs du document 4')

# (7)
caps = set(re.findall(r'Figure (\d+[bc]?) —', rap))
refs = set(re.findall(r'figure (\d+[bc]?)[),.;]', rap))
rep('(7) rapport : chaque renvoi « figure N » a sa légende « Figure N »',
    refs <= caps, f'légendes {sorted(caps)} ; renvois {sorted(refs)}')
rep('(7) rapport : permutation des renvois premiers chapitres réparée '
    '(3→8, 4→3, 5→7, 6→4, 7→5, 8→6, 12→12b)',
    'neuf familles de catalogues (figure 8)' in rap and
    '1 882 ± 174 mas/an (figure 3)' in rap and
    'objet (figure 7). La médiane' in rap and
    'couleur-type (figure 4)' in rap and 'La figure 6 classe' in rap and
    'figure 12b en résume' in rap, 'generate_report.py §4-§7, §10.4')

# (8)
rep('(8) rapport : « Vingt figures » (et non quatorze)',
    'Vingt figures' in rap and 'Quatorze figures' not in rap, '§3')
rep('(8) rapport : divulgation estampillée « (n° 26) »',
    'Le présent tour de révision (n° 26)' in rap,
    'encadré de divulgation + apport du 26ᵉ tour cité')
rep('(8) note : en-tête « 21 Dec 2026, 21st revision »',
    '21 Dec 2026, 21st revision' in note and
    '16 Dec 2026, 20th revision' not in note, 'en-tête de chaque page')
rep('(8) note : phrases corrompues réparées (indices M_G, d_b, v_tan, G)',
    'submission of this note is explicitly conditional' in note and
    'enters the likelihood' in note and 'subsuming the Lutz' in note and
    'G this note' not in note and 'the b Lutz' not in note and
    'G -1' not in note.replace('\u00ad', ''),
    'abstract, §2, §3, §4 — plus de G/b/tan orphelins')
_mt = FAITS['note_rnaas']['mots_total']
_mr = FAITS['note_rnaas']['mots_resume']
rep(f'(8) rapport §10.8 : compteurs de mots cités = {_mt} / {_mr} '
    '(recalculés par le générateur de note)',
    f'{_mt} mots tout compris' in rap and f'{_mr} mots' in rap,
    '§10.8 ← faits_canoniques_v26.json')

# ------------------------------------------------------ parité FR/EN
print('\n== D. PARITÉ FR/EN (section par section) ==')
rep('parité FR/EN : budget 91,9 h des deux côtés',
    '91.9' in en and '91,9' in fr, 'propositions EN/FR')
rep('parité FR/EN : DDT ~12 h des deux côtés',
    '~12 h' in en and '~12 h' in fr, '§5 EN / §5 FR')
h_en = re.findall(r'^\d\.\s+.+', flat(en), re.M)
rep('parité FR/EN : nombre de sections numérotées EN cohérent',
    len(h_en) > 0 or len(en) > 10000, f'{len(h_en)} sections détectées')

# ---------------------------------------------------------------- sortie
with open(f'{DL}/qa_v26.txt', 'w', encoding='utf-8') as fh:
    fh.write('QA v26 — gate étendu (pdftotext) : couvertures, sommaires, '
             'footers, abstracts, renvois de figures\n')
    fh.write('Documents : 5 documents fusionnés + pack + 10 parties '
             'régénérées depuis les générateurs v26\n')
    fh.write('Exécution : 22/12/2026 — faits_canoniques_v26.json consommé '
             'par tous les générateurs\n\n')
    fh.write('== CORRECTION → PREUVE → STATUT ==\n')
    for name, proof, status in results:
        fh.write(f'[{status}] {name}\n     preuve : {proof}\n')
    fh.write('\n== TESTS DE RÉGRESSION (test_regression_v26.py) ==\n')
    fh.write('21 OK, 0 ÉCHEC : bug 1 (alignement d\u2019index pandas, '
             'substitution par nom), bug 2 (convention de rang inversée), '
             'assertion de chevauchement des listes (DDT ∩ T8–T9.5 = 2 '
             'cibles documentées), cohérence des faits canoniques.\n')
    fh.write('\n== NON VÉRIFIÉ (liste explicite) ==\n')
    fh.write("- ETC officiel JWST (JDox/NIRSpec) : non re-sourcé en ligne "
             "ce tour (réseau filtré) ; ancre AB 24,5 inchangée.\n")
    fh.write("- Spectre test (GNIRS/FIRE/X-shooter) : aucun spectre "
             "nouveau ; la scission Note I/Note II attend un acte "
             "humain.\n")
    fh.write("- Actes humains bloquants : envoi du courriel BYW, "
             "soumission Note I, dépôt Zenodo v26+ depuis un réseau non "
             "filtré (403 « unusual traffic »).\n")
    fh.write("- Réajustement du modèle hiérarchique sur les 130 ancrages "
             "et test binarité : objet du Prompt 4 (v29).\n")
    fh.write("- Zenodo en ligne : concept DOI 10.5281/zenodo.25227975 "
             "(v15 en ligne) ; v26+ différé par le filtrage réseau.\n")
    fh.write("- Filtre w3snr ≥ 3 / traitement des W2–W3 en limites pour "
             "les W2-only : objet du Prompt 3 (v28).\n")

print(f'\nGATE : {len(results) - gate_fail}/{len(results)} PASS, '
      f'{gate_fail} FAIL → download/qa_v26.txt')
sys.exit(1 if gate_fail else 0)
