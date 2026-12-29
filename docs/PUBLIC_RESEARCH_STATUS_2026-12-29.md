# Public research status — 29 December 2026

**Project:** Ramsey Research Engine (RRE)  
**Researcher:** Ahmet Eymen Bakraç, independent researcher  
**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**Status:** public project snapshot; not peer reviewed; no new Ramsey bound claimed.

## Mathematical baseline

The established interval used by RRE is

\[
43 \leq R(5,5) \leq 46.
\]

RRE has not produced a verified 43-vertex colouring without a monochromatic $K_5$, nor a complete proof excluding all such colourings. The project has not solved $R(5,5)$.

## Documented computational work

### Supplied fixed-core extension campaign

The archived campaign records 328 supplied order-42 representatives, 328 fixed-core one-vertex extension formulas reported UNSAT, and 328 proof certificates accepted by DRAT-trim. This conclusion applies to those exact supplied representatives and encodings. It does not establish that the input catalogue is complete.

### Bounded implementation parity

The archived Python/C++20 benchmark reports exact parity across eight configurations at a one-million-node budget. All runs exhausted their configured budgets. These are bounded implementation-comparison results, not exhaustive Ramsey searches.

### Unrestricted order-43 campaign

The archived multi-engine campaign using Python DFS, C++20 DFS, Glucose 4, Z3, and cvc5 ended inconclusively. No verified K43 witness or global UNSAT proof was produced.

### Restricted repair neighbourhoods

Six candidate-specific K43 repair neighbourhoods have proof-checked UNSAT outcomes; two outcomes are UNKNOWN and four candidates were not attempted. These proofs exclude only their respective restricted neighbourhoods.

## Evidence and reproducibility

The experiment ledger and evidence archive index identify the relevant workflow runs, artifact IDs, hashes, tool versions, and claim boundaries. A reader should consult those records rather than infer a result from a workflow badge or a summary sentence.

## Current publication boundary

The defensible first publication is a software-and-methods paper describing exact graph validation, proof-aware SAT/SMT experiments, provenance, and reproducible evidence handling. It is not a paper claiming a new value or bound for $R(5,5)$.

A separate mathematical-result paper requires a new theorem, a verified witness, or a complete proof with independent review. Restricted-family UNSAT results must remain explicitly restricted.

## Release and DOI

The repository is enabled in Zenodo's GitHub integration. No versioned GitHub Release or verified version-specific Zenodo DOI is asserted in this snapshot. A DOI may be cited only after Zenodo has archived the exact immutable release and its metadata has been checked.

## Public wording

A concise, accurate description is:

> Ramsey Research Engine is an open-source computational research platform for Ramsey theory. It combines exact graph validation, SAT/SMT search, proof checking, and reproducible experiment records. Its documented fixed-core campaigns and bounded implementation studies are explicitly scoped; unrestricted work on $R(5,5)$ remains inconclusive, and no new Ramsey bound is claimed.
