# McKay 42-vertex catalog expansion and discovery plan

## Objective

Build a reproducible pipeline that (1) audits the published 42-vertex
Ramsey(5,5) witness corpus, (2) searches for additional valid 42-vertex
two-colourings, (3) removes isomorphic duplicates, and (4) tests every
accepted new core for one-vertex extensions to order 43.

This is a research plan and implementation contract. It does not claim that
new graphs have already been found, that the published corpus is complete,
or that R(5,5) has been determined. The established interval remains
`43 <= R(5,5) <= 46`.

## Source and terminology

Primary source: Brendan D. McKay, *Combinatorial Data*,
<https://users.cecs.anu.edu.au/~bdm/data/ramsey.html>.

Upstream file: <https://users.cecs.anu.edu.au/~bdm/data/r55_42some.g6>.

The source describes 656 known graphs and says that the file
`r55_42some.g6` contains 328 of them, with the other 328 being their colour
complements. The page also cautions that more graphs may exist. Accordingly:

- “328 source representatives” means the exact records in the published file.
- “656 oriented colourings” means those records plus their colour complements.
- Complement pairs are one equivalence class if colour interchange is factored
  out; do not describe the 656 as 656 complement-distinct classes.
- The 328-record source is a known-witness corpus, not a completeness theorem.

The repository already has `rre verify-catalog` and
`rre compare-catalog`. The stage-1 audit implementation is in
`rre/catalog_audit.py`, with the runnable entry point
`scripts/audit_mckay_catalog.py` and focused tests in
`tests/test_catalog_audit.py`. It reuses the repository graph model and strict
graph6 decoder, cross-checks a separately implemented verifier against RRE,
and emits the 656-row CSV, oriented graph6 file, and SHA-256 manifest.
The source file is pinned to 47,888 bytes and SHA-256
`067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb`.

## Stage 1 — Exhaustively audit the existing source corpus

### Required work

1. Retrieve the upstream graph6 file and retain the exact source URL, retrieval
   timestamp, byte count, record count, and SHA-256. Keep transport mirrors
   separate from the mathematical source and document any mirror used.
2. Strictly parse every graph6 record. Reject malformed rows, duplicate
   encodings, unexpected vertex orders, truncation, or trailing junk.
3. For each of the 328 records, independently recompute:
   - order exactly 42;
   - edge count and degree sequence;
   - absence of a red K5;
   - absence of a blue K5 (equivalently an independent K5 in the red graph).
4. Generate each colour complement and re-run the checks. Verify that
   complementing twice recovers the original graph and that colour swapping
   preserves the K5-free property.
5. Produce a deterministic 656-row machine-readable inventory with source
   record ID, orientation (source/complement), graph6 encoding, order, edge
   count, degree sequence and histogram, labelled-graph SHA-256, and verifier outcome.
6. Record both the 328 source rows and 656 oriented rows explicitly; retain
   complement-pair IDs so downstream reports do not double-count them.

### Acceptance criteria

- Exactly 328 source records and 656 oriented records are accounted for.
- Every row has order 42 and passes both monochromatic-K5 checks.
- All source bytes and generated inventory files have reproducible SHA-256
  manifests.
- An independent test implementation cross-checks the RRE verifier on all
  656 rows; disagreement is a hard failure.
- The report explicitly states that this audit validates the supplied corpus,
  not its completeness.

## Stage 2 — Discover additional valid 42-vertex colourings

### Candidate-generation strategies

Implement deterministic, seed-recorded candidate generators as separate
strategies so their outputs can be compared and reproduced:

- **Switching:** perform documented vertex/edge switching operations, then
  retain only candidates that pass the exact full-graph verifier.
- **Small mutations:** apply bounded one-edge and multi-edge colour changes
  around known representatives, using incremental K5 counts only as a
  search accelerator.
- **Local search:** use conflict-directed repair, simulated annealing, or
  another explicitly budgeted objective to reduce monochromatic K5
  violations. A candidate is accepted only at exactly zero violations.

Every candidate must be rechecked from scratch by the exact verifier before
it enters the candidate store. Incremental scores, heuristics, and solver
statuses are never certificates.

### Reproducibility requirements

