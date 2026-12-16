#!/usr/bin/env python3
"""Patch complet de generate_proposition_en.py (tour 6 : deux voies)."""
P = '/home/z/my-project/scripts/generate_proposition_en.py'
src = open(P, encoding='utf-8').read()

def replace_between(src, start_anchor, end_anchor, new, keep_start=True):
    i = src.index(start_anchor)
    j = src.index(end_anchor, i + len(start_anchor))
    return src[:i] + (start_anchor if keep_start else '') + new + src[j:]

# ---------- bloc données ----------
src = replace_between(
    src,
    "n_mvt = int((jw['faible_mouvement'].astype(str).str.strip().str.lower()\n             == 'oui').sum())",
    "# ---------------------------------------------------------------- story",
    """n_conf = int(jw['mouvement_confirme'].sum())
n_faible = len(jw) - n_conf
assert (n_conf, n_faible) == (21, 7), (n_conf, n_faible)
H_SPEC, H_IMG, H_MIRI = 2.5, 0.6, 1.2
bA = n_conf * H_SPEC
bB = n_faible * 2 * H_IMG
bC = 4 * H_SPEC
bD = 3 * H_MIRI
print(f"Cycle 7: {len(jw)} candidates; windows {tot_min}-{tot_max} d "
      f"(median {tot_med:.0f}); motion-confirmed: {n_conf}, low-significance: "
      f"{n_faible}; budget A+B+C = {bA + bB + bC:.1f} h (+D {bD:.1f} h)")

""", keep_start=False)

# ---------- KPI ----------
src = replace_between(
    src, "kpi_row(story, [", "])\npara(story,",
    """kpi_row(story, [
    ('28', 'new Y dwarf candidates (W2-only band)'),
    ('21 / 7', 'motion-confirmed >= 3-sigma / low < 3-sigma'),
    ('~71 h', 'requested time (pre-ETC estimate)'),
    ('<= 75 h', 'with the MIRI option on the reddest three'),
""", keep_start=False)

# ---------- fiche synthétique : instruments/cibles/temps ----------
src = replace_between(
    src, "    ['Instruments',", "    ['Execution window',",
    """    ['Instruments',
     "NIRSpec — G395H/F290LP, R = 2,700, fixed slit S1600A1 (2.87–5.14 µm) "
     "· NIRCam — F444W imaging, two epochs · MIRI F770W option"],
    ['Targets', "28 new Y dwarf candidates, detected only in the W2 band "
                "(CatWISE2020): 21 motion-confirmed (>= 3-sigma, track A) and "
                "7 low-significance (< 3-sigma, track B)"],
    ['Requested time',
     "~71 h: A ~ 52.5 h (21 NIRSpec spectra) + B ~ 8.4 h (7 × 2 NIRCam "
     "epochs) + C ~ 10 h (NIRSpec follow-up of confirmed track-B targets); "
     "option D ~ 3.6 h (MIRI on the reddest three) — estimates to be "
     "confirmed with the ETC and APT"],
""", keep_start=False)

# ---------- §1 ----------
src = replace_between(
    src, 'chapter(story, \'1. Scientific summary\')\npara(story,',
    '\n# ---------------------------------------------------------------- 2',
    """
     "The discovery catalog published in 2026 by the Backyard Worlds: Planet 9 "
     "citizen science project contains 3,006 motion-confirmed L and T dwarf "
     "candidates, but also 28 sources detected only in the W2 band of "
     "WISE/CatWISE2020 (4.6 µm), with W1−W2 colors too red for field objects — "
     "potential Y dwarfs, the coldest substellar objects known. None of these "
     "28 sources is cataloged anywhere: cross-matches against the reference "
     "UltraCoolSheet and 8-arcsecond SIMBAD cones over 48 key targets return "
     "zero known objects. Cross-checked against Table 1 of the catalog, all 28 "
     "sources turn out to carry a measured proper motion (150 to 1,202 "
     "mas/yr): 21 reach confirmation at >= 3-sigma — a significance that "
     "rules out quasars and red galaxies, which are extragalactic and "
     "therefore motionless — while 7 remain of low significance (< 3-sigma). "
     "We request ~71 hours in Cycle 7 to (i) observe the 21 motion-confirmed "
     "candidates directly with NIRSpec G395H/F290LP — spectral type, effective "
     "temperature, place in the Y dwarf sequence —, (ii) acquire two epochs of "
     "NIRCam F444W imaging on the 7 low-significance candidates, measuring "
     "proper motion and parallax while weeding out any residual contamination, "
     "and (iii) spectroscopically follow up those of them that imaging "
     "confirms. If even a fraction of the candidates are confirmed, the census "
     "of confirmed Y dwarfs — a few dozen objects today — would grow "
     "significantly, with homogeneous spectra directly comparable to the "
     "existing JWST sequences.")
""", keep_start=False)

