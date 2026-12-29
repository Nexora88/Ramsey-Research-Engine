# Public communication draft (X)

## Short post

Ramsey Research Engine (RRE) is an open-source computational research project exploring the two-colour Ramsey number R(5,5). It combines exact graph validation, SAT/SMT experiments, proof checking, and reproducible evidence archives.

The project has documented proof-checked exclusions for one-vertex extensions of 328 supplied order-42 graphs, while keeping the catalogue-completeness limitation explicit. The unrestricted order-43 search remains inconclusive. No new Ramsey bound is claimed.

Code, methods, and evidence: https://github.com/Nexora88/Ramsey-Research-Engine

## Thread

1/ Introducing Ramsey Research Engine (RRE): an open-source platform for reproducible computational experiments in Ramsey theory, graph search, SAT/SMT, and proof checking.

2/ The project focuses on the two-colour Ramsey number R(5,5), whose established interval remains 43 ≤ R(5,5) ≤ 46. RRE has not solved the problem and does not claim a new bound.

3/ One documented campaign studied one-vertex extensions of 328 supplied order-42 representatives. The archived record reports 328 UNSAT formulas with 328 DRAT-trim-accepted proofs. This applies only to those supplied cores; it does not establish catalogue completeness.

4/ RRE also records bounded Python/C++20 parity experiments and unrestricted order-43 solver campaigns. The latter remain inconclusive: no verified witness or global UNSAT proof is claimed.

5/ A central design principle: SAT models must be reconstructed and graph-checked; UNSAT results require independent proof checking; timeouts and UNKNOWN remain inconclusive.

6/ The goal is a transparent, reproducible research workflow—not an inflated claim. We welcome technical criticism of the encodings, proof scope, and experiment protocols.

Repository: https://github.com/Nexora88/Ramsey-Research-Engine

## Before posting

- Re-check the linked evidence archive and the exact wording against the current main commit.
- Do not call the 328-core campaign a complete classification of order-42 graphs.
- Do not imply that R(5,5) has been solved or that a new bound has been proved.
- Add a DOI only after the exact versioned GitHub Release has been deposited in Zenodo and the DOI resolves.
- Keep any claim about a newly merged PR separate from the results already present on main.
