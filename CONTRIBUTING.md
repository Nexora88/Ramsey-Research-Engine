# Contributing to RRE

RRE is a public computational-mathematics research project. Contributions must
preserve mathematical correctness, attribution, and reproducibility.

## Scientific integrity

1. Never describe a published graph, algorithm, data set, bound, or proof as an
   RRE discovery. Clearly distinguish prior work, external reference inputs,
   transport mirrors, RRE-owned implementations, and new RRE claims.
2. Record every external input in a provenance file: author/institution,
   publication or dataset title, canonical source URL, DOI or stable identifier,
   version/revision, retrieval or mirror details, license/attribution, byte
   length, and SHA-256. Do not claim direct retrieval or byte identity unless
   checked.
3. Exoo's 42-vertex graph and McKay's 42-vertex catalog are reference inputs,
   not RRE discoveries. A mirror is transport only, never mathematical
   authority. The McKay catalog is not claimed complete.
4. A timeout, crash, memory limit, conflict budget, unknown status, or
   incomplete search is inconclusive. Never relabel it UNSAT or exhaustive.
5. A solver's bare UNSAT output is not a mathematical proof. Record the exact
   formula hash, solver/version/options, proof bytes/hash, independent checker
   version/commit/binary hash, exit status, and checker output.
6. A SAT model must be checked against the complete Boolean formula and then
   decoded and independently checked as a graph for both red and blue K5.
7. Any new bound or exact-value claim requires a reproducible artifact,
   independent verification, clear assumptions, and review of the encoding.
   Solver agreement alone is not independent mathematical proof.

## Development checks

Use Python 3.11 or 3.12 and install the pinned solver extras:

~~~sh
python -m pip install -e ".[dev,solvers,research]"
python -m compileall -q rre tests
python -m pytest
ruff check .
~~~

The optional native extension uses C++20. Solver and graph results must remain
consistent with the exact reference implementations.

## Reproducing an order-specific experiment

Build the pinned external proof checkers using the exact commits in
data/proof_checkers.yml, then run one order:

~~~sh
rre research-campaign --vertices 43 --output-dir runs/r55-43 \
  --dfs-node-limit 1000000 --sat-conflict-budget 10000000 \
  --smt-timeout-ms 300000 --wall-timeout-seconds 900 \
  --proof-timeout-seconds 3600 \
  --drat-trim-checker third_party/drat-trim/drat-trim \
  --carcara-checker third_party/carcara/target/release/carcara --json
~~~

Resume using the exact same arguments and add --resume. Never edit a
checkpoint or proof artifact by hand. Preserve the complete output directory,
including input formulas, solver logs, proof-check records, graph certificates,
and campaign manifests.

## Pull requests

- Keep algorithm changes separate from reference data and documentation where
  practical.
- Include focused tests, differential tests, and adversarial cases.
- State complexity and resource requirements; do not advertise a benchmark
  smoke test as a performance result.
- Document all assumptions behind symmetry breaking and pruning.
- Include a minimal reproducible command and expected artifact hashes when
  changing proof or data formats.
- Do not make a mathematical novelty or exact Ramsey-number claim in a PR
  title without the evidence required above.

## Review standard

A successful CI run establishes that the tested software checks passed on the
listed runner matrix. It does not establish a new Ramsey bound. Research
artifacts are evidence to be inspected and reproduced, not automatic
publication approval.
