# RRE research snapshot — 28 December 2026

**Repository:** [Nexora88/Ramsey-Research-Engine](https://github.com/Nexora88/Ramsey-Research-Engine)  
**Researcher:** Ahmet Eymen Bakraç, independent researcher  
**Scope:** Reproducible computational investigation of the two-colour Ramsey number R(5,5)  
**Status:** Research-software and evidence update; not a new Ramsey-number result; not peer reviewed.

## Established mathematical baseline

The accepted interval remains

\[
43 \leq R(5,5) \leq 46.
\]

RRE has not produced a verified K43 colouring, a complete K43 exclusion proof, or a new global Ramsey bound. A successful workflow is not itself a theorem. UNKNOWN, timeout, cancellation, incomplete coverage, and missing proof certificates are inconclusive.

## Latest verified computational record

### K42 single-vertex-cut switch discovery

[GitHub Actions run 52369659326](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52369659326) tested every one-vertex cut toggle for all 328 supplied order-42 catalogue records.

- Candidate attempts: **13,776**
- Candidates rejected by the exact monochromatic-K5 verifier: **13,776**
- Valid candidates: **0**
- New canonical representatives: **0**
- Duplicate candidates: **0**
- Canonicalizer: nauty/Traces `labelg`, including colour-swap equivalence
- Source catalogue SHA-256: `067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb`
- Run manifest SHA-256: `81aa4b7764cb7173a195590e4e1f85c463066e1924a7739e67d30355cb3cf697`
- Artifact: [18079843820](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52369659326/artifacts/18079843820)
- Artifact ZIP SHA-256: `9faf00c0b312e50f5e8162cca7cb27ecc1337a67df1d1ec6f8d49f0e62cfe7bf`

**Interpretation:** This tested switch family did not produce a valid candidate. It does not establish that the 328-record catalogue is complete, and it does not rule out other transformations or other 42-vertex colourings.

## K43 Cube-and-Conquer validation

The full parent CNF has 903 Boolean edge variables and 1,925,196 clauses. Its recorded SHA-256 is:

`4b931bc6fc5d50900b9f6920375dec5281ef23c2ff44199854ef1836288c296c`.

The pinned March_cu build exposed a heap-use-after-free in the upstream allocation path. An exact-match RRE patch now rebases database-relative pointers after `realloc()`. The ASAN/UBSAN full-CNF retry is tracked in [run 52369659273](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52369659273).

At this snapshot, the retry had not yet produced a verified exhaustive partition. Therefore:
- no full cube coverage is claimed;
- no cube is counted as solved until both CaDiCaL and Kissat return matching terminal results;
- UNKNOWN, timeout, or solver disagreement remains inconclusive;
- no global K43 UNSAT conclusion is claimed.

The earlier Cube-and-Conquer toolchain smoke test was limited to a tiny fixture. It is software plumbing evidence, not a K43 proof.

## Existing proof-backed results and their limits

- The supplied 328 order-42 representatives have proof-checked one-vertex extension exclusions in the archived paired campaign. This applies only to those exact supplied cores and encodings; it does not prove catalogue completeness.
- Six candidate-specific K43 repair neighbourhoods have proof-checked UNSAT outcomes; two were UNKNOWN and four were not attempted. These local exclusions do not cover unrestricted K43.
- The recorded unrestricted order-43 multi-engine campaign ended inconclusively. It produced neither a verified K43 witness nor a global UNSAT proof.
- The finite Angeltveit–McKay excess-identity check covers 33,867 labelled graphs of orders 1–6. It is not a replacement for the published proof.

Detailed artifact IDs, hashes, and scope notes are maintained in the [evidence archive index](EVIDENCE_ARCHIVE_INDEX.md) and [experiment ledger](../EXPERIMENT_LEDGER.md).

## Publication and release status

The software/methods manuscript remains a working draft and has not been peer reviewed. It should be presented as a reproducible computational framework, not as a solution of R(5,5). The project is not ready to announce a new mathematical bound.

The repository is already enabled in Zenodo's GitHub integration. No versioned GitHub Release or verified Zenodo DOI has yet been published. The archival release is gated on:
1. passing CI and resolving the March_cu memory-safety issue;
2. exact exhaustive partition verification;
3. independent dual-solver results for every cube;
4. proof-certificate checking for every UNSAT cube;
5. complete raw artifact, manifest, and checksum review.

Only then should the immutable release be tagged and deposited in Zenodo. A DOI must be copied from the resulting Zenodo record, never guessed or pre-filled.

## Public communication

A defensible public summary today is: *RRE has expanded its reproducible evidence pipeline, independently checked 328 supplied fixed-core extension instances, and tested 13,776 single-vertex-cut transformations without finding a new valid representative. The unrestricted R(5,5) problem remains open within this project; no new bound is claimed.*

Avoid describing the K42 switch-family negative result as a new Ramsey theorem or describing an incomplete K43 run as a proof.
