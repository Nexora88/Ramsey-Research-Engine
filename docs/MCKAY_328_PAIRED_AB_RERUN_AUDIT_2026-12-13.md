# McKay 328-Core Paired A/B Rerun Audit — 2026-12-13

## Run identity

- Workflow: [49080477103](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/49080477103)
- PR head: `66134cfe45a24f95b764027a5c4993db6dfb335d`
- Both jobs completed successfully: `328 cores / baseline-k4-only` and `328 cores / strengthened-r45-intervals`.
- Both artifacts were downloaded and inspected as ZIP files in this audit.
- Both archives contain 328 per-core manifests (986 members each), and process the same 328 core SHA-256 identities in the same order.

## Independent archive inspection

For every manifest in each archive, this audit recomputed SHA-256 over the archived `extension.cnf` and `extension.drup` bytes and compared them with the manifest's formula/proof digests. All 1,312 file checks passed (656 CNFs + 656 DRUP proofs). All 656 manifests report `status=unsat`, `proof_verified=true`, and external DRAT-trim `verified=true`. No missing CNF/proof files or hash mismatches were found.

The artifacts' SHA-256 values also match GitHub's artifact API `digest` fields:

- Baseline ZIP: 3,366,543 bytes; SHA-256 `353da1f1cac9a57be9846ad78e74bf26752e4f31f42c511527c1c0650578c936`.
- Strengthened ZIP: 21,840,481 bytes; SHA-256 `39353810b603c03311474da481f3298fbd315f895d7e122562ba123b01c12078`.

This verifies archive-to-manifest consistency and confirms the recorded DRAT-trim acceptance fields. It is not a second execution of DRAT-trim by this document's author; the actual external checker executions are recorded in each manifest.

## Full paired metrics

| Metric | K4-only baseline | Strengthened R(4,5,n) |
|---|---:|---:|
| Cores | 328 | 328 |
| SAT | 0 | 0 |
| UNSAT with recorded DRAT-trim acceptance | 328 | 328 |
| Inconclusive | 0 | 0 |
| Mean variables | 42.00 | 6,531.56 |
| Mean clauses | 2,311.11 | 14,477.45 |
| Mean solver time/core | 0.001842 s | 0.007406 s |
| Mean DRAT-trim time/core | 0.051268 s | 0.057953 s |
| Mean sampled RSS/core | 38.10 MiB | 43.89 MiB |
| Total DRUP bytes across 328 proofs | 514,910 | 841,585 |
| Mean DRUP bytes/core | 1,569.85 | 2,565.81 |
| Median DRUP bytes/core | 1,532 | 2,580.5 |

The strengthened encoding used about 155.5x as many variables and 6.26x as many clauses. In this paired rerun it took 4.02x the mean solver time, 1.15x the sampled RSS, 1.13x the mean proof-checking time, and generated 1.63x the aggregate DRUP bytes. The baseline was faster and smaller on every one of the 328 paired solver-time and sampled-RSS observations; baseline proof files were smaller in 293/328 paired cores (strengthened proofs were smaller in the remaining 35).

All timings and sampled RSS values are specific to this GitHub runner, pinned solver/checker build, and supplied catalogue. They are not universal solver-performance claims.

## Engineering rule adopted

1. **Fixed-core 42-variable extension and narrow local-neighbourhood searches:** use K4-only as the default encoding. Add auxiliary-variable neighbourhood/cardinality constraints only when a local benchmark demonstrates a benefit.
2. **Global/free K43 search and large gluing searches (including 24–36 vertex constructions):** benchmark strengthened R(4,5,n) interval constraints and cardinality encodings as candidate propagation aids. Do not assume they are beneficial; compare against K4-only on matched instances.
3. Record formula dimensions/hashes, solver and checker versions, time, memory, proof size, and independently checked proof status for every comparison.

## Scientific scope

This paired experiment excludes extensions of the 328 supplied labelled K42 cores under these two encodings only. It does not prove the McKay catalogue complete, does not exclude catalogue-external K42 graphs, and does not prove that no K43 witness exists. No K43 witness was found in this campaign.


## Default behavior applied in RRE

The measured rule is now reflected in the implementation:
- `build_extension_cnf(...)` and `run_extension_campaign(...)` default to `neighborhood_bounds=False`.
- The CLI defaults to K4-only and exposes explicit mutually exclusive `--neighborhood-bounds` / `--no-neighborhood-bounds` flags.
- The resumable fixed-core 328 campaign explicitly selects K4-only.
- The paired A/B workflow explicitly selects both modes, so the strengthened arm cannot silently inherit the default.
- The 42→43 pilot explicitly opts in to strengthened constraints only for its strengthened arm.

This prevents future fixed-core runs from silently using the slower strengthened encoding while preserving an explicit path for global-search benchmarking.
