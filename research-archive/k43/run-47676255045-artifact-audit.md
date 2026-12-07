# K43 AI-guided cube campaign — run #8 artifact audit

- Repository: `Nexora88/Ramsey-Research-Engine`
- Workflow run: [47676255045](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47676255045)
- Run commit: `0973966ef3e36a20501fda29c8c86134762a38a7`
- Artifact: `rre-ai-guided-exact-k43-47676255045`
- Artifact ID: `16029561704`
- Artifact ZIP size: 19,725,352 bytes
- Artifact ZIP SHA-256: `2ce55b4b715c8ca0dbeb76eb28468d61e839fc391417d05d67f9c34eab664a60`
- Artifact retention expiry reported by GitHub: 2027-03-06T16:58:31Z
- Job conclusion: `cancelled`; the solver step was cancelled at the 360-minute job limit.

## Files actually present

The downloaded ZIP contains exactly two files:

1. `checkpoint.json`
2. `r55-43-unrestricted.cnf`

There is no cube manifest, no per-cube directory, no `witness.graph6`, no `cube.drup`, and no per-cube CNF.

## Checkpoint findings

- Schema: `rre.ai-guided-exact-k43/v1`
- Vertices: 43
- Cube depth: 4
- Exhaustive partition size: `2^4 = 16` cubes
- Split variables (1-based edge endpoints in the source convention): `(11,42), (15,42), (27,42), (28,42)`
- Recorded cube: `cube-0000`
- Assignment: `[false, false, false, false]`
- Solver status: `unknown`
- Terminal: `false`
- Runtime recorded for cube-0000: 20,776.9738 seconds
- Conflict budget: 100,000,000
- Internal proof verification: `null`
- External proof verification: `null`

Only cube-0000 is present in the checkpoint. The checkpoint does not establish whether any of the other 15 cubes began. Since the solver job was cancelled while its main step was running, an uncheckpointed in-progress cube cannot be ruled out.

## SAT / UNSAT evidence

- SAT witnesses found in this artifact: **0**
- Independently verified SAT models: **0**
- DRUP/DRAT proof files found: **0**
- DRAT-trim verified UNSAT cubes: **0**
- Terminal cubes recorded: **0**
- Overall mathematical status: **UNKNOWN / inconclusive**

The 88,200,211-byte DIMACS file is the unrestricted base K43 CNF, not a SAT witness or an UNSAT certificate.

## Integrity checks

- Checkpoint formula SHA-256: `4b931bc6fc5d50900b9f6920375dec5281ef23c2ff44199854ef1836288c296c`
- Downloaded CNF SHA-256: `4b931bc6fc5d50900b9f6920375dec5281ef23c2ff44199854ef1836288c296c`
- The checkpoint formula hash matches the downloaded CNF byte-for-byte.

## Resume limitation discovered in source

At the run commit, `rre/ai_guided_sat.py` writes the checkpoint after each cube solver call. Resume skips only cubes whose checkpoint record has `terminal: true`. A nonterminal `UNKNOWN` cube is solved again from the beginning; the SAT solver's internal search state is not checkpointed. Therefore the previous run cannot resume cube-0000 at its exact interrupted solver state.

The workflow also has `timeout-minutes: 360`, while the first cube alone consumed about 5.77 hours before returning UNKNOWN. A single 360-minute job is therefore not a viable way to finish all 16 cubes.

## Required next engineering steps

1. Preserve this run and artifact as inconclusive evidence; do not label it SAT or UNSAT.
2. Change execution to independently schedulable cube jobs or bounded per-cube attempts, with durable per-cube state and artifact upload after every cube.
3. Keep the exact same base CNF, split-variable order, and exhaustive 16-assignment partition; record hashes for each cube CNF and all outputs.
4. On each SAT result, independently verify the complete 43-vertex graph against the unrestricted Ramsey constraints.
5. On each UNSAT result, emit DRUP/DRAT and require external DRAT-trim verification before marking the cube terminal.
6. Resume by skipping only externally verified UNSAT cubes or independently verified SAT witness results; retry UNKNOWN cubes with a documented budget/strategy.
7. Publish the final cube manifest, proofs, witnesses, logs, and checksums as a versioned research release/archive.

## Scope note

This audit concerns only the AI-guided K43 run #8 artifact. It does not establish a new Ramsey bound and does not prove or disprove the paper-level theorem.