# ---------- §2 : dernier paragraphe ----------
src = replace_between(
    src, '     "contribution is twofold: a completely new sample',
    '\n# ---------------------------------------------------------------- 3',
    """     "contribution is twofold: a completely new sample — citizen scientists "
     "looked where the automatic pipelines did not — and a two-track strategy "
     "grounded in the proper motions already measured in the source Table 1: "
     "the >= 3-sigma significance of 21 candidates rules out extragalactic "
     "contamination at once and opens the way to direct spectroscopy, while "
     "the other 7 keep the astrometric prerequisite — two NIRCam epochs that "
     "measure proper motion and parallax, a precision out of reach from the "
     "ground for W2 ≈ 16–17 sources. The Gaia cross-match in the analysis "
     "report also recalls that photometric distances drift beyond 120 pc "
     "(median ratio 0.44): for track-B candidates, two-epoch imaging provides "
     "the parallax that will fix absolute magnitude and temperature.")""",
    keep_start=True)

# ---------- §3 objectifs ----------
src = replace_between(
    src, "bullets(story, [",
    '])\n\n# ---------------------------------------------------------------- 4',
    """bullets(story, [
    "<b>O1 — Reject contaminants.</b> Separate genuine Y dwarf candidates from "
    "imitators: the 21 motion-confirmed candidates (>= 3-sigma) are already "
    "immune to the extragalactic risk; for the 7 low-significance ones "
    "(< 3-sigma), two NIRCam F444W epochs measure proper motion and parallax "
    "before any spectroscopy.",
    "<b>O2 — Type and characterize.</b> Establish with NIRSpec G395H/F290LP "
    "(R = 2,700; 2.87–5.14 µm) the spectral type of each candidate — "
    "H<sub>2</sub>O, CH<sub>4</sub>, CO bands — and constrain its effective "
    "temperature, targeting a signal-to-noise ratio of about 100 per "
    "resolution element.",
    "<b>O3 — Anchor the sequence.</b> Place each confirmed dwarf in an "
    "absolute-magnitude/color diagram, using the NIRCam parallaxes measured "
    "for the confirmed track-B candidates, and extend the existing HST and "
    "JWST sequences with entirely new objects.",
""", keep_start=False)

# ---------- §4 ----------
src = replace_between(
    src, "para(story,\n     f\"The 28 candidates come",
    '\n# ---------------------------------------------------------------- 5',
    """
     f"The 28 candidates come exclusively from the Backyard Worlds 2026 "
     f"catalog (W2-only table); they are ranked by the corrected composite "
     f"score of the observing plan — confirmed motion (0.35) + W1−W2 color "
     f"(0.35) + W2 brightness (0.30). All of them appear in Table 1 with a "
     f"measured proper motion (150 to 1,202 mas/yr): {n_conf} — including the "
     f"2nd fastest source of the catalog, CWISE J205435.40+582143.6 (1,202 "
     f"mas/yr at 12.6-sigma) — are motion-confirmed (>= 3-sigma, track A) and "
     f"{n_faible} are of low significance (< 3-sigma, track B): for those "
     f"latter only, two-epoch imaging precedes any spectroscopy. None is known "
     f"to the UltraCoolSheet or SIMBAD (8-arcsecond cones), and the MAST "
     f"screen — re-run in December 2026 accounting for the measured proper "
     f"motions, since CatWISE2020 positions date from May 2015 — finds no "
     f"pointed JWST or HST observation. Table 2 details the eight "
     f"highest-ranked candidates, all on track A; the complete list of 28, "
     f"with proper motions, significances and visibility windows, is provided "
     f"in <i>byw_y_jwst_cycle7_plan.csv</i>.")
c_rows = []
for _, r in jw.head(8).iterrows():
    prem = str(r['fenetres_go_cycle7']).split(' ; ')[0]
    prem = prem.split(' (')[0]
    col = str(r['couleur_W1_W2_limite_mag'])
    c_rows.append([
        str(int(r['rang'])),
        str(r['nom_catwise']),
        f"{r['W2_mag']:.2f}",
        col,
        f"{r['pm_total_mas_an']:.0f}",
        f"{r['pm_signif_sigma']:.1f}",
        'A' if bool(r['mouvement_confirme']) else 'B',
        f"{int(r['jours_go_cycle7'])} d",
        prem,
    ])
data_table(story,
           ['No.', 'CatWISE designation', 'W2', 'W1−W2', 'mu (mas/yr)',
            'sigma', 'Track', 'C7 days', 'First GO window'],
           c_rows, [0.05, 0.225, 0.085, 0.10, 0.10, 0.06, 0.06, 0.08, 0.24],
           caption="Eight highest-ranked candidates (all motion-confirmed — "
                   "track A) and their first visibility window within the "
                   "Cycle 7 GO period (solar elongation 85°–135°). Proper "
                   "motions and significances: Table 1 of Schneider et al. "
                   "2026.",
           aligns=['c', 'l', 'c', 'c', 'c', 'c', 'c', 'c', 'c'])
""", keep_start=False)

