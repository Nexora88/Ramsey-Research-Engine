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

## Complete model enumeration and checkpoints

`enumerate_extension_models` adds one blocking clause for every raw SAT
assignment, including assignments whose expanded graphs are isomorphic to an
earlier representative. Retained child graphs are deduplicated with nauty/
Traces under vertex relabelling and global colour swap. The model cap limits
unique retained children; reaching it returns `MODEL_LIMIT`, never exhaustive.

A checkpoint is atomically replaced after each model. It binds the exact
source graph and base CNF hashes, solver, proof mode, canonicalizer, blocking
clauses, and retained graph6 children. A larger-budget retry resumes from the
same formula checkpoint; a mismatched or corrupt checkpoint is rejected.

When the residual formula becomes UNSAT, the solver proof is returned with a
DIMACS file that includes all accumulated blocking clauses. DRAT-trim must
verify that exact DIMACS/proof pair. Only then can the ledger record
`MODEL_ENUMERATION_EXHAUSTIVE_PROOF_VERIFIED`.

## Canonical repair neighborhoods

`canonicalize_edge_set` returns the nauty canonical graph and an independently
verified input-to-canonical vertex bijection. It rewrites every movable edge
into canonical coordinates. For a one-vertex extension, the new vertex remains
the distinguished index m while the m core vertices are relabelled. The
experiment identity hashes the canonical graph, canonical order, exact
formula, canonical movable edges, solver/version, budget, task, and
canonicalization policy. Raw labelled source hashes remain provenance only,
so isomorphic labelled cores do not become separate experiment identities.


### Automorphism-safe movable-edge labels

A plain canonical labelling of an unmarked core is not enough to label a
selected repair neighborhood: an automorphism can move the selected vertices
while leaving the unmarked canonical graph unchanged. RRE therefore
canonicalizes a marked auxiliary graph. Each original vertex receives three
private leaves (identifying the original-vertex part); each movable vertex
receives an additional pendant path of length two. Nauty/Traces then
canonicalizes the core together with the selected movable-vertex class.
RRE independently verifies the source-to-canonical bijection and extracts
the core in that marked canonical order.

The current API intentionally accepts only two exact variable families:
all edges incident to the selected core vertices, or the incidence star from
those vertices to one distinguished appended vertex. Arbitrary edge subsets
are rejected rather than assigned potentially non-invariant labels. The
canonical record hash identifies the marked core, and the ledger also hashes
the explicit canonical movable-edge list.
