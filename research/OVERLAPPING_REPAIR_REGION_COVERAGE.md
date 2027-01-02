# Exact coverage of overlapping repair regions

## Mathematical target

A repair region is a subcube of the complete edge-colouring space. For a source
colouring (G_i) on (n) labelled vertices and movable set (M_i), every edge
whose two endpoints lie outside (M_i) is frozen to its colour in (G_i);
all remaining edges may vary. This is exactly the domain represented by the
candidate-local repair CNF, not a heuristic ball around a candidate.

Given regions (R_1,\ldots,R_k), the coverage question is:

> Does every K5-free red/blue colouring of (K_n) belong to at least one
> (R_i)?

The complement of the union is represented by adding, for each region, one
clause requiring at least one frozen edge to differ from that region. The
coverage formula is therefore:

- for every 5-set, a clause forbidding its ten edges from all being red;
- for every 5-set, a clause forbidding its ten edges from all being blue;
- for every region, one clause saying that at least one frozen edge differs.

If this formula is **UNSAT**, every K5-free colouring is in the union of the
regions. If it is **SAT**, the model is an explicit K5-free colouring outside
every supplied region and therefore a concrete coverage gap. If it is UNKNOWN,
no coverage conclusion is available.

## Critical logical distinction

A region-local UNSAT proof says that the region contains no K5-free colouring.
A union-coverage UNSAT proof says that all K5-free colourings would have to lie
inside the union. Together, independently checked local proofs plus an
independently checked global coverage proof would imply that no K5-free
colouring exists at that order. Neither kind of proof substitutes for the
other. Hash agreement alone is not proof verification.

## Initial implementation boundary

The implementation in `rre/repair_coverage.py` builds the exact CNF and
validates region membership. Its unit tests exhaustively check the small
formula semantics. The initial implementation is a formulation and test
milestone, not a claim that the 43-vertex coverage CNF has been solved.

For K43 there are 903 edge variables and 1,925,196 monochromatic-K5 clauses
before region exclusions. This is a substantial SAT instance. The next
engineering stages are:
1. import only candidate regions with source graph hashes and exact movable
   vertex sets;
2. require a fresh external DRAT-trim verification for every local UNSAT proof;
3. build the global complement-of-union formula with deterministic DIMACS
   ordering and a complete SHA-256 manifest;
4. run solver diversity with incremental budgets and checkpointed proof output;
5. if SAT, independently verify the witness and report exactly which regions
   it avoids; if UNSAT, verify the global DRAT proof externally;
6. refine the region family only from reproducible uncovered witnesses.

## Scope

The first coverage query is over **labelled** complete edge-colourings on the
specified vertex set. Isomorphism reduction, colour-complement symmetry, and
catalogue completeness are separate proof obligations. A catalogue of 328
known K42 representatives is not assumed to enumerate all K42 graphs.