# ---------- §5 ----------
src = replace_between(
    src, "chapter(story, '5. Observation plan and time budget')\npara(story,",
    '\n# ---------------------------------------------------------------- 6',
    """
     "The program follows two parallel tracks, ordered by the significance of "
     "the proper motions already measured. <b>Track A — direct "
     "spectroscopy</b>: the 21 motion-confirmed candidates (>= 3-sigma, 224 "
     "to 1,202 mas/yr) each receive one NIRSpec G395H/F290LP spectrum in the "
     "S1600A1 fixed slit, the setting proven on the coldest Y dwarfs; two "
     "hours on source (a ~2.5 h visit including acquisitions) deliver a "
     "signal-to-noise ratio of about 100 per resolution element according to "
     "the calibrated photon model of the preparation dossier. <b>Track B — "
     "astrometry first</b>: the 7 low-significance candidates (< 3-sigma, 150 "
     "to 382 mas/yr) receive two NIRCam epochs in F444W, separated by at "
     "least 90 days — ideally 6 to 12 months — so that proper motion and "
     "parallax separate cleanly along the ecliptic; the exposure itself is "
     "short (W2 ≈ 16–17 sources yield a very high signal-to-noise ratio in "
     "minutes at 4.4 µm), the bulk of each visit being guide-star acquisition "
     "and pointing. <b>Track C — follow-up</b>: track-B candidates confirmed "
     "by imaging join the NIRSpec queue. All figures below are working "
     "estimates, to be consolidated with the Exposure Time Calculator and APT "
     "during preparation.")
data_table(story,
           ['Component', 'Configuration', 'Targets', 'Unit time', 'Total'],
           [
               ['A — Direct spectroscopy',
                'NIRSpec G395H/F290LP, S1600A1 slit', '21 (PM >= 3-sigma)',
                '~2.5 h (2 h on source)', '~52.5 h'],
               ['B — Astrometric imaging',
                'NIRCam F444W, 2 epochs >= 90 d apart', '7 (PM < 3-sigma)',
                '~0.6 h per epoch', '~8.4 h'],
               ['C — Spectroscopic follow-up',
                'NIRSpec G395H/F290LP of confirmed B targets', '<= 4 (assumed)',
                '~2.5 h', '~10 h'],
               ['D — MIRI option (reddest)',
                'MIRI F770W, W1−W2 > 3.5', '3 (option)',
                '~1.2 h', '~3.6 h'],
               ['<b>Total A+B+C</b>', '—', '28 + confirmed', '—',
                '<b>~71 h</b>'],
           ],
           [0.20, 0.30, 0.13, 0.20, 0.17],
           caption="Indicative time budget (pre-ETC), two tracks. The "
                   "follow-up working hypothesis — four confirmations out of "
                   "seven — will be adjusted after component B; unused time "
                   "is returned to the observatory, and the MIRI option (D) "
                   "would only run if the global budget allows (total <= "
                   "75 h).",
           aligns=['l', 'l', 'c', 'c', 'c'])
para(story,
     "Three structural safeguards. First, the track separation protects "
     "telescope time: the 21 motion-confirmed candidates carry no "
     "astrometric-failure risk — their motion is already measured — and no "
     "NIRSpec hour is committed on track B until imaging has rejected "
     "contaminants; a failed track-B target costs only two imaging visits "
     "(~1.2 h). Second, the components are schedulable across the year: "
     "visibility windows span the whole GO period, which smooths the load "
     "and leaves replanning margin if an epoch is missed. Third, for the "
     "three highest-ranked candidates — all motion-confirmed, including the "
     "second-fastest source of the catalog — a Director's Discretionary Time "
     "request (DDT, at most about fifteen hours) on the 2027 windows could "
     "get ahead of Cycle 7; the corresponding plan is included in the same "
     "spreadsheet.")
""", keep_start=False)

# ---------- §6 ligne DDT ----------
src = src.replace(
    "'2027 DDT (≤ ~15 h, any time) for the top-3 targets'",
    "'2027 DDT (≤ ~15 h, any time) for the top-3 targets (track A)'")

