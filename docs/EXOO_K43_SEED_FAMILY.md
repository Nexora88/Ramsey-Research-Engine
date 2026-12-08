# Exoo-derived K43 seed family

This module transcribes the cyclic construction and the 16 red-to-blue edge
changes listed in Ge et al. (2022), *Study of Exoo's Lower Bound for Ramsey
Number R(5,5)*, arXiv:2212.12630, Definitions 1.1–1.2 and Examples 6.1–6.2.
The vertex 0 is retained in the two K43 variations.

- exoo-cyclic-43: red cyclic distances {1,2,7,10,12,13,14,16,18,20,21}; exhaustive enumeration gives 43 red K5s and no blue K5s.
- exoo-same-flips-no-deletion: applying all 16 listed red-to-blue changes while retaining vertex 0 gives 4 red and 9 blue K5s by exhaustive enumeration.
- exoo-same-flips-plus-21-22: additionally recolouring edge (21,22) gives 1 red and 11 blue K5s.

## Reproducibility discrepancy

The paper's Example 6.1 states 4 red and 9 blue K5s. Example 6.2 states
1 red and 8 blue K5s (arXiv:2212.12630v3, printed page 21). A literal
implementation of the 16 listed edge changes, with vertex 0 retained as
specified in those examples, gives 4 red + 9 blue for Example 6.1 and
1 red + 11 blue for Example 6.2.

An earlier draft incorrectly recorded the source-reported Example 6.2 blue
count as 2. Direct inspection of the v3 PDF confirms the source says 8; the
machine-readable certificate has been corrected accordingly.

All nine blue K5s in the first variation remain in the second variation.
Recolouring (21,22) creates exactly two further blue K5s:
- (13,16,17,21,22)
- (16,17,21,22,25)

The complete red and blue vertex-5-tuples for the second variation, together
with the construction and count comparison, are recorded in
[EXOO_K43_EXAMPLE_6_2_CERTIFICATE.json](EXOO_K43_EXAMPLE_6_2_CERTIFICATE.json).
The regression test exhaustively enumerates all C(43,5) subsets and compares
the full lists with that certificate.

The discrepancy is stated neutrally. This record does not decide whether it
arises from a difference in intended interpretation/transcription or an error
in the source. The published construction should be checked with the authors
before making a definitive attribution.

These are near-witness seeds, not valid K43 Ramsey witnesses. No Ramsey lower
or upper bound changes.

Reference: https://arxiv.org/abs/2212.12630.
