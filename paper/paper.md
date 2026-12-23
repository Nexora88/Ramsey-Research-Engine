---
title: "Ramsey Research Engine: Reproducible Graph Validation and Proof-Aware Search for Ramsey Problems"
tags:
  - Ramsey theory
  - graph theory
  - SAT
  - SMT
  - reproducible research
  - computational mathematics
authors:
  - name: "Ahmet Eymen Bakraç"
    orcid: "https://orcid.org/0009-0009-9921-7990"
    affiliation: "Independent researcher"
date: 2026-12-23
---

## Summary

Ramsey Research Engine (RRE) is an open-source research software platform for constructing, validating, and studying two-colourings of complete graphs. It is designed for computational investigations of classical Ramsey numbers, currently focusing on the two-colour Ramsey number \(R(5,5)\). RRE represents one colour as the edges of a simple graph and checks both that graph and its complement for monochromatic cliques. It combines a Python reference implementation with optional C++20 search components, graph6 input handling, structured candidate generation, SAT/SMT integrations, proof-checker workflows, and reproducible experiment manifests.

The software treats verification as part of the computational result. Candidate SAT models are reconstructed as complete graphs and checked independently for monochromatic \(K_5\) subgraphs. UNSAT outputs are recorded as proof-backed only when the exact formula and proof object are accepted by an independent checker. Solver timeouts, UNKNOWN outcomes, and resource-budget exhaustion remain inconclusive. Experiment records preserve source revisions, input and formula hashes, parameters, random seeds, tool identities, resource limits, output hashes, and verification status.

## Statement of need

Computational Ramsey research combines large combinatorial search spaces with a high risk of over-interpreting solver output. A solver's SAT response is useful only after its model is reconstructed and validated against the graph problem. Likewise, UNSAT is not an independently reproducible mathematical argument unless the exact encoded formula and a corresponding proof certificate can be checked. In addition, fixed-core searches, symmetry-restricted families, and bounded heuristic campaigns address different mathematical domains and must not be conflated.

RRE addresses this need by placing graph validation, proof checking, experiment provenance, and explicit scope labels in one workflow. The platform is intended for researchers who need to run and audit finite graph experiments while retaining a clear distinction between software execution status and mathematical conclusions.

## Software design and functionality

The Python implementation provides the reference graph representation, complement operations, exact monochromatic-clique validation, graph6 parsing, certificate handling, and experiment orchestration. The project uses established SAT/SMT and proof-checking tools, including DRAT-trim [@wetzler2014], Z3 [@demoura2008], cvc5 [@barbosa2022], and the Glucose/MiniSat line of conflict-driven clause-learning solvers [@audemardsimon2009; @eensorensson2003]. Where graph canonicalisation is used, the relevant nauty/Traces reference is [@mckaypiperno2014]. Optional C++20 components accelerate selected search and local-search operations; parity tests compare native and reference implementations on matched configurations. SAT/SMT adapters support structured and fixed-core encodings, while external proof-checker integration provides an independent verification stage for supported proof formats.

The fixed-core extension workflow illustrates the platform's evidence model. For a supplied valid 42-vertex core, RRE encodes the 42 edges incident to a proposed new vertex and derives clauses that prevent the new vertex from completing a monochromatic \(K_5\). A checked UNSAT result excludes an extension of that particular core only; it does not imply that the supplied core collection is complete. RRE records this restriction alongside the result.

The repository includes automated tests, command-line scripts, experiment protocols, source and data provenance, and GitHub Actions workflows. It is distributed under the MIT License. The project repository is publicly browsable and accepts issue reports and contributions.

## Research applications

RRE is being used to investigate the gap in the published bounds \(43 \leq R(5,5) \leq 46\) [@exoo1989; @angeltveit2026], with the current work focused on auditable fixed-core extensions and structured order-43 candidate families. The software has supported finite proof-checking campaigns, bounded Python/C++20 parity experiments, and restricted structured-family investigations. These applications are examples of the software's use, not claims that RRE has determined \(R(5,5)\) or established a new Ramsey bound.

## Limitations and scope

The reported fixed-core UNSAT results apply only to the 328 supplied representatives; no completeness theorem for the order-42 catalogue is claimed. The unrestricted order-43 multi-engine campaign ended inconclusively. PR #96 adds six proof-checked candidate-specific repair-neighbourhood exclusions, two UNKNOWN repair outcomes, four unattempted candidates, and a restricted two-block K44 UNSAT result [@rrepr96ledger]; none proves unrestricted K43 or K44 nonexistence. The three-block K43/K44 SAT campaigns returned UNKNOWN. Near-circulant perturbations and broader two-block constructions are future research directions, not established results.

The current literature interval remains 43 ≤ R(5,5) ≤ 46. RRE has not produced a verified K43 witness and has not solved R(5,5).

## Availability

The source repository, documentation, experiment reports, and evidence ledger are public at https://github.com/Nexora88/Ramsey-Research-Engine. A permanent versioned evidence release and Zenodo DOI have not yet been verified. The DOI field must be added only after Zenodo confirms a deposit of the exact release. Temporary Actions artifacts should not be treated as permanent archival records.

## Acknowledgements

The project uses and cites public Ramsey graph data and open-source SAT/SMT solvers and proof-checking tools. Their authors and maintainers retain credit for the original data, algorithms, and implementations. AI-assisted tools were used during software development for code drafting and debugging; the author is responsible for reviewing, testing, and interpreting the resulting work.

## References

