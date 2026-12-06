# AI-guided exact K43: exhaustive cube-and-conquer

This experiment targets the **unrestricted** 43-vertex Ramsey CNF:

- 903 Boolean edge variables;
- 1,925,196 monochromatic-K5 clauses;
- no regularity, circulant, block, or fixed-core restrictions;
- no symmetry-breaking clauses.

Run on Linux with the pinned research dependencies and DRAT-trim:

```sh
python -m pip install -e ".[dev,solvers,research]"
python scripts/run_ai_guided_k43.py \
  --cube-depth 4 \
  --conflict-budget-per-cube 100000000 \
  --drat-trim-checker third_party/drat-trim/drat-trim
```

## Guidance is not a restriction

The initial split-variable ranking is a deterministic data-guided heuristic
from McKay source record 1. It counts 5-sets with nine edges of one colour
and one minority edge, then ranks the minority edge variables. Variables
incident to the new 43rd vertex inherit endpoint-average pressure. The seed
labels provide only a search-order prior; no edge is fixed by the seed and
no CNF clause is removed. The ranking is not a trained neural model and
makes no claim to predict SAT/UNSAT.

## Proof-preserving partition

The top d distinct variables are split into all 2^d Boolean assignments.
These cubes are pairwise disjoint and cover every assignment of the
unrestricted formula. Each cube is solved against the complete base CNF plus
its explicit unit clauses.

- Any SAT cube must yield a complete assignment checked against the base CNF
  and a full K43 graph independently checked by RRE.
- Every UNSAT cube must have an internally checked DRUP trace and pass the
  external DRAT-trim checker against the exact cube CNF.
- Global UNSAT is reported only when all 2^d cubes have externally verified
  proofs. Missing proof, timeout, UNKNOWN, budget exhaustion, or failed
  checking leaves the global result UNKNOWN.

Checkpoints are atomically saved after each cube. Resume preserves terminal
verified cubes and retries incomplete cubes. The run records source core hash,
split variables, per-cube units, solver budgets, peak RSS, CNF/proof hashes,
and the final interpretation.

This is a new exact search strategy, not a promise of a fast answer. UNSAT
proof production may be extremely expensive. A verified unrestricted K43
SAT witness would establish R(5,5) >= 44. A fully certified UNSAT partition
would establish R(5,5) <= 43; with the known lower bound 43, that would settle
R(5,5)=43. Solver status alone never changes the mathematical interval.


## GitHub Actions pilot

The research branch runs the same four-variable (16-cube) pilot on push. A manual dispatch may override the cube depth and per-cube conflict budget; push-triggered runs use depth 4 and 100,000,000 conflicts per cube.


## SAT/UNSAT control-flow regression tests

The unit suite exercises the runner's SAT witness path, the complete all-cubes externally
verified UNSAT path, and the fail-closed behavior when an external proof check rejects a
cube. These tests use controlled solver/checker doubles to validate campaign-state logic;
they do not substitute for the live K43 campaign or its real proof artifacts.