Persist generator name/version, source core, seed, operation sequence or
checkpoint, resource limits, candidate graph6 bytes, SHA-256, exact
verification report, and run/artifact identifiers. Use bounded runs and
restartable checkpoints. Record failed, rejected, UNKNOWN, timeout, and
budget-exhausted attempts rather than silently dropping them.

### Acceptance criteria

- Every stored candidate is a strict 42-vertex graph6 record.
- Every accepted candidate passes an independent full K5/independent-K5
  verifier.
- Candidate provenance is sufficient to regenerate or retrieve the exact
  graph.
- Search failure or a finite run with no new candidate is reported as
  inconclusive, not evidence that no further graphs exist.

## Stage 3 — Remove isomorphic duplicates rigorously

1. Canonicalize each accepted candidate with a pinned, recorded version of
   nauty/Traces (or another documented canonical-labeling implementation).
2. Canonicalize both colour orientations under the declared equivalence
   policy. Keep two policies distinct:
   - labelled graph isomorphism without colour swap;
   - isomorphism allowing global colour interchange.
3. Deduplicate against all 328 source representatives, their complements,
   and every previously accepted candidate.
4. Treat hashes/fingerprints as lookup accelerators only. Confirm equality
   using canonical forms and, for reported matches, verify the returned
   vertex bijection edge-by-edge with RRE.
5. Preserve the original labelled graph, canonical graph6 form, mapping,
   canonicalizer version, and equivalence policy in the record.

### Acceptance criteria

- No candidate is called “new” based only on a different graph6 string,
  edge ordering, or hash.
- Every duplicate decision has a reproducible canonicalization record.
- Every positive isomorphism mapping is independently checked.
- Reports state whether colour complementation is included in the
  equivalence relation.

## Stage 4 — Test every new core for extension to 43 vertices

For each genuinely new, independently verified 42-vertex core:

1. Construct the exact one-vertex extension SAT encoding using the existing
   RRE fixed-core extension machinery. Do not add unproved structural
   restrictions or symmetry constraints.
2. Pin the core graph hash, CNF hash, variable/clause counts, encoder
   revision, solver versions, resource limits, and complete command lines.
3. Run the configured SAT solver portfolio with restartable per-solver
   checkpoints.
4. For SAT, extract the 43-vertex colouring and independently verify all
   monochromatic K5s with the full RRE verifier. Also classify its 42-vertex
   induced subgraphs against the supplied corpus and newly discovered
   canonical representatives.
5. For UNSAT, retain the complete proof and require independent DRAT-trim
   verification, including the checker's explicit success marker.
6. Record UNKNOWN, timeout, crash, resource exhaustion, missing proof, and
   failed proof checking as inconclusive. Never convert these to UNSAT.

### Interpretation boundary

A verified UNSAT result excludes extensions of that particular fixed core
under the exact encoding. Even 656/656 fixed-core UNSAT results do not prove
that no K43 colouring exists unless the underlying 42-vertex catalogue has
been proved complete. A verified K43 SAT witness would establish
R(5,5) >= 44; it would not by itself determine the exact Ramsey number.

## Cross-cutting engineering and scientific safeguards

- Keep the source corpus, generated candidates, canonical representatives,
  extension formulas, solver logs, certificates, and proof-checker outputs
  in separate, hash-linked artifacts.
- Pin external tools and record their versions, licenses, and source commits.
- Add unit tests for graph6 parsing, complement involution, K5 verification,
  canonicalization, mapping verification, CNF construction, and proof status
  classification.
- Add small exhaustive regression cases where expected outcomes are known.
- Make CI run deterministic validation and small smoke tests; keep long
  discovery/solver campaigns in explicitly budgeted workflows.
- Never infer catalogue completeness from a stable candidate count, a
  heuristic search plateau, or UNSAT results for only known cores.

## Proposed implementation sequence

1. Land the source-corpus audit and 656-row inventory first.
2. Land canonicalization/deduplication and cross-checks before large-scale
   candidate generation, so search output cannot be inflated by relabellings.
3. Add one bounded switching/mutation pilot and publish its complete
   provenance, including zero-yield outcomes.
4. Add local-search generators only after the candidate store and verifier
   contracts are stable.
5. Add the per-new-core 42-to-43 SAT/proof campaign, then aggregate results
   into the mathematical decision ledger.

Each stage should be independently reviewable and mergeable. A green CI run
means the implementation checks passed; it is not a mathematical discovery.
