# Ge et al. (2022), Examples 6.1–6.2 — finite K5 count audit

- Source: Ge et al., *Study of Exoo's Lower Bound for Ramsey Number R(5,5)*, arXiv:2212.12630v3.
- Source URL: https://arxiv.org/pdf/2212.12630
- Example 6.1: printed page 19 (PDF page 19), lines listing four red and nine blue K5s.
- Example 6.2: printed page 21 (PDF page 20), which explicitly reports one red K5 and **eight blue K5s**.
- Repository regression test: `tests/test_ge_2022_example_6_2.py` on this branch.

## Reported versus recomputed counts

| Construction | Paper reports (red, blue) | Exhaustive recomputation (red, blue) |
|---|---:|---:|
| Example 6.1 | (4, 9) | (4, 9) |
| Example 6.2 | (1, 8) | (1, 11) |

**Correction:** An earlier PR #32 description and certificate draft incorrectly changed the source-reported Example 6.2 blue count from 8 to 2. Direct inspection of arXiv:2212.12630v3, Example 6.2, confirms the paper says eight. The archival source count is eight.

## Reproducible finite computation

The test enumerates all `C(43,5) = 962,598` five-vertex subsets using the literal cyclic colouring, the sixteen red-to-blue edge changes listed in Definition 1.2, vertex 0 retained, and the additional blue edge (21,22) in Example 6.2.

- Example 6.1: 4 red K5s and 9 blue K5s.
- Example 6.2: 1 red K5 and 11 blue K5s.
- Two additional blue K5s created by changing (21,22) are:
  - (13, 16, 17, 21, 22)
  - (16, 17, 21, 22, 25)

All nine blue K5s listed in Example 6.1 remain present in Example 6.2: none of those nine vertex sets contains both endpoints 21 and 22, so changing that edge cannot destroy any of them. This already implies at least nine blue K5s in Example 6.2; the exhaustive count finds eleven.

## Interpretation and limits

Under the literal construction printed in the paper, the reported count of eight is inconsistent with the nine blue K5s explicitly listed in Example 6.1, which remain blue after the single additional recolouring, and with the full exhaustive count of eleven. This is a reproducible finite example-count discrepancy. It does not disprove the paper's main theorem, does not invalidate Exoo's lower-bound theorem, and does not solve R(5,5).

Before assigning cause, preserve the exact source version, colour convention, vertex labels, and construction transcription. The defensible claim is a mismatch in the stated Example 6.2 count under the paper's literal construction.

## Provenance

The independent audit report `research-archive/papers/ge-2022-example-6-2-audit.md` documents the v3 source and a separate bitset-based cross-check. The exhaustive test and all clique tuples should be retained together in a permanent release.
