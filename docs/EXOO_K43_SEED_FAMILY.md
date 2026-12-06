# Exoo-derived K43 seed family

This module transcribes the explicit constructions in Ge, Jayasooriya, Qiu,
Sun and Yuan (2022), *Study of Exoo's Lower Bound for Ramsey Number R(5,5)*,
arXiv:2212.12630, Section 1 and Examples 6.1–6.2.

- exoo-cyclic-43: red cyclic distances {1,2,7,10,12,13,14,16,18,20,21}; exhaustive enumeration gives 43 red K5s and no blue K5s.
- exoo-same-flips-no-deletion: apply the 16 red-to-blue edge changes from Definition 1.2 without deleting vertex 0; exhaustive enumeration gives 4 red and 9 blue K5s, matching Example 6.1.
- exoo-same-flips-plus-21-22: additionally recolour edge (21,22); exhaustive enumeration gives 1 red and 11 blue K5s.

## Source discrepancy requiring follow-up

Example 6.2 states that the final variation has one red and eight blue K5s.
However, starting from the exact Definition 1.1 cyclic red-distance set,
applying all 16 edges in Definition 1.2 as red-to-blue changes, and then
changing (21,22) from red to blue yields 11 blue K5s in an exhaustive
enumeration of all C(43,5) vertex subsets.

The nine blue K5s from Example 6.1 remain present because the extra edge
(21,22) occurs in none of them. Two additional blue K5s appear:
- (13,16,17,21,22)
- (16,17,21,22,25)

The automated regression test records the independently recomputed count
(1 red, 11 blue), rather than hard-coding the paper's reported eight. This
discrepancy should be checked against the authors' intended construction
before any claim that the paper contains a mathematical error. It may reflect
a transcription/interpretation issue in the source or a typo in Example 6.2.

These are near-witness seeds, not valid K43 Ramsey witnesses. No Ramsey
lower or upper bound changes.

Reference: https://arxiv.org/abs/2212.12630 (Definitions 1.1–1.2,
Example 6.1 and Example 6.2).
