# RRE Research and Publication Snapshot — 29 December 2026

**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**Researcher:** Ahmet Eymen Bakraç — independent researcher  
**Scope:** Reproducible computational investigation of the two-colour Ramsey number R(5,5).  
**Status:** Research-software snapshot; not peer reviewed; no new Ramsey bound claimed.

## Mathematical baseline

The established interval remains **43 ≤ R(5,5) ≤ 46**. RRE has not produced a verified order-43 colouring, a complete unrestricted order-43 exclusion proof, or a new global Ramsey bound. UNKNOWN, timeout, cancellation, incomplete coverage, and unverified certificates are inconclusive.

## Verified finite computational records

### 328 supplied order-42 representatives

The archived fixed-core extension campaign records 328 UNSAT formulas and 328 DRAT-trim-accepted proofs for the exact supplied representatives and exact one-vertex-extension encoding. This does not prove that the supplied catalogue is complete or exclude extensions of unlisted cores.

### K42 one-vertex-cut switch family

[GitHub Actions run 52369659326](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52369659326) tested 13,776 single-vertex-cut switch attempts across 328 supplied order-42 records. The exact K5 verifier rejected all 13,776; zero valid candidates, zero new canonical representatives, and zero duplicates were recorded.

- Artifact ID: 18079843820
- Artifact ZIP SHA-256: `9faf00c0b312e50f5e8162cca7cb27ecc1337a67df1d1ec6f8d49f0e62cfe7bf`
- Manifest SHA-256: `81aa4b7764cb7173a195590e4e1f85c463066e1924a7739e67d30355cb3cf697`

**Interpretation:** This is a negative result for this precisely tested switch family only. It is not a completeness theorem for the 328-record catalogue and does not rule out other transformations or other order-42 colourings.

### K43 unrestricted search and Cube-and-Conquer

The recorded unrestricted order-43 multi-engine campaign remains inconclusive. The full parent CNF used by the current Cube-and-Conquer work has 903 Boolean edge variables and 1,925,196 clauses; its recorded SHA-256 is `4b931bc6fc5d50900b9f6920375dec5281ef23c2ff44199854ef1836288c296c`.

The March_cu pipeline has required memory-safety and integration corrections. The current exhaustive partition and dual-solver campaign have not yet produced a verified complete partition plus independently solved, proof-checked results for every cube. No global K43 UNSAT claim is made.

## Evidence acceptance policy

- SAT is accepted only after full model reconstruction and independent K5 checks in both colours.
- UNSAT is accepted only for the exact formula accompanied by an independently checked proof.
- Restricted UNSAT excludes only its explicitly encoded family.
- UNKNOWN, timeout, cancellation, partial coverage, and solver disagreement are inconclusive.
- Workflow success is not itself a mathematical theorem.

Every release-grade result must retain the source revision, exact input/formula hashes, solver and checker versions, parameters, raw logs, proof files, manifests, and failed/UNKNOWN outcomes.

## Publication tracks

**Software and methods paper:** RRE can be presented as an auditable research-software framework for exact graph validation, candidate generation, SAT/SMT integration, proof checking, and content-addressed experiment records. The manuscript remains a working draft and requires technical review, a frozen source revision, reproducibility audit, and venue eligibility review.

**Mathematical result paper:** Not ready. A separate result paper requires a genuinely new theorem or bound, complete formal statement, exact scope, reproducible evidence, independent verification, and external expert review.

## Release and Zenodo

The GitHub repository is already enabled in Zenodo's GitHub integration. A version-specific DOI has not yet been verified. Do not add a guessed DOI or create a research-result release while the K43 campaign is incomplete. A software snapshot release may be considered separately only after its exact source and evidence contents are reviewed and clearly labelled as a software release, not a mathematical result.

Before archival release:

1. Freeze and identify the exact source commit.
2. Reconcile every artifact ID, retention date, ZIP digest, internal manifest, and proof hash.
3. Include raw inputs, formulas, proofs, solver logs, tool versions, and unsuccessful outcomes.
4. Publish a versioned GitHub Release with scope-limited notes.
5. Confirm Zenodo ingested that exact release and inspect the record metadata.
6. Add only the DOI copied from the verified Zenodo record to README and CITATION.cff.

## Public communication

Defensible current summary: RRE has independently checked a supplied fixed-core extension set and tested 13,776 single-vertex-cut transformations without finding a valid new candidate in that family. The unrestricted R(5,5) problem remains unresolved by this project; no new bound is claimed.

Do not describe the switch-family result as a new Ramsey theorem, the 328 supplied cores as a complete catalogue, or the unfinished K43 campaign as a proof.