# Compact Exoo K43 repair CNF

## Purpose

The energy-12 and energy-13 Exoo seeds contain monochromatic K5 violations.
The earlier targeted-repair runner identified the union of all vertices in
those violations and freed every incident edge. It still passed all 903 K43
edge variables and about 1.925 million clauses to each solver, adding unit
clauses for fixed edges.

This implementation substitutes fixed edge colours directly into each K5
constraint. Only edges incident to the selected movable vertices remain SAT
variables. A red K5 clause is emitted only when every fixed edge in that
five-set is red; a blue K5 clause is emitted only when every fixed edge is
blue. Five-sets already blocked by both fixed colours need no clause.

## Exactness

For a fixed source graph and movable vertex set, the compact CNF is exactly
equivalent to the unrestricted K43 K5-avoidance CNF conjoined with unit
assignments fixing every non-movable edge to its source colour.

The test suite exhaustively checks this equivalence over all assignments of a
small six-variable example. The builder also rejects any movable set that
leaves a monochromatic K5 entirely in the fixed induced subgraph.

A SAT model is expanded back to all 903 graph edges and independently checked
with RRE's graph verifier. An UNSAT proof is checked against the exact compact
DIMACS bytes with DRAT-trim. A verified UNSAT result excludes only this
candidate-specific fixed-edge repair neighbourhood, not unrestricted K43.

## Experiment protocol

- Keep the original seed graph SHA-256 and full violation list.
- Record movable vertices, variable-edge map, fixed red/blue edges, CNF SHA-256,
  variable/clause counts, solver versions, conflicts, wall time and RSS.
- Run Glucose4, CaDiCaL and Kissat on identical DIMACS bytes.
- Accept SAT only after full-graph verification.
- Accept UNSAT only after independent DRAT-trim verification.
- Treat UNKNOWN, timeout and backend errors as inconclusive.
