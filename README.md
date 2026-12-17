# Ramsey Research Engine (RRE)

**Researcher / project author:** Ahmet Eymen Bakraç.


A reproducible computational mathematics research platform for graph theory and Ramsey-number investigations.

**Current scope:** validated graph representation, exact monochromatic K5 verification, deterministic exact candidate search, strict graph6 decoding, JSON graph certificates, published witness catalogs, CLI, and optional C++20 acceleration.

RRE does not claim to have determined the exact value of R(5,5).

## Requirements

- Python 3.11+
- CMake 3.18+
- A C++20 compiler (optional native module)
- pip

## Install

    python -m pip install -e ".[dev]"

## CLI

    rre generate-random --vertices 20 --seed 42 --output sample.json
    rre inspect sample.json --json
    rre verify sample.json --json
    rre verify-catalog data/mckay_r55_42some.graph6 --json
    rre search --vertices 20 --node-limit 100000 --output candidate.json --json
    rre parallel-search --vertices 20 --workers 4 --prefix-depth 2 --checkpoint rre-checkpoint.json --json
    rre verify candidate.json --json
    python -m pip install -e ".[dev,solvers,research]"
    rre solve-sat --vertices 6 --output-dir runs --json
    rre solve-smt --vertices 6 --output-dir runs --json
    rre benchmark --json

The exact search uses deterministic edge-coloring backtracking and a documented
color-swap symmetry break. A budget stop is inconclusive (exit code 3), never
an UNSAT result. Parallel search partitions this exact tree across worker processes
and supports integrity-checked checkpoint/resume. See [Search Engine](docs/SEARCH_ENGINE.md)
and [Parallel Search](docs/PARALLEL_SEARCH.md) for algorithms and proof boundaries.

Exit code 2 from `rre verify` or `rre verify-catalog` means at least one
monochromatic K5 was found.

## Development

    python -m compileall -q rre tests
    python -m pytest
    ruff check .

See [Architecture](docs/ARCHITECTURE.md), [Mathematical Background](docs/MATHEMATICAL_BACKGROUND.md), [Experiment Protocol](docs/EXPERIMENT_PROTOCOL.md), [Proof Standard](docs/PROOF_STANDARD.md), [Search Engine](docs/SEARCH_ENGINE.md), [Parallel Search](docs/PARALLEL_SEARCH.md), [Solver Integration](docs/SOLVER_INTEGRATION.md), [Exoo witness](docs/EXOO_42_WITNESS.md), and [McKay catalog](docs/MCKAY_42_CATALOG.md).

## Mathematical decision ledger

Turn independently verified SAT witnesses and UNSAT proofs into explicit
Ramsey lower/upper bounds, without treating timeouts or unverified solver
statuses as mathematical conclusions:

```sh
rre decision-report --results results.json --json
```

See [Mathematical Decisions](docs/MATHEMATICAL_DECISIONS.md) for the input
schema, the exact evidence needed to establish 43 or 44, and the separate
requirements for proving the 42-vertex catalog complete.

## Research integrity

Heuristic search failure is not proof. Every graph certificate is strictly
parsed and its verification metadata is recomputed. External data, transport
mirrors, RRE implementations, and RRE claims are kept distinct.

