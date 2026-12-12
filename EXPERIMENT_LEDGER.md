# RRE Experiment Ledger

**Researcher:** Ahmet Eymen Bakraç  
**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine

## Required record schema
Each immutable record must include: unique ID; UTC timestamps; repository commit and dirty-tree state; input source/licence/transport provenance and SHA-256; generator/version/parameters; random seeds; canonicalizer identity and exact command; graph order/edge count/degree data/candidate count; formula hash and variable/clause counts; solver/checker versions and commands; CPU/platform/memory/wall-time/conflict/node budgets; raw status and exit code; independent validation; artifact paths/IDs and manifest hash; interpretation and limitations.

A cache hit points to the original immutable record and artifact. It is not a new experiment.

## Known campaign records
| Record | Run / reference | Scope | Observed status | Interpretation |
|---|---|---|---|---|
| McKay inventory | data/mckay_r55_42some.graph6 | 328 supplied order-42 graphs | 328 records independently checked in recorded audits | Does not prove catalogue completeness |
| 10-core 42→43 pilot | Earlier archived pilot | One-vertex extension of first 10 fixed cores | 10 CNFs reported UNSAT; DRAT-trim accepted | Excludes those exact encoded extension instances only |
| 328-core rebuild | Runs 48993014914 and 48993089153 | Rebuild 328 extension CNFs and audit proofs | Rebuild and fresh DRAT-trim jobs reported success | Inspect per-core manifests, formula/proof hashes, checker output before quoting detailed conclusions |
| Inside-out campaign | Run 48966961955 | K22/K24/K26 seeds, switches, excess audit | K22 and K26 completed; K24 failed graph6 decode: need 276 bits, got 264; switch/excess jobs succeeded | K24 output not accepted until diagnosed |
| K43–K45 campaign | Run 48963988170 | Orders 43, 44, 45 | DFS, SAT, SMT, cvc5, native DFS all UNKNOWN; no DRUP/Alethe artifacts | No witness and no nonexistence proof |
| K46 campaign | Job 150605308420 | Order 46 | Was still in progress at last recorded inspection | Recheck before reporting final status |
| PR #76 checks | Runs 48993014914, 48993014792, 48993014767, 48993014834, 48993014895 | Bitset audit, CI, proof audit, multi-candidate repair, extension, K43 | CI, solver matrix, Alethe, DRAT-trim, 328-core audit and extension green; multi-candidate repair and K43 still running at last poll | Do not merge until pending jobs finish and artifacts are reviewed |
| PR #70 checks | Runs 48993089153, 48993089156, 48993089186, 48993089168, 48993089151, 48993089118, 48993089150 | Compact repair, CI, proofs, discovery, extension, targeted repair | CI, solver matrix, proof checks, 328-core audit, discovery, extension and DRAT-trim green; multi-candidate and targeted repair still running at last poll | Do not merge until pending jobs finish and formula/proof scope is reviewed |

## Archived K43–K45 artifacts
Run 48963988170 recorded:
| Order | Artifact ID | Bytes | Status |
|---:|---:|---:|---|
| 43 | 16618226095 | 64,992,852 | All recorded solver paths UNKNOWN |
| 44 | 16617958214 | 73,226,224 | All recorded solver paths UNKNOWN |
| 45 | 16623331285 | 82,244,060 | All recorded solver paths UNKNOWN |

Recorded limits included 100,000,000 SAT conflicts, 1,800,000 ms SMT timeout, 3,600 seconds wall time, and 1,800 seconds proof timeout. These are resource settings, not evidence of exhaustive search. Inspect manifests before publication.

## Content-addressed experiment cache
Recommended key: SHA-256 of schema version, source graph hash, generator/version, normalized parameters, seed, canonicalizer identity, formula-builder version, and formula hash.

Store immutable records, inputs, formulas, artifacts, and an index mapping exact keys to experiment IDs. Normalize parameters and explicit defaults. Include seeds and tool hashes. Revalidate artifact checksums and proof/witness checks before reuse. UNKNOWN and failed runs may be cached as historical attempts, never as mathematical exclusions. A larger budget is a new configuration linked to its predecessor. Never overwrite a completed manifest.

## Next sequence
1. Capture exact K24 canonicalizer output bytes and failing line; add regression fixture before changing decoder logic.
2. Finish and inspect PR #76/#70 pending jobs.
3. Inspect order-43 to order-46 artifacts and proof manifests.
4. Implement cache schema and tests for deterministic keys, invalidation, and proof revalidation.
5. Generate structurally constrained families from degree/neighbourhood/common-K4/automorphism-orbit signatures; deduplicate before SAT.
6. Apply staged budgets only to new formulas; separate CPU, memory, wall-time, conflict, and proof-checking budgets.
7. Publish only independently validated witnesses or proof-backed restricted statements.

Never delete failed runs. Append a superseding record and explain corrections.
