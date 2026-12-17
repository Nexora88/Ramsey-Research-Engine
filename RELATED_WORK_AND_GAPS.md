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

A cross-check of the public Ramsey Graph Repository (https://www.ramseygraphs.org/cell/5/5) lists 656 order-42 (5,5)-graphs. This count is consistent with taking the 328 supplied records together with their 328 colour-complements. RRE has verified the 656 oriented input records but has not yet independently established a one-to-one isomorphism-class match to the repository's 656 entries or proved that either listing is exhaustive. Do not infer completeness from equal counts.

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


## Small exact reproduction added 2026-12-13
The repository now includes `scripts/reproduce_angeltveit_mckay_toy.py`, tests, and `ANGELTVEIT_MCKAY_TOY_REPRODUCTION.md`. It checks the four local degree-class excess lower bounds with exact rational arithmetic and enumerates a toy pointed-graph gluing instance. This is a deliberately small pedagogical subproblem, not a reproduction of the paper's complete LP, catalogues, or proof-producing computations.


## External research audit — 2026-12-13

### Ramsey Graph Repository and catalogue scope

The public Ramsey Graph Repository lists 656 known order-42 (5,5)-graphs and states that these are 328 complementary pairs; it describes the claim that all such graphs have been found as conjectural, not proved. RRE's 328-record source file is therefore treated as a set of complement representatives, not a complete catalogue. The colour-complement map preserves K5-freeness and the one-vertex extension predicate: complement the core and reverse all 42 new-edge colours. Thus a representative and its complement have equivalent extension satisfiability. This symmetry justifies one extension instance per complement pair, conditional on the representative-pair mapping being correct; it does not establish catalogue completeness.

### Independent two-edge-toggle and automorphism study

The public repository `wustep/maths` (MIT licence, copyright Stephen Wu, 2026) reports:
- a two-edge-toggle scan over 242,870,880 unordered edge pairs around 656 known order-42 colourings;
- 11,136 valid final toggle endpoints, each subjected to a one-vertex extension DFS;
- DRAT-certified restrictions for several prime-order automorphism classes.

RRE has inspected the public source and README but has not independently reproduced these full computations or verified their certificate set. The 11,136 figure is a count of toggle endpoints/pairs in the author's report, not assumed to be 11,136 distinct isomorphism classes. The extension DFS appears to use the K4 clauses and the necessary degree bound for the new vertex; this is a relaxation of the full extension constraints, so an exhaustive UNSAT result can still be a sound exclusion, but the run, parser limits, and every proof/scope assumption need independent audit. Do not import the reported exclusions into RRE's verified-results ledger yet. If code is adapted, retain the MIT notice and clearly distinguish reimplementation from copied code.

### Circulant family

A separate public project reported an exhaustive order-43 circulant scan. RRE has now independently completed its own C++20 census over all 1,048,576 colour-complement representatives and generated one monochromatic K5 witness for every one of the 646,646 degree-feasible representatives. A separate Python checker verified the exact colour of all ten edges in each witness and complete mask coverage. Result: no K43 witness exists in the undirected circulant family. The certificate CSV SHA-256 is `3eb6efb17a964b56cd1a83222bf4ac339ec232b576a0e4c24494f57b8d24a93a`. This is an RRE local result with an independent checker; the branch-specific GitHub Actions run has not yet been observed. It is not a result about non-circulant graphs.

### Reddit search

Reddit searches for R(5,5), K43, and 43-vertex Ramsey graphs did not reveal a new independently checkable mathematical result. Older discussions are informal context only and are not used as evidence or as a basis for a mathematical claim.

### Priority after filtering

1. Do not repeat the six DRAT-verified hitting-set neighbourhoods from the archived 12-candidate run.
2. Reproduce the independent two-edge-toggle family from a clean RRE implementation, with exact endpoint deduplication, full K5 verification, and explicit proof-scope accounting.
3. Independently verify the external automorphism-class DRAT certificates before using them to prune any RRE search.
4. The circulant family is already exhausted; do not spend further search budget sampling random circulant seeds.
5. Continue the mathematical catalogue-completeness problem separately from the extension campaign.
