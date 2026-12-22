# Section SPHEREx extraite de la Note rev. 21 → source de la Note II (v28)

> Extraction opérée au v27 (Prompt 2) : « déplacer toute la section couleurs
> SPHEREx vers un fichier séparé destiné à la Note II ». Contenu verbatim de
> §3.2 + Table 2 + figures de la note rev. 21 (générateur
> `generate_note_rnaas_rev21.py`) ; les valeurs LOOCV citées ici sont les
> canoniques recalculées (79,1 / 82,3 / 84,2 % — n = 115/113/158).

## §3.2 SPHEREx color sequences and their discriminative power

A second, independent color scale now exists for the same sample: the
SPHEREx DR1 stacked photometry of this run (163 Backyard Worlds L/T
candidates, 65 epochs median, weighted co-addition). Five consecutive AB
colors — D1–D2 (0.92→1.36 µm), D2–D3 (1.36→2.02), D3–D4 (2.02→3.12),
D4–D5 (3.12→4.12) and D5–D6 (4.12→4.71) — are defined for 115 of the 163
targets (positive stacked fluxes), and AllWISE W2–W3 cross-matches cover
158/163 (median separation 1.0″; the W2 agreement with the catalog is
−0.03 mag median). Table 2 gives the median sequences per class; Fig. 1
and 2 show the colors against type.

Figure 1 — Five consecutive SPHEREx colors vs spectral type (115 targets
with complete stacked colors). [fig_couleurs_type.png]

Figure 2 — AllWISE W2–W3 vs type; medians per class rise from 1.5–1.9 (L)
to 3.8 (T9). [fig_w2w3_type.png]

The monotonic methane sequence is confirmed in W2–W3 (ρ_spt = +0.42,
n=158, Spearman). The SPHEREx colors tell a different, more sobering
story: D1–D2 and D2–D3 carry a weak negative rank correlation with type
(ρ = −0.24, −0.31), D3–D4, D4–D5 and D5–D6 essentially none (|ρ| ≤ 0.05)
once the per-class scatter (IQR 0.6–1.9 mag) is accounted for; only the
L/T ensemble means of D5–D6 invert sign (−0.77 L vs −0.40 T median). An
unsupervised k-means test (k=2–10, 50 bootstrap draws, k=3 selected:
silhouette 0.29, stability 0.91) recovers no type structure: ARI against
the BYW classes is 0.00 (L/T) with purity 0.46, and every cluster's
median type lands at spt ≈ 16 — the partition tracks photometric scatter,
not temperature.

Figure 3 — k-means (k=3) confusion matrix against BYW classes
L0–4/L5–9/T: no cluster is type-pure. [fig_kmeans_confusion.png]

The honest measure of SPHEREx's discriminative power is therefore
supervised, not unsupervised: a leave-one-out logistic regression on the
five stacked colors classifies L/T at 79.1 % accuracy (115 targets);
adding W2–W3 changes it to 82.3 % (113 targets with both defined;
W2–W3 alone: 84.2 %, 158 targets) — values recalculated from
croisement_complet.csv (canonical). The five SPHEREx colors are a viable
coarse L/T separator, comparable to the single WISE color, but they do
not by themselves subdivide the sequence: the type information at
R ≈ 40 resolving power needs the spectral slopes plus external anchors. A
caution carried over from the stacking report: 40 targets (mostly T9,
χ median 26) lack at least one positive stacked flux, and their colors are
not defined — the DR2 epoch gain will complete them.

## Table 2 — Median SPHEREx stacked colors and AllWISE W2–W3 per class

(integer bins, half-types included; n = targets of the class; median over
defined values, n.d. = fewer than 3 measures; recalculated from
croisement_complet.csv, v26) :

[Table 2 régénérée par le générateur Note II depuis croisement_complet.csv
— bin_int(type), médiane par classe de c_D1_D2, c_D2_D3, c_D3_D4,
c_D4_D5, c_D5_D6, w2_w3 ; 17 classes L0..T9 ; n.d. si < 3 mesures.]

## Contexte DR1/DR2 (pour Note II)

- Limite de détection DR1 : W2 ≈ 16–16,5 ( profondeur de la pile ; cible
  le gain d'époques DR2 attendu) ;
- 40 cibles sans flux empilé positif complet (surtout T9, χ médian 26) —
  attente DR2 pour compléter les couleurs ;
- LOOCV historiques à réconcilier : note rev. 21 originale = 79,6 % (5
  couleurs) / 83,2 % (W2–W3 seul) ; pack v25 = 79,1/83,2/84,2 ;
  canonique recalculée = 79,1 / 82,3 / 84,2 % (n = 115/113/158).
