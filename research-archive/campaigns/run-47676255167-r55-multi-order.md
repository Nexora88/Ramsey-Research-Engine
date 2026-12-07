# R(5,5) multi-order campaign — run #213 archive

- Repository: `Nexora88/Ramsey-Research-Engine`
- Workflow run: [47676255167](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47676255167)
- Run number: 213
- Source commit: `0973966ef3e36a20501fda29c8c86134762a38a7`
- Workflow conclusion: `success` (all four order jobs completed)
- Scientific conclusion: **inconclusive**; workflow success is not a SAT/UNSAT result.

## Per-order artifact inventory

| Order | Artifact ID | Name | Bytes | SHA-256 | Retention expiry |
|---|---:|---|---:|---|---|
| 43 | 16012056841 | `rre-r55-order-43-run-47676255167` | 64,992,849 | `7d45075333d2e0765b1730d6f2ac11d3c476209473422e7f8659d96920a62949` | 2027-01-05T22:11:31Z |
| 44 | 16012726266 | `rre-r55-order-44-run-47676255167` | 73,226,208 | `44d99234fefaf9492b8c94b5178edc8ff8e0625687e0358ce5db41767e875164` | 2027-01-05T22:12:57Z |
| 45 | 16017017961 | `rre-r55-order-45-run-47676255167` | 82,244,063 | `e061a267eab1a5ed69f794670cf39c26bcd5224d84820513dbf5b68afd8fa855` | 2027-01-06T00:17:07Z |
| 46 | 16018325579 | `rre-r55-order-46-run-47676255167` | 92,216,391 | `b5103002ddf6a65ae250cd061322949b7a20c4096864ecfb07ca294d9ddeb1c8` | 2027-01-06T00:21:51Z |

Artifact digests above are the GitHub Actions artifact ZIP digests. They are retained as inventory metadata; they are not claims that the artifacts have been downloaded and independently re-hashed locally.

## Job execution

All four order-specific jobs (43, 44, 45, 46) concluded successfully. Each job completed setup, solver installation, experiment execution, checkpoint saving, and artifact upload.

## Mathematical outcome

The campaign report recorded all five engines as `UNKNOWN` for the investigated orders; no independently verified SAT witness or accepted DRAT/Alethe proof was produced. Consequently:

- no new lower or upper Ramsey bound follows from this run;
- a successful Actions run means the experiment completed its workflow, not that a solver proved SAT or UNSAT;
- each artifact must be independently inspected before any claim is promoted to a verified mathematical result.

## Reproduction and provenance

The four artifacts are linked to workflow run #213 and source commit `0973966ef3e36a20501fda29c8c86134762a38a7`. GitHub Actions retention is temporary. A permanent archival release should include the downloaded ZIPs, internal manifests, checksums, source commit, and a validation report. This Markdown record alone does not preserve the binary artifact payloads.
