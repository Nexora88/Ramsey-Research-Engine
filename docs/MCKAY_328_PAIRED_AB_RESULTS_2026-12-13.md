# McKay 328-Core Paired A/B Campaign — 2026-12-13

## Execution identity

- Repository: `Nexora88/Ramsey-Research-Engine`
- PR: [#85](https://github.com/Nexora88/Ramsey-Research-Engine/pull/85)
- Workflow run: [49078038891](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/49078038891)
- Workflow head: `f8a7c90a7ae1b09f83386a54f507e997c0c37254`
- Both modes ran all 328 supplied McKay cores independently, with fresh output directories and `--no-resume`.
- Python: 3.12; DRAT-trim source commit: `effa1dcce85c878236f8313133dff1a2b766cd7c`.

## Outcomes

| Metric | Baseline K4-only | Strengthened R(4,5,n) intervals |
|---|---:|---:|
| Supplied cores processed | 328 | 328 |
| SAT witnesses | 0 | 0 |
| Certified UNSAT | 328 | 328 |
| Inconclusive | 0 | 0 |
| Independently accepted DRAT proofs | 328 | 328 |
| Mean variables | 42.00 | 6,531.56 |
| Mean clauses | 2,311.11 | 14,477.45 |
| Mean solver elapsed time/core | 0.001680 s | 0.006587 s |
| Mean DRAT-trim check time/core | 0.040982 s | 0.047491 s |
| Mean sampled peak RSS/core | 38.36 MiB | 43.81 MiB |

The two runs processed the same 328 core SHA-256 identities in the same order. The strengthened encoding had approximately 3.92x the mean solver time, 1.14x sampled peak RSS, and 6.26x the mean clause count in this run. The baseline is therefore faster and smaller on this particular paired campaign. This is an empirical result for this runner, solver build, and catalogue—not a universal claim about either encoding.

## Artifacts

- Baseline artifact: [rre-mckay-328-ab-baseline-k4-only-49078038891](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/49078038891/artifacts/16661710356)
  - Size: 3,365,566 bytes
  - Uploaded ZIP SHA-256: `f31dd49b01f74e7a10064dd7846c24f90a76e8d7526b525d65e1834cd92b53fb`
- Strengthened artifact: [rre-mckay-328-ab-strengthened-r45-intervals-49078038891](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/49078038891/artifacts/16661311858)
  - Size: 21,840,035 bytes
  - Uploaded ZIP SHA-256: `e681a760ecda8fecfcfb7cef119f884dd0bc4f9de619f46d33a2745715f0213d`

Each per-core record includes formula dimensions and hashes, solver elapsed time, sampled RSS, proof path/hash, and DRAT-trim verification result. DRAT-trim accepted all 656 supplied proofs against their corresponding exact CNFs.

## Scope and limitations

This result excludes extensions of the 328 supplied labelled K42 inputs under the two tested encodings. It does **not** establish that the supplied McKay catalogue contains every valid K42 core, does not exclude catalogue-external K42 graphs, and does not prove that no K43 witness exists. No K43 witness was found by this campaign.

The strengthened mode introduces many auxiliary variables and interval constraints; its increased formula size is material to the observed performance. Timings and RSS are environment-specific. The sampled RSS field is a per-core sampled measurement, not a hardware-independent peak-memory guarantee.

## Next steps

1. Preserve both artifacts and their SHA-256 digests in the experiment archive.
2. Independently parse the artifacts and generate a machine-readable paired comparison table with per-core deltas and proof-size statistics.
3. Keep catalog-external K42 generation and bottom-up gluing as separate search families.
4. Continue only with exact formula/proof hashes and independent validation; UNKNOWN or timeout remains inconclusive.
