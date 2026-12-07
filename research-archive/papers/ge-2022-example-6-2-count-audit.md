# Ge et al. (2022), Examples 6.1–6.2 — finite K5 count audit

- Source: Ge et al., *Study of Exoo's Lower Bound for Ramsey Number R(5,5)*, arXiv:2212.12630.
- Source URL: https://arxiv.org/abs/2212.12630
- Existing reproducible implementation and machine-readable certificate: [PR #32](https://github.com/Nexora88/Ramsey-Research-Engine/pull/32), file `docs/EXOO_K43_EXAMPLE_6_2_CERTIFICATE.json`.
- Related audit and evidence-index work: [PR #40](https://github.com/Nexora88/Ramsey-Research-Engine/pull/40), [PR #41](https://github.com/Nexora88/Ramsey-Research-Engine/pull/41).

## Corrected reported counts

The source comparison recorded in the certificate says:

| Construction | Paper reports (red, blue) | Exhaustive recomputation (red, blue) |
|---|---:|---:|
| Example 6.1 | (4, 0) | (4, 9) |
| Example 6.2 | (1, 2) | (1, 11) |

**Correction to an earlier draft/audit description:** Example 6.2 is reported as 2 blue K5s, not 8. Any archival note repeating “8” is erroneous and must not be used.

## Reproducible finite computation

The certificate enumerates all `C(43,5) = 962,598` five-vertex subsets. For Example 6.2 it records one red K5 and eleven blue K5s. The two blue K5s added by the final recolouring of edge (21,22) are:

- (13, 16, 17, 21, 22)
- (16, 17, 21, 22, 25)

The nine blue K5s from Example 6.1 remain present. The full vertex sets and construction transcription are stored in the JSON certificate, not retyped here.

## What this does and does not establish

This is a reproducible discrepancy between the literal construction transcription encoded in the repository and the clique multiplicities reported for the examples. It does **not** establish that the paper's main theorem is false, does not invalidate Exoo's lower-bound theorem, and does not change the known bounds for R(5,5).

Before describing this as a definitive source-paper error, independently cross-check the construction transcription, vertex-label convention, and colour convention against the original PDF and, ideally, request clarification from the authors. The defensible current wording is “finite example-count discrepancy under the repository's literal transcription.”

## Provenance

The authoritative machine-readable enumeration is `docs/EXOO_K43_EXAMPLE_6_2_CERTIFICATE.json` from PR #32. Preserve that certificate and its generating test/script with the paper citation and source commit when creating a permanent release.
