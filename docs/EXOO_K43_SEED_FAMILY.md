# Exoo-derived K43 seed family

This module transcribes the explicit constructions in Ge, Jayasooriya, Qiu,
Sun and Yuan (2022), *Study of Exoo's Lower Bound for Ramsey Number R(5,5)*,
arXiv:2212.12630, Section 1 and Examples 6.1–6.2.

- exoo-cyclic-43: red cyclic distances {1,2,7,10,12,13,14,16,18,20,21}; the paper identifies 43 red K5s and no blue K5s.
- exoo-same-flips-no-deletion: apply the 16 red-to-blue edge changes from Definition 1.2 without deleting vertex 0; the paper gives exactly 4 red and 9 blue K5s.
- exoo-same-flips-plus-21-22: additionally recolour edge (21,22); the paper gives exactly 1 red and 8 blue K5s.

The tests enumerate all 5-subsets and check the published multiplicities. These
are K43 near-witness seeds, not valid K43 Ramsey witnesses: each has at least
one monochromatic K5. No Ramsey lower bound changes. This is a source-faithful
seed generator for subsequent perturbation/local-search experiments.

Reference: https://arxiv.org/abs/2212.12630 (Sections 1 and 6, pp. 3–4, 20–21).
