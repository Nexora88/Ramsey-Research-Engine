# Parallel Search and Checkpointing (Milestone 4)

## Work partitioning

The coordinator enumerates lexicographic edge-color prefixes of a fixed depth.
Each prefix defines a disjoint subtree of the deterministic DFS search from
Milestone 3. With color-swap symmetry enabled, the first edge is fixed red in
every task. The remaining prefix colors enumerate every subtree exactly once.
No graph-isomorphism equivalence is assumed.

Tasks run in separate worker processes. The coordinator collects every task
result and selects a candidate from the lowest-index successful task, making
the selected result independent of worker completion order. Every returned
candidate is checked again by the standard exact verifier before it is
exported as a certificate.

## Outcomes

- `found`: at least one partition found a candidate; the chosen candidate
  passed independent RRE verification.
- `exhausted`: every partition was exhausted without finding a candidate.
- `budget_exhausted`: at least one partition stopped at its node budget;
  the overall result is inconclusive, never UNSAT.

The node budget is per partition and includes assignments in the fixed prefix.
A task's completion is not inferred from a worker timeout. Worker exceptions
fail the run rather than being silently counted as exhausted.

## Checkpoint format and recovery

A checkpoint stores the exact search configuration and each completed
partition's status, counters, and candidate edges (if found). After each task,
the coordinator writes a complete new JSON document to a temporary file,
flushes it, and atomically replaces the previous checkpoint. A SHA-256 digest
detects accidental or uncoordinated edits. It is an integrity check, not a
digital signature or proof of authorship.

Resume requires an exact configuration match: vertex count, prefix depth,
per-task node budget, symmetry setting, and task count. Completed candidates
are reconstructed and independently verified before reuse. Incomplete tasks
are rerun. A checkpoint is not itself a mathematical proof certificate.

## CLI

Start or continue a parallel run:

```sh
rre parallel-search --vertices 20 --workers 4 --prefix-depth 2 \
  --node-limit-per-task 100000 --checkpoint rre-checkpoint.json \
  --output candidate.json --json
```

Resume with the same parameters:

```sh
rre parallel-search --vertices 20 --workers 4 --prefix-depth 2 \
  --node-limit-per-task 100000 --checkpoint rre-checkpoint.json \
  --resume --output candidate.json --json
```

The coordinator uses worker processes, not Python threads. This permits
multi-core execution for the Python search implementation. The best worker
count and prefix depth depend on machine memory and search-tree shape; neither
is assumed to improve performance universally.

## Limits and proof discipline

This milestone adds orchestration, not a new mathematical result. It does not
claim that large orders are now tractable, that every machine will scale
linearly, or that R(5,5) has been solved. A finite exhaustive result is valid
only when all partitions report exact exhaustion under the documented search
contract. Budget exhaustion, interruption, or infrastructure failure is
inconclusive. Parallelism changes execution, not the correctness conditions
or the independent verification standard.
