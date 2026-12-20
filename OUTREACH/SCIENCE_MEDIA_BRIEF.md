# Science Media Brief — Ramsey Research Engine

## A computational mathematics research project, not a claimed solution

The Ramsey Research Engine (RRE) is an open-source computational research project investigating the classical two-colour Ramsey number R(5,5). It combines graph algorithms, SAT/SMT solving, independent graph validation, proof-certificate workflows, and reproducible experiment records.

**Project repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**Researcher / software author:** Ahmet Eymen Bakraç  
**ORCID:** https://orcid.org/0009-0009-9921-7990  
**Research status:** Independent research; software-and-methods manuscript is a working draft and has not been peer reviewed.

## The mathematical question

R(5,5) is the smallest number of vertices that guarantees a monochromatic complete graph on five vertices in every red/blue colouring of the edges of a complete graph. The established interval used by this project is:

43 ≤ R(5,5) ≤ 46.

RRE has not established the exact value and does not claim to have solved the problem. Its immediate computational objective is to search for, and independently validate, a 43-vertex colouring with no monochromatic K5. Such a witness would prove the lower bound R(5,5) ≥ 44, not the exact value.

## What makes the project reportable

The project is built around reproducibility and explicit evidence limits:

- Candidate graph witnesses must be reconstructed and independently checked for monochromatic K5 in both colours.
- UNSAT claims require the exact encoded formula and an independently checked proof certificate.
- Fixed-core exclusions are limited to the supplied catalogue and the precise extension problem encoded.
- Timeouts, UNKNOWN results, and exhausted computational budgets are not treated as mathematical conclusions.
- Source versions, parameters, outputs, and hashes are recorded so experiments can be audited.

## What independent experts can contribute

The project welcomes external mathematical review, verification of computational claims, alternative SAT encodings, literature corrections, and collaboration on Ramsey graph structure.

## Suggested interview angle

How can a small independent research project use graph theory, SAT solvers, and proof certificates to investigate a famous open combinatorics problem—while carefully distinguishing computational progress from a mathematical proof?

## Important editorial note

Please do not describe RRE as having solved R(5,5), discovered its exact value, or disproved published results. Any such statement would exceed the project's verified claims. The current story is the development of an auditable research platform and the search strategy it enables.
