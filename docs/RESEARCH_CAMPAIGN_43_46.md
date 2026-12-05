# R(5,5) order 43-46 research campaign

This command runs four separate, reproducible order-specific experiments. It
does not assume that a result for one order decides another order.

## Start a campaign

```sh
python -m pip install -e ".[dev,solvers]"
rre research-campaign --vertices 43 44 45 46 \
  --output-dir runs/r55-43-46 \
  --dfs-node-limit 1000000 \
  --sat-conflict-budget 10000000 \
  --smt-timeout-ms 300000 \
  --wall-timeout-seconds 900 --json
```

If the process or machine stops, resume with the exact same parameters and
`--resume`:

```sh
rre research-campaign --vertices 43 44 45 46 \
  --output-dir runs/r55-43-46 \
  --dfs-node-limit 1000000 \
  --sat-conflict-budget 10000000 \
  --smt-timeout-ms 300000 \
  --wall-timeout-seconds 900 --resume --json
```

Each order is stored independently under `n43/run-001`, ..., `n46/run-001`.
Each order invokes the isolated DFS/SAT/SMT comparison harness. The campaign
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
- A Glucose4 UNSAT result counts as a certified result only when its DRUP
  artifact passes RRE's checker and a separate external checker. A bare
  solver UNSAT status is not a mathematical proof.
- Z3 UNSAT currently has no independently checked proof artifact in RRE.
- DFS `budget_exhausted`, SAT `unknown`, SMT `unknown`, a process timeout,
  crash, or memory limit is inconclusive.
- A K46 candidate would conflict with the published upper bound and must be
  treated as a likely implementation, encoding, or provenance error until
  independently resolved.

## Catalog and provenance

The current imported 42-vertex reference catalog is McKay's published
`r55_42some.g6` data set, mirrored with a pinned commit and recorded source
hash in `data/mckay_r55_42some.yml`. The source page explicitly warns that
its list may not be complete. The campaign preserves candidate graph
certificates and hashes; it does not infer novelty merely because a candidate
is absent from that 42-vertex file. Exact isomorphism comparison against
published catalogs is a separate audit step.

A candidate certificate, solver agreement, or campaign completion is not by
itself proof that R(5,5) has been solved. All mathematical claims require the
reproducible evidence and independent verification standard in
[PROOF_STANDARD.md](PROOF_STANDARD.md).