# ---------- §7 risques ----------
src = replace_between(
    src, "chapter(story, '7. Risks, duplication, and requirements')\nbullets(story, [",
    '])\n\n# ---------------------------------------------------------------- 8',
    """chapter(story, '7. Risks, duplication, and requirements')
bullets(story, [
    "<b>Contamination (track B only).</b> 7 of the 28 candidates have a "
    "low-significance proper motion (< 3-sigma): quasars or red galaxies can "
    "still mimic a W2-only source. Mitigation: two-epoch imaging precedes "
    "any spectroscopy for them alone; a non-confirmed candidate consumes "
    "only ~1.2 h. The 21 motion-confirmed candidates (>= 3-sigma) are immune "
    "to that risk — an extragalactic source is motionless.",
    "<b>Duplication — MAST screen re-run (December 2026, proper-motion "
    "aware).</b> The archive screen was run through the MAST CAOM cone-"
    "search API over the same 36 fields as before, but with cone radii "
    "enlarged from 18 to 20–35 arcseconds: CatWISE2020 positions date from "
    "MJD 57170 (May 2015) and the measured proper motions (150–1,202 "
    "mas/yr) displace the targets by 2 to 17 arcseconds by 2029 — the "
    "initial 18-arcsecond cones could have missed a pointed observation at "
    "the propagated position. The method was validated on GO-2124 (20 "
    "NIRSpec/MIRI observations recovered). Result: <b>zero JWST "
    "observation</b> toward any screened candidate; two program fields "
    "(CWISE J065229.89−595729.9 in the Galactic plane, and CWISE "
    "J181011.19+654319.0 near the ecliptic pole) exceeded the API response "
    "time and must be re-checked in the MAST portal during Phase II, as "
    "must one metallicity-queue field. The review of Cycle 6 approved "
    "programs (announced March 2027) and the official portal screen remain "
    "before submission.",
    "<b>Astrometry and ephemerides.</b> CatWISE2020 positions refer to "
    "epoch MJD 57170 (May 2015); proper motions of 150 to 1,202 mas/yr "
    "displace the targets by 2 to 17 arcseconds by 2029 — a stake for a "
    "0.2-arcsecond slit. The APT target-import files delivered in the "
    "preparation dossier carry the proper motions at the catalog epoch and "
    "APT will propagate the positions; the F444W centroids (resolution ≈ "
    "0.14 arcsec) of the NIRCam visits will serve as the absolute reference "
    "for track B.",
    "<b>Scheduling.</b> Track B requires two epochs per target in "
    "compatible windows (or one long window); every open configuration of "
    "the GO year allows it. A missed epoch rolls over to the next window "
    "without major scientific loss.",
""", keep_start=False)

# ---------- §8 note IA ----------
anchor = 'it a direct example of the scientific value of participatory surveys.")'
assert anchor in src
src = src.replace(anchor, anchor + '''
para(story,
     "<i>Transparency note.</i> This draft was prepared with the assistance "
     "of artificial-intelligence tools (assisted drafting; calculations "
     "reproducible through the scripts provided with the source analysis "
     "report). The scientific content, the observing choices and the "
     "strategy are the responsibility of the submitting team; this note is "
     "worded so as to remain compatible with the double anonymity of the "
     "call.")''')

# ---------- §9 : deux lignes du tableau ----------
src = src.replace(
    """    ['MAST duplicate screen (CAOM cone searches, method validated)',
     'DONE — Dec. 2026: 0 JWST duplicate on the screened candidates; 1 field '
     'pending (J065229.89−595729.9); to be refreshed after the Cycle 6 '
     'results (March 2027)'],""",
    """    ['MAST duplicate screen (CAOM cone searches, method validated)',
     'RE-RUN Dec. 2026, proper-motion aware (cones 20–35 arcsec covering '
     'the 2015–2029 track): 0 JWST duplicate on the screened candidates; '
     '2 fields pending in the portal (J065229.89−595729.9, '
     'J181011.19+654319.0); to be refreshed after the Cycle 6 results '
     '(March 2027)'],""")
src = src.replace(
    """    ['APT target files (Target Importer format)',
     'DONE — cibles_apt_import.csv (28) and byw_metallicite_7_apt.csv (7)'],""",
    """    ['APT target files (Target Importer format)',
     'DONE — cibles_apt_import.csv (28, proper motions filled in at the '
     'CatWISE2020 epoch MJD 57170) and byw_metallicite_7_apt.csv (7)'],""")
src = src.replace(
    "'UNWISE/NEOWISE multi-epoch stacking for proper motions before '\n     'submission;",
    "'UNWISE/NEOWISE multi-epoch stacking to reinforce the track-B proper '\n     'motions before submission;")

open(P, 'w', encoding='utf-8').write(src)
import ast
ast.parse(src)
print('patch EN OK — syntaxe OK')
