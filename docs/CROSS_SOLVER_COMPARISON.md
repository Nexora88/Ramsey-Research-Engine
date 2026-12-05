# Cross-solver comparison runs

RRE can run the current DFS, Glucose4 SAT adapter, and Z3 SMT adapter on the
same complete-graph order in separate operating-system processes.

## Example

```sh
python -m pip install -e ".[dev,solvers]"
rre compare --vertices 6 --output-dir runs/compare-6 \
  --dfs-node-limit 100000 --sat-conflict-budget 100000 \
  --smt-timeout-ms 30000 --wall-timeout-seconds 60 --json
```

The output directory must be absent or empty. Each engine gets a separate
subdirectory, its own process, a wall-clock watchdog, and sampled peak RSS.
The DFS node budget, Glucose conflict budget, Z3 timeout, and outer wall-clock
timeout are different limits and are recorded separately. A wall-clock timeout
terminates only that engine's child process and is recorded as inconclusive.

Each subdirectory preserves stdout/stderr and generated formula/model/proof
files. The top-level `comparison.manifest.json` records the exact commands,
source revision, runtime environment, statuses, elapsed times, sampled memory,
and SHA-256 hashes of generated artifacts. SAT models are checked by the
solver adapters and the exact graph verifier. DFS candidates are checked by
the normal RRE search command before a certificate is written.

## Interpreting results

- DFS `found` and solver `sat` normalize to SAT.
- DFS `exhausted` and solver `unsat` normalize to UNSAT.
- DFS `budget_exhausted`, solver `unknown`, process timeout, or a crash
  normalize to unknown/inconclusive.
- `cross_solver_consistent` is reported only when at least two engines return
  definitive statuses. It is false if any definitive statuses disagree.
- Agreement is a diagnostic, not a proof. In particular, SAT solver UNSAT
  requires a separately verified proof artifact; Z3 currently supplies no
  independently checked UNSAT certificate in this adapter.

The harness does not guarantee that the algorithms use identical internal
search heuristics or resource accounting. Use the per-engine manifests for
solver-reported metrics and the outer manifest for process-level wall time and
RSS. Do not compare a DFS node budget directly to a SAT conflict budget.

The initial supported use is controlled benchmarking and small-instance
cross-checking. Large orders require explicit resource limits and a separate
research campaign manifest. No run by itself establishes the exact value of
R(5,5).
