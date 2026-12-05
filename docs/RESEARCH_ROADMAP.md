# Research Roadmap

This roadmap prioritizes correctness and independently checkable evidence over
premature scale or claims.

## Stage 0 — Trusted core (merged)

- Immutable graph representation and exact monochromatic K5 verifier.
- Strict graph certificate parsing and recomputation.
- Windows/Linux CI and exhaustive differential verification on all labeled
  six-vertex graphs.

## Stage 1 — Published reference data (merged)

- Attributed Exoo lower-bound witness.
- Attributed McKay 42-vertex reference catalog.
- Explicit limits: a catalog is not complete merely because every supplied
  record verifies.

## Stage 2 — Solver-independent constraint layer (in progress)

- Deterministic DIMACS encoding for the R(5,5) coloring constraints.
- Independent truth-table comparison on all labeled five-vertex graphs.
- Exact formula counts and SHA-256 identity.
- Next: SAT assignment parser and graph reconstruction; then proof-producing
  UNSAT solver integration with an independent DRAT/LRAT checker.

## Stage 3 — Reproducible search and evidence

- Versioned experiment manifests with seeds, source commit, environment,
  input/output hashes, elapsed time, and exit status.
- Candidate search separated from exact verification.
- Never classify timeout or heuristic failure as UNSAT.

## Stage 4 — Mathematical investigation

- Establish encoding equivalence and solver correctness assumptions.
- Search for new constructions only with reproducible parameters and
  independent verification.
- Any proposed lower/upper-bound improvement requires a public, independently
  checkable certificate and expert review.
- Do not state that R(5,5) is solved unless a complete proof closes the gap.