A DRUP file exists only after an UNSAT run whose solver build emitted a proof. In that case, re-check it with `rre verify-drup --cnf runs/r55-N.cnf --proof runs/r55-N.drup --json` (replace `N` with the run's vertex count). A SAT run such as the six-vertex smoke test does not create a DRUP proof file.

## Cross-solver experiments

Run DFS, Glucose4 SAT, Z3 SMT, and cvc5 SMT in isolated processes on the same graph
order, with per-engine limits, sampled peak memory, and SHA-256 artifact
manifests:

```sh
rre compare --vertices 6 --output-dir runs/compare-6 \
  --dfs-node-limit 100000 --sat-conflict-budget 100000 \
  --smt-timeout-ms 30000 --wall-timeout-seconds 60 --json
```

See [the comparison protocol](docs/CROSS_SOLVER_COMPARISON.md) for the
interpretation of SAT/UNSAT, timeouts, resource budgets, and proof limits.

## R(5,5) order 43-46 research campaign

Run separate DFS/Glucose4/Z3/cvc5 experiments for the four open orders with
restartable campaign checkpoints and external proof checkers:

```sh
rre research-campaign --vertices 43 44 45 46 --output-dir runs/r55-43-46 \
  --dfs-node-limit 1000000 --sat-conflict-budget 10000000 \
  --smt-timeout-ms 300000 --wall-timeout-seconds 900 \
  --drat-trim-checker third_party/drat-trim/drat-trim \
  --carcara-checker third_party/carcara/target/release/carcara --json
```

Resume the same campaign with `--resume`. See
[the 43-46 campaign protocol](docs/RESEARCH_CAMPAIGN_43_46.md) for formula
sizes, proof boundaries, and interpretation of each order's results.

## Candidate-to-catalog audit

Compare every induced 42-vertex subgraph of a verified candidate with the
published McKay catalog and its complements:

```sh
python -m pip install -e ".[dev,research]"
rre compare-catalog --candidate candidate.json --json
```

Every positive isomorphism mapping is checked edge-by-edge by RRE. A no-match
result is limited to the supplied catalog and is not a proof of novelty or
catalog completeness. See
[the catalog audit protocol](docs/CATALOG_ISOMORPHISM_AUDIT.md).

## External DRUP/DRAT proof cross-check

For independent verification beyond RRE's own DRUP checker, build the pinned
DRAT-trim revision and run:

```sh
rre verify-drat-external --cnf runs/r55-43.cnf --proof runs/r55-43.drup \
  --checker third_party/drat-trim/drat-trim --timeout-seconds 3600 --json
```

The checker source commit and license are recorded in
`data/proof_checkers.yml`. The result is accepted only on a zero exit code
and DRAT-trim's explicit `s VERIFIED` line. See
[solver integration](docs/SOLVER_INTEGRATION.md).

## Proof-producing SMT path

The comparison and research-campaign commands include pinned cvc5 1.3.4
alongside DFS, Glucose4 and Z3. The automated public Actions campaign runs each
order (43, 44, 45, 46) independently on pushes to `main`, on manual dispatch,
and weekly. Each order gets a separate runner job and archived run artifacts.
The job restores its previous checkpoint cache and saves a new cache so a
subsequent run can resume completed work. cvc5 can emit Alethe proofs; independently
check them with the pinned Carcara adapter:

```sh
rre solve-cvc5 --vertices 43 --output-dir runs/cvc5-43 --json
rre verify-alethe --smt2 runs/cvc5-43/r55-43.smt2 \
  --proof runs/cvc5-43/r55-43.alethe \
  --checker third_party/carcara/target/release/carcara --json
```

A bare Z3 or cvc5 UNSAT status is not a proof. See
[solver integration](docs/SOLVER_INTEGRATION.md).

## Public research operations

See [CONTRIBUTING.md](CONTRIBUTING.md) for scientific contribution and provenance
rules and [Research Operations](docs/RESEARCH_OPERATIONS.md) for the public
Actions schedule, resource limits, checkpoint behavior, and artifact review.
The automated campaign records independent DRAT-trim and Carcara checks when
proof files are emitted. A solver's bare UNSAT result is never upgraded to a
mathematical proof; Z3 UNSAT remains uncertified in the current adapter.

## Published-construction audit

The repository includes an exhaustive audit of the K43 variation in Ge et al.,
*Study of Exoo's Lower Bound for Ramsey number R(5,5)*, Example 6.2. The audit
enumerates all 962,598 five-vertex subsets and records the full monochromatic-K5
tuples. See [the audit report](docs/GE_ET_AL_2022_EXAMPLE_6_2_AUDIT.md) and
reproduce it with `python scripts/audit_ge_2022_example_6_2.py`.

## Research evidence and publication

See the [evidence archive index](docs/EVIDENCE_ARCHIVE_INDEX.md) for verified Actions artifact IDs, source commits, SHA-256 digests, retention deadlines, and publication status. Detailed reports cover the [Exoo energy-12/13 5M benchmark](docs/EXOO_ENERGY12_13_5M_RESULTS.md), [C++20 native DFS benchmark](docs/CXX20_NATIVE_BENCHMARK.md), and [328 McKay fixed-core proofs](docs/MCKAY_328_FIXED_CORE_EXTENSION_REPORT.md). The complete digest list is in [EVIDENCE_ARCHIVE_SHA256SUMS.txt](docs/EVIDENCE_ARCHIVE_SHA256SUMS.txt).

The Ge et al. Example 6.2 counting audit is now included in [the audit report](docs/GE_ET_AL_2022_EXAMPLE_6_2_AUDIT.md). The manually dispatched [Archive verified research evidence](.github/workflows/archive-evidence-release.yml) workflow downloads the pinned Actions artifacts, checks every digest and proof manifest, and publishes a versioned GitHub Release. It refuses to overwrite an existing tag.

The order-43 five-engine campaign is documented in [R55_ORDER43_CAMPAIGN_47636792582.md](docs/R55_ORDER43_CAMPAIGN_47636792582.md); its workflow completed successfully, but every engine returned an inconclusive result.
