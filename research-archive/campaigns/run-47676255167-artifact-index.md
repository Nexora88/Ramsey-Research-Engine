# R(5,5) campaign run #213 — artifact index and result archive

- Repository: `Nexora88/Ramsey-Research-Engine`
- Workflow run: [47676255167](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47676255167)
- Source commit: `0973966ef3e36a20501fda29c8c86134762a38a7`
- Run conclusion: `success` (all four jobs completed and uploaded artifacts)
- Mathematical conclusion: `UNKNOWN` for every order 43–46; no new bound follows.

## Per-order artifact inventory

| Order | Artifact ID | Size (bytes) | SHA-256 | Retention expiry |
|---:|---:|---:|---|---|
| 43 | 16012056841 | 64,992,849 | `7d45075333d2e0765b1730d6f2ac11d3c476209473422e7f8659d96920a62949` | 2027-01-05T22:11:31Z |
| 44 | 16012726266 | 73,226,208 | `44d99234fefaf9492b8c94b5178edc8ff8e0625687e0358ce5db41767e875164` | 2027-01-05T22:12:57Z |
| 45 | 16017017961 | 82,244,063 | `e061a267eab1a5ed69f794670cf39c26bcd5224d84820513dbf5b68afd8fa855` | 2027-01-06T00:17:07Z |
| 46 | 16018325579 | 92,216,391 | `b5103002ddf6a65ae250cd061322949b7a20c4096864ecfb07ca294d9ddeb1c8` | 2027-01-06T00:21:51Z |

## Execution interpretation

The four order-specific GitHub Actions jobs completed successfully. This is workflow success, not SAT/UNSAT success. The solver campaign reports for orders 43, 44, 45, and 46 were all `UNKNOWN`; no independently accepted witness or proof established a Ramsey result. The run's CI/checker success only validates the software workflow and proof-checking infrastructure, not an R(5,5) claim.

## Preservation limitation

This file is a provenance/index record containing the artifact IDs, byte sizes, SHA-256 digests, and expiry timestamps returned by GitHub. It does not contain the 312 MB of binary ZIP payloads. The four ZIPs remain downloadable from the linked Actions run only until their listed retention expiries unless separately exported to a versioned Release or external archive. Do not cite this index as proof that the binary payloads have already been permanently preserved.
