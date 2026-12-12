# Related Work and Verifiable Research Gaps

**Researcher:** Ahmet Eymen Bakraç  
**Project:** Ramsey Research Engine (RRE)

## Problem setting
Represent red edges by a simple graph G and blue edges by its complement. A valid order-n Ramsey(5,5) witness has no K5 in either graph. The project baseline is 43 ≤ R(5,5) ≤ 46; verify current primary literature and cite access dates before submission.

## McKay published graph data
Primary source: https://users.cecs.anu.edu.au/~bdm/data/ramsey.html  
Dataset: https://users.cecs.anu.edu.au/~bdm/data/r55_42some.g6

RRE stores 328 42-vertex representatives (47,888 bytes; SHA-256 067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb). Attribution and CC BY 4.0 licensing are recorded in docs/MCKAY_42_CATALOG.md. The transport mirror is distinguished from the upstream mathematical source.

RRE independently checks the supplied records and pins file identity. The source warns that additional graphs may exist; no completeness proof for the 328 records is claimed. A no-match against this finite list is not proof of novelty. Research direction: derive structural restrictions or a completeness argument for 42-vertex cores; separately test induced subgraphs and one-vertex extensions.

## Exoo constructions and K43 repair
Exoo constructions are published reference inputs, not RRE-originated discoveries. RRE records provenance, validates graph properties, and investigates specified modifications.

UNSAT for one fixed-edge repair neighbourhood excludes only that encoded neighbourhood, not all K43 graphs. Compact formulas must be proven equivalent to the corresponding full formula under the recorded assignments. Research direction: define candidate families through degree sequences, neighbourhood intersections, common K4 structure, automorphism orbits, and invariant-preserving switches before SAT.

## Ge et al. (2022), Example 6.2
PR #76 adds an independent adjacency-bitset enumerator. Its PR description records 1 red K5 and 11 blue K5, while the paper is reported to state 8 blue K5. PR #76 is open in the recorded project state. Treat this as a provisional reproducibility discrepancy, not an adjudicated paper error. Finish CI/proof checks, inspect exact input and vertex-label convention, reproduce with a third implementation or independent researcher, preserve discrepant tuples and input hash, then contact the authors neutrally.

## Angeltveit–McKay (2026), “R(5,5) ≤ 46”
Reference: https://doi.org/10.1002/jgt.70029, Journal of Graph Theory 112(3), 198–208 (2026).

RRE's exhaustive audit of the implemented excess identity covers 33,867 labelled simple graphs of orders 1–6 with no counterexample in that finite domain. This does not reproduce the paper's LP reductions, high-edge R(4,5,n) catalogues, dual certificates, pointed-graph selection, gluing argument, or complete upper-bound proof.

Research direction: obtain exact LP instances/certificates; rebuild a small tractable instance; verify primal and dual feasibility and objective values with exact arithmetic; isolate each reduction and gluing lemma. An incomplete reproduction is not evidence of a flaw.

## RRE-specific gaps
| Gap | Required evidence |
|---|---|
| K24 graph6 decode failure | Raw offending record, byte/line diagnostics, regression test, green rerun |
| McKay catalogue completeness | Independent completeness argument or restricted-scope wording |
| Candidate-family coverage | Formal family definition and completeness proof for that family |
| Solver UNKNOWN results | New formulation/resources or completed proof-producing run |
| SAT witness | Full graph reconstruction and independent K5 validation |
| UNSAT proof | Exact formula hash and independent DRAT/LRAT/Alethe checker |
| Duplicate experiments | Content-addressed registry and cache policy |

Final bibliography must include complete author lists, exact titles, venue, year, pages, DOI/URL, and access date. Verify metadata from publisher or primary author sources. Attribute datasets, solvers, canonicalizers, and proof checkers separately.
