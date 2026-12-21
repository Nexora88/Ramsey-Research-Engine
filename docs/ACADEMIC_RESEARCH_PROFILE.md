# Academic Research Profile

## Project

**Ramsey Research Engine (RRE)** is an open-source computational mathematics project investigating classical Ramsey problems, with a current concentration on the two-colour Ramsey number R(5,5).

- Repository: https://github.com/Nexora88/Ramsey-Research-Engine
- Researcher and software author: Ahmet Eymen Bakraç
- Research areas: Ramsey theory, extremal and computational graph theory, SAT/SMT, combinatorial search, proof certificates, reproducible computing.
- Software license: MIT.

## Research question

Can structural information about known Ramsey graphs, graph symmetries, local transformations, and proof-producing constraint encodings make the search for a 43-vertex two-colouring without a monochromatic K5 more tractable?

A valid 43-vertex witness would prove R(5,5) >= 44. No such RRE-verified witness is currently claimed. The established interval used by this project is 43 <= R(5,5) <= 46.

## Research programme

1. Exact graph representation and independent monochromatic-clique verification.
2. Reproducible generation and transformation of candidate graphs.
3. Fixed-core extension encodings and SAT/SMT experiments.
4. Symmetry-aware and degree-constrained search.
5. Independent checking of UNSAT certificates.
6. Provenance, immutable experiment manifests, and content hashes.

## What counts as a result

- **SAT:** reconstruct the complete colouring from the model and validate both colours with an independent RRE checker. Archive the edge list, graph encoding, source commit, parameters, and SHA-256.
- **UNSAT:** archive the exact formula and proof; check the proof independently (for example with DRAT-trim or an appropriate LRAT/Alethe checker). State the exact scope of the encoded family.
- **UNKNOWN, timeout, budget exhaustion:** inconclusive; never count as a mathematical exclusion.
- **Workflow success:** operational success only; it is not a theorem or a proof certificate.

## Authorship and tool transparency

The repository identifies Ahmet Eymen Bakraç as researcher and software author. Contributions from external libraries, solvers, proof checkers, datasets, and AI-assisted development must be acknowledged accurately. The project does not claim that all source code was written without assistance. Research claims are attributed to the evidence and implementation that support them.

## Publication policy

The first manuscript is a software-and-methods research preprint, not a claim to have solved R(5,5). A mathematical result paper will be prepared only when a new theorem, witness, or proof has passed the project verification standard and independent review.

See the manuscript draft, research integrity policy, and bibliography in this repository.
