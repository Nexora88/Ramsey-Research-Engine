# RRE research archive — 2026-12-13

## Scope and conclusion

This archive records the completed GitHub Actions evidence inspected on 2026-12-13 for the supplied McKay 42-vertex corpus and the K43 fixed-core extension experiment.

**No K43 witness was found.** The fixed-core extension campaign returned 328 UNSAT results, each accompanied by a DRUP proof accepted by the pinned external DRAT-trim checker. This rules out an extension of each of the 328 supplied labelled cores under the encoded constraints. It does **not** prove that the 328-record source corpus is complete, does not rule out K43 graphs whose 42-vertex induced subgraph is outside that corpus, and does not solve R(5,5).

## Completed evidence

### 1. Fixed-core K43 extension campaign

- Workflow run: [48995954084](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48995954084)
- Commit: `b46565a5f67a8b6cf64bf9988dfb2559a1a9232e`
- Result summary: `requested_limit=328`, `record_count=328`, `sat_witnesses=0`, `certified_unsat=328`, `inconclusive=0`.
- Each instance uses 42 incident edge variables for the new vertex; the reported formulas also contain auxiliary variables and neighbourhood-bound constraints.
- All 328 records report `proof_verified=true`; the supplied CNF/DRUP pairs were accepted by DRAT-trim.
- Bundle: [rre-mckay-42-to-43-run-48995954084](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48995954084)
- Artifact ID: `16626465252`; size: 21,864,008 bytes; GitHub artifact digest: `sha256:f7eec036d82f7d2b1b4c80e84e44bff2320f6c32c91a22e63ccc9df0bae57ba1`; expires 2027-01-11.

### 2. Independent rebuild and proof audit of the supplied 328-core catalogue

- Workflow run: [48995954068](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48995954068)
- Independent implementation: standalone Python, with no imports from RRE.
- Exact CNF rebuild matches: 328/328.
- Fresh DRAT-trim proof verifications: 328/328.
- Failures: none.
- Runtime reported by audit: 60.154 seconds.
- Scope: 328 supplied fixed labelled cores only; not a complete catalogue or unrestricted K43 result.
- Audit artifact: `rre-independent-mckay-audit-48995954068`, artifact ID `16627126292`, 49,871 bytes, digest `sha256:f9b29ddbc2741c391d84127aa81406cb4264523a97b505ddddf41cd152127ceb`, expires 2027-03-12.

### 3. Oriented input inventory

- Same workflow run: [48995954068](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48995954068)
- 328 source records plus 328 colour complements = 656 oriented records.
- Complement involution, graph6 round-trip, independent verifier, and RRE verifier all PASS for the supplied records.
- Source SHA-256: `067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb`.
- Inventory SHA-256: `512951157d7584293cc45384c0047fdbd43d4c455eb25ff3426f8325aada5fd3`.
- Oriented graph6 SHA-256: `88361e44b9f4602fabe08cd68bc72879cf2e64762c15498eaa7b8bdbb411fbc5`.
- Artifact: `rre-mckay-656-inventory-48995954068`, artifact ID `16627012633`, 153,012 bytes, digest `sha256:9acf3eb0a9cfccafe5714d9ee6c2a04751e275b9f0f64ee3d2a57e83af9e8e92`, expires 2027-03-12.

## CI status and known failure

The PR #80 head commit was `b46565a5f67a8b6cf64bf9988dfb2559a1a9232e`. Its Actions run [48995954068](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48995954068) had the independent audit succeed, and all four Python test matrix jobs reached and passed their test step. The jobs then failed at Ruff because `tests/test_structural.py:116` used an import form flagged as PLR0402. The fix was committed on this branch as `f86cb8d43619b43080566b58bbd9b98ae09fa0d4`; a fresh CI result for that commit is still required.

Other PR #80 workflows had the same Ruff finding after their functional test/proof steps succeeded:
- [Solver integration 48995954092](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48995954092): solver matrix tests, cvc5 Alethe generation and Carcara verification, and DRAT-trim smoke proof succeeded; trailing Ruff step failed.
- [External proof checker 48995954193](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48995954193): RRE-generated tiny UNSAT CNF verification and DRAT-trim cross-check succeeded; adapter/lint step failed on the same Ruff issue.
- [Extension pilot 48995954119](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48995954119): compile/tests succeeded, Ruff failed, so the baseline and strengthened pilot steps were skipped in that workflow.

The targeted K43 hitting-set repair workflow [48995954047](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48995954047) completed successfully as a workflow, but this is not a K43 witness and must not be interpreted as one. The exact-repair workflow [48995954260](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/48995954260) was cancelled.

## Interpretation and next work

1. Keep the 328/328 fixed-core UNSAT result as a catalogue-conditional theorem backed by the archived formula/proof pairs.
2. Do not state that all 42-vertex cores have been exhausted; completeness of the supplied catalogue remains open.
3. Fix Ruff and rerun PR #80 CI; do not merge while required checks are failing.
4. Run the planned baseline-vs-neighbourhood-strengthened A/B matrix after lint is green, recording separate formula hashes and independent proof checks.
5. Continue K43 search outside the supplied catalogue and through independent construction/structural approaches.

## Artifact retention warning

The ZIPs above are GitHub Actions artifacts with finite retention dates, not permanent publication archives. This report and the manifest preserve run IDs, artifact IDs, sizes, digests, and scope. Before public release or DOI assignment, mirror the complete ZIPs and their SHA-256 manifest into a durable versioned release/Zenodo deposit.
