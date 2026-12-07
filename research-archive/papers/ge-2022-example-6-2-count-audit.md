# Ge et al. (2022), Examples 6.1–6.2 — finite K5 count audit

- Source: Ge et al., *Study of Exoo's Lower Bound for Ramsey Number R(5,5)*, arXiv:2212.12630v3.
- Source URL: https://arxiv.org/abs/2212.12630
- Exact source location: Examples 6.1–6.2, printed page 21 (PDF page 20).
- Existing reproducible implementation and machine-readable certificate: [PR #32](https://github.com/Nexora88/Ramsey-Research-Engine/pull/32), file `docs/EXOO_K43_EXAMPLE_6_2_CERTIFICATE.json`.

## Paper claims versus exhaustive recomputation

| Construction | Paper reports (red, blue) | Exhaustive recomputation (red, blue) |
|---|---:|---:|
| Example 6.1 | (4, 9) | (4, 9) |
| Example 6.2 | (1, 8) | (1, 11) |

**Correction to the earlier draft in this PR:** the paper reports nine blue K5s in Example 6.1 and eight blue K5s in Example 6.2. The earlier statement that it reports two blue K5s was incorrect.

## Reproducible finite computation

The construction is transcribed from the paper's Cyclic(43) distance colouring, the sixteen red-to-blue edge changes defining Exoo(42), and the additional recolouring of edge (21,22) in Example 6.2. The exhaustive verifier examines all `C(43,5) = 962,598` five-vertex subsets and counts those whose ten edges are all one colour.

For Example 6.2, it finds one red K5 and eleven blue K5s. The nine blue K5s already listed in Example 6.1 remain present, and the additional edge (21,22) creates two more:

- (13, 16, 17, 21, 22)
- (16, 17, 21, 22, 25)

The red K5 is (0, 1, 2, 22, 23), consistent with the paper's red count.

## What this does and does not establish

This is a reproducible finite counting discrepancy in Example 6.2 under the literal construction and vertex/colour conventions stated in the paper. It does **not** establish that the paper's main theorem is false, does not invalidate Exoo's lower-bound construction, and does not change the known bounds for R(5,5).

The claim should be described precisely as an **Example 6.2 count discrepancy (1 red, 8 reported blue versus 1 red, 11 independently enumerated blue)**, not as a disproof of the paper or its main theorem. The source transcription and colour convention should remain attached to the certificate so that the finite computation can be independently reproduced.
