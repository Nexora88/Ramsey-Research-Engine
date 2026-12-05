# R(5,5) order 43-46 research campaign

This command runs four separate, reproducible order-specific experiments. It
does not assume that a result for one order decides another order.

## Start a campaign

```sh
python -m pip install -e ".[dev,solvers,research]"
rre research-campaign --vertices 43 44 45 46 \
  --output-dir runs/r55-43-46 \
  --dfs-node-limit 1000000 \
  --sat-conflict-budget 10000000 \
  --smt-timeout-ms 300000 \
  --wall-timeout-seconds 900 --proof-timeout-seconds 3600 \\
  --drat-trim-checker third_party/drat-trim/drat-trim \\
  --carcara-checker third_party/carcara/target/release/carcara --json
```

If the process or machine stops, resume with the exact same parameters and
`--resume`:

```sh
rre research-campaign --vertices 43 44 45 46 \
  --output-dir runs/r55-43-46 \
  --dfs-node-limit 1000000 \
  --sat-conflict-budget 10000000 \
  --smt-timeout-ms 300000 \
  --wall-timeout-seconds 900 --proof-timeout-seconds 3600 --resume \\
  --drat-trim-checker third_party/drat-trim/drat-trim \\
  --carcara-checker third_party/carcara/target/release/carcara --json
```

Each order is stored independently under `n43/run-001`, ..., `n46/run-001`.
Each order invokes the isolated DFS/Glucose4/Z3/cvc5 comparison harness. The campaign
checkpoint is atomically updated after each order. A completed order is reused
only if its comparison manifest still matches the recorded SHA-256. An
interrupted attempt is preserved; resume creates a new numbered attempt
instead of trusting partial files.

## Formula scale

The current edge-variable encoding has C(n,2) Boolean variables and
2*C(n,5) clauses:

| Order | Edge variables | Monochromatic-K5 clauses |
|---:|---:|---:|
| 43 | 903 | 1,925,196 |
| 44 | 946 | 2,172,016 |
| 45 | 990 | 2,443,518 |
| 46 | 1,035 | 2,741,508 |

These counts describe the encoding, not whether a solver can finish. Actual
memory and runtime depend on solver internals, hardware, parameters, and
preprocessing. The campaign deliberately records timeouts and resource
limits as inconclusive.

## Mathematical interpretation

- A verified K_n two-coloring with no monochromatic K5 proves
  R(5,5) >= n+1. A verified K45 candidate, combined with the published
  upper bound R(5,5) <= 46, would establish R(5,5) = 46.
- A complete exact exhaustion at n=43 would establish R(5,5) <= 43; together
  with the known lower bound 43 this would establish R(5,5) = 43.
- A Glucose4 UNSAT result counts as certified only when its DRUP artifact
  passes both RRE's checker and external DRAT-trim. Windows builds may not
  emit the proof stream; those statuses remain uncertified.
- cvc5 UNSAT counts as certified only when its Alethe artifact is accepted by
  pinned Carcara against the exact SMT-LIB2 input.
- Z3 UNSAT remains a solver result only; no independently checked proof
  artifact is currently attached to Z3.
- DFS `budget_exhausted`, SAT `unknown`, Z3/cvc5 `unknown`, a process timeout,
  crash, or memory limit is inconclusive.
- A K46 candidate would conflict with the published upper bound and must be
  treated as a likely implementation, encoding, or provenance error until
  independently resolved.

## What each order can establish

Each statement below requires either a graph candidate independently verified
by RRE or a complete UNSAT proof checked by the required independent proof
checker. A solver status by itself does not trigger any of these implications.

| Order | Verified SAT candidate implies | Independently certified UNSAT implies |
|---:|---|---|
| 43 | R(5,5) >= 44 | R(5,5) <= 43; with the known lower bound 43, exact value 43 |
| 44 | R(5,5) >= 45 | R(5,5) <= 44; if order 43 is SAT, exact value 44 |
| 45 | R(5,5) >= 46; with published upper bound 46, exact value 46 | R(5,5) <= 45; further evidence is needed to determine 43, 44 or 45 |
| 46 | Contradicts the published upper bound 46; stop and audit the data, encoding and verifier | Consistent with the known upper bound, but does not improve it |

A candidate at order n gives a lower bound R(5,5) >= n+1. A certified
UNSAT result at order n gives an upper bound R(5,5) <= n. The implication
from order 44 UNSAT to an exact value therefore requires a verified order-43
candidate; the implication from order 45 SAT uses the published upper bound.
The four experiments must not be conflated.

## Catalog and provenance

The current imported 42-vertex reference catalog is McKay's published
`r55_42some.g6` data set, mirrored with a pinned commit and recorded source
hash in `data/mckay_r55_42some.yml`. The source page explicitly warns that
its list may not be complete. When a solver or DFS finds a candidate, the campaign extracts each distinct
candidate graph and checks every induced 42-vertex subgraph against the stored
catalog and its complements. Degree sequence, edge count and triangle count
are rejection filters; exact positive matches use pinned NetworkX VF2, and
RRE independently checks the returned vertex bijection edge-by-edge. The
campaign records the catalog file/provenance hashes and a sample of mappings.
A missing match still does not prove novelty because the published catalog is
not claimed complete.

A candidate certificate, solver agreement, or campaign completion is not by
itself proof that R(5,5) has been solved. All mathematical claims require the
reproducible evidence and independent verification standard in
[PROOF_STANDARD.md](PROOF_STANDARD.md).


## Public automation

The GitHub Actions workflow runs this campaign as four separate order jobs
after updates to main, on manual dispatch, and weekly. It caps concurrency at
two jobs, uses a 75-minute per-order job budget, and preserves per-order
checkpoint/output directories in Actions cache. Each run uploads raw
manifests, solver outputs, proof artifacts and independent proof-check records
as a 30-day artifact. See
[Research Operations](RESEARCH_OPERATIONS.md) for cache and artifact handling.
