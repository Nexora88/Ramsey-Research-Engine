# Research Operations: public GitHub Actions

## What runs

The public Actions workflow in .github/workflows/research-campaign.yml starts:
- after a push to main;
- when manually dispatched from the Actions tab;
- every Sunday at 02:17 UTC.

It creates separate matrix jobs for n=43, 44, 45, and 46. At most two
orders run concurrently. Each job uses Ubuntu and Python 3.12, pinned
Glucose4/Z3/cvc5 Python packages, DRAT-trim at the commit in
data/proof_checkers.yml, and Carcara at its pinned commit.

The campaign compares four independent execution paths:
1. RRE deterministic DFS;
2. Glucose4 through PySAT;
3. Z3 over RRE's SMT-LIB2 encoding;
4. cvc5 over RRE's SMT-LIB2 encoding.

These are not four independent mathematical encodings: Glucose4 consumes
RRE's CNF, while Z3 and cvc5 consume RRE's SMT-LIB2 encoding. Cross-solver
agreement is a diagnostic, not a proof of encoding correctness. The
K5/K6 differential tests and exact graph verifier remain separate safeguards.

## Per-engine limits

The current automated profile is intentionally bounded:
- DFS: at most 1,000,000 decision nodes;
- Glucose4: 10,000,000 conflict budget;
- Z3 and cvc5: 300,000 ms solver timeout each;
- each isolated engine: 900 s wall-clock watchdog;
- external proof check: at most 300 s per proof in the initial Actions pass;
- Actions job: 90 minutes.

A budget or timeout means unknown/inconclusive. It does not mean UNSAT,
exhaustion, or a new upper bound. The Actions runner is a reproducible
baseline, not a large distributed cluster. If resource limits prevent
meaningful exploration, scale compute deliberately and preserve the same
manifest/proof protocol.

## Checkpoints and artifacts

Each order has its own run directory and cache key. The workflow restores the
latest order-specific cache, resumes only when a valid checkpoint exists,
then saves the updated cache even when a run is interrupted. Completed orders
are reused only after the campaign verifies their comparison-manifest hash.
An interrupted order is retried in a new numbered attempt; partial files are
preserved, not silently treated as completed.

Each Actions run uploads its order directory for 30 days. Preserve downloaded
artifacts for long-term research records; Actions artifact retention is not a
permanent scientific archive.

Expected evidence includes:
- campaign.checkpoint.json and campaign.manifest.json;
- per-engine command, status, elapsed time, sampled peak RSS, formula hashes;
- DIMACS and SMT-LIB2 inputs and their hashes;
- solver output/model files and graph certificates;
- DRUP and Alethe proof files when the solver emits them;
- proof-checks/glucose4.json and proof-checks/cvc5.json;
- catalog-audit results for every distinct verified candidate.

The campaign records Z3 UNSAT as solver-only and uncertified. Glucose4 UNSAT
is certified only if a DRUP file exists and DRAT-trim accepts it. cvc5 UNSAT
is certified only if an Alethe file exists and Carcara accepts it against the
exact SMT-LIB2 file. Missing proof output, unsupported proof rules, checker
failure, or checker timeout remains uncertified.

## Mathematical interpretation

For an order n:
- A verified K_n two-colouring with no monochromatic K5 establishes
  R(5,5) >= n+1.
- A complete UNSAT proof for the exact RRE encoding, independently checked,
  can establish R(5,5) <= n only after the encoding itself is justified.
- A candidate at n=46 conflicts with the published upper bound and triggers
  an immediate implementation/provenance audit.
- A candidate at n=45, together with the published upper bound 46, would
  imply R(5,5)=46, subject to independent verification.
- An UNSAT proof at n=43, together with the known lower bound 43, would imply
  R(5,5)=43. An UNSAT proof at n=44 only implies an upper bound 44; a verified
  n=43 candidate is needed to conclude the exact value is 44.

The formula contains C(n,2) edge variables and 2*C(n,5) monochromatic-K5
clauses. The campaign is a controlled experiment; it is not expected to
finish these large cases on every runner. Results must be reported as
SAT candidate, internally verified candidate, externally proof-verified
UNSAT, solver-only UNSAT, unknown, timeout, or resource-limited.

## How to launch and inspect

1. Open the repository Actions tab.
2. Select R(5,5) research campaign.
3. Choose Run workflow. The workflow always schedules the four orders as
   separate jobs; it limits concurrency to two.
4. Inspect each order job and download its artifact bundle.
5. Read campaign.manifest.json and each comparison.manifest.json before
   interpreting the result. Inspect the proof-check JSON and recompute hashes
   when moving artifacts to a permanent archive.

A green Actions workflow means the process completed under the configured
resource limits. It does not mean R(5,5) has been solved.
