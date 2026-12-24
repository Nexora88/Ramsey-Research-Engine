# Candidate archive and discovery-to-proof handoff

## Purpose

The candidate archive is a durable transport boundary between heuristic discovery
(e.g. the inside-out K22→K43 growth campaign) and later exact SAT/proof work.
It is not a completeness engine and does not establish that all mathematical
possibilities have been covered.

## Record format

Use `rre.candidate_archive.CandidateArchive` to store a generated `Graph`.
Each graph is saved as a content-addressed graph6 file. `candidates.jsonl`
records the graph SHA-256, graph6 SHA-256, order, edge count, generator, source
revision, run ID, parameters, exact K5 verification output, and a scope warning.
`SHA256SUMS.txt` covers every archive payload file.

Example:

```python
from rre.candidate_archive import CandidateArchive

archive = CandidateArchive("artifacts/candidate-archive")
record = archive.archive_candidate(
    graph,
    source="inside-out-growth",
    generator="rre.inside_out",
    source_revision="FULL_GIT_COMMIT_SHA",
    run_id="GITHUB_ACTIONS_RUN_ID",
    parameters={"seed_order": 22, "beam_width": 256},
    target_order=43,
)
print(record["classification"])
print(archive.verify_archive())
```

## Importing an inside-out SQLite frontier

After a growth run has uploaded its checkpoint artifact, extract the SQLite
database and import its saved frontier without modifying the original database:

```bash
python scripts/archive_inside_out_candidates.py \
  --database artifacts/inside-out-growth/frontier.sqlite \
  --output-dir artifacts/candidate-archive \
  --run-id GITHUB_ACTIONS_RUN_ID \
  --source-revision FULL_GIT_COMMIT_SHA
```

Use `--order 43` to import only K43 records, or omit it to preserve all stored
frontier layers. The importer opens SQLite read-only, checks that each record's
stored layer matches its graph order, decodes graph6, and sends every graph
through the independent candidate verifier. The source frontier is not edited.
The output archive is independently rechecked before the importer exits.

## Evidence classes

- `verified_target_order_witness`: graph order equals the configured target and
  the independent exact verifier finds no red or blue K5. For target order 43,
  this is a valid R(5,5) lower-bound witness and implies R(5,5) >= 44.
- `verified_k5_free_candidate`: a K5-free graph of another order; useful as a
  frontier state, not a target witness.
- `rejected_monochromatic_k5`: the exact checker found a monochromatic K5.

Duplicate graph hashes are idempotent. Archive verification decodes each graph6
file and reruns the K5 checker rather than trusting the stored classification.

## Handoff to the completeness track

A downstream SAT campaign should consume archived graphs and provenance as
inputs, then create a separate formula/certificate package containing at least:

1. exact CNF bytes and SHA-256;
2. explicit assumptions and the mathematical family represented;
3. source graph hashes and symmetry/canonicalization rules;
4. solver name, version, command line, seed, resource limits and exit status;
5. DRAT/LRAT proof bytes and SHA-256 when UNSAT is claimed;
6. independent proof-checker name/version/result;
7. a written argument that the formula's represented family is exactly the
   intended domain, with a proof that symmetry reductions preserve coverage.

A checked DRAT/LRAT proof proves UNSAT of the exact encoded formula. It does
not prove that the encoding covers every K43 colouring. That coverage argument
must be separately established and reviewed.

## Non-claims

- A beam-pruned search is incomplete.
- An empty sampled frontier is not global nonexistence.
- SAT solver output is not a witness until the full graph is reconstructed and
  independently checked.
- UNSAT is formula-scoped; no global Ramsey conclusion follows without a
  separately proved completeness/coverage theorem.
- UNKNOWN, timeout, cancellation and resource exhaustion are inconclusive.
