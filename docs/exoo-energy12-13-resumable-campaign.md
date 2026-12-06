# Exoo energy-12/13 targeted repair campaign

This campaign tests the two archived 43-vertex Exoo seed colourings with one shared
CNF per seed and three solver backends: Glucose4, CaDiCaL 1.9.5, and Kissat 4.0.4.

## Research budget

A push to the dedicated research branch or a manually dispatched run defaults to:

- 5,000,000 conflicts per solver and seed
- 3,600 seconds wall-clock limit per solver and seed
- a 360-minute GitHub Actions job limit

Pull-request validation deliberately retains the small 100,000-conflict / 900-second
pilot budget. The larger experiment is started by pushing the dedicated research branch or explicitly with `workflow_dispatch`. Energy 12 and energy 13 run as separate parallel jobs, each running the three solvers sequentially; this keeps the one-hour per-solver timeout within the six-hour Actions job ceiling.

## Checkpoint and restart semantics

The runner atomically writes `campaign.checkpoint.json` after each completed
solver/seed unit. The workflow caches the run directory and restores it on a retry
of the same commit. Completed units are reused only when the solver versions,
conflict budget, timeout, and generated CNF hashes match.

This is a solver-boundary checkpoint, not a serialization of a solver's internal
search state. If a runner stops while a solver is active, that one in-flight solver
call starts again from the beginning; already completed solver/seed units remain
preserved. A changed budget requires a fresh output directory/run rather than
silently mixing evidence from different budgets.

## Evidence rules

- All three solvers must use the same CNF hash for a given seed.
- SAT is accepted only after complete CNF/fixed-edge checks and RRE's full graph
  verifier reports a valid 43-vertex colouring.
- UNSAT is accepted only when a nonempty proof is independently accepted by the
  pinned DRAT-trim checker.
- UNKNOWN and timeout are inconclusive outcomes, not solver/backend failures.
- A certified UNSAT result excludes only the seed-specific constrained repair
  neighbourhood encoded by that CNF; it is not an unrestricted K43 UNSAT proof.
- The report, input CNFs, violation sets, models/proofs, and SHA-256 manifest are
  retained as a per-seed Actions artifact.

No result from this targeted neighbourhood alone can establish the value of
R(5,5).
