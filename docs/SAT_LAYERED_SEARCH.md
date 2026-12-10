# SAT-based layered core expansion

## Exact one-vertex reduction

For a fixed valid two-colouring of K_m, introduce exactly m Boolean variables
for the edges from the new vertex to the existing core. For each red K4 in the
core, add a clause requiring at least one of its four new incidences to be blue.
For each blue K4, add a clause requiring at least one new incidence to be red.
These constraints are necessary and sufficient to prevent every monochromatic
K5 that contains the new vertex; the source core must already be K5-free.

For K42 this creates 42 variables, not the 903 variables of an unrestricted
K43 edge-colouring. Formula identity is SHA-256 of exact DIMACS bytes,
including source hash and stable variable map.

## Evidence handling

- SAT is accepted only after reconstruction and independent full-graph K5
  validation.
- Solver UNSAT is returned as UNSAT_UNVERIFIED; an external proof checker
  must validate a proof against the exact DIMACS bytes before the ledger may
  record UNSAT_PROOF_VERIFIED.
- UNKNOWN and budget exhaustion are inconclusive.
- The formula proves only extension infeasibility for the supplied labelled
  core, not unrestricted K43 infeasibility.

## Canonicalization and ledger

The repository's existing nauty/Traces canonicalization supports vertex
relabeling and global colour swap through colour_policy="swap". It verifies
canonical outputs and duplicate mappings independently. This PR reuses that
implementation rather than adding a second canonicalizer.

The JSONL experiment ledger hashes source, formula, movable edges, solver and
version, and resource budget. Only validated SAT, proof-verified UNSAT, and
exhaustive completion suppress an identical rerun. UNKNOWN is retained as
history but never blocks a higher-budget experiment.

## Current limitations

This PR provides the exact one-layer SAT primitive and append-only experiment
ledger. It does not yet implement a multi-layer K20-K24 frontier scheduler,
automorphism-orbit model enumeration, proof production for every backend, or
a complete census of all possible cores.
