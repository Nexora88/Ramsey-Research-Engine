# K43 Hitting-Set-Guided Partial-SAT Repair — Run 47568131251

**Date:** 2026-12-06  
**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**Pull request:** https://github.com/Nexora88/Ramsey-Research-Engine/pull/28  
**Workflow run:** https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47568131251  
**Source revision:** `dde7eef265cb549fcf73dcea1b0e617bed960b90`  
**Artifact:** `rre-k43-hitting-set-repair-47568131251.zip`  
**Artifact ID:** `15967772384`  
**Artifact size:** 69,648,442 bytes  
**Artifact SHA-256 (GitHub Actions upload digest):** `e6d0782685acf4b5dbec8117973bb6c8bb6ecfbe14077809d03b0071d2bdfd4`

## Executive result

The workflow completed successfully as a software job, but the mathematical experiment returned **UNKNOWN**. It produced neither a verified SAT witness nor a verified UNSAT proof in the workflow's final result record. The green Actions conclusion means the experiment script completed and uploaded its evidence; it does not mean the SAT instance was solved.

## Recorded instance

| Measure | Recorded value |
|---|---:|
| Graph order | 43 |
| Initial monochromatic K5 energy | 260 |
| Violation hyperedges | 260 |
| Hitting-set / movable vertices | 18 |
| Frozen vertices | 25 |
| SAT variables | 603 |
| CNF clauses | 499,914 |
| Conflict budget configured | 100,000,000 |
| Elapsed solver/experiment seconds | 11,587.8243 |
| Final status | UNKNOWN |
| CNF SHA-256 | `90935b84ebf8b8820c25386dc107fdb190116804f4b8a3e8305a8ceaea2cd0d2` |

The selected movable vertex labels were 1, 3, 4, 6, 7, 9, 10, 15, 17, 20, 21, 27, 32, 34, 35, 37, 39, and 42 (as emitted by the workflow).

The script's recorded scope is: **only the candidate-specific hitting-set neighbourhood; not unrestricted K43**.

## Interpretation

- No K43 colouring was found by this run.
- No candidate-specific neighbourhood was eliminated: an UNSAT result and independently accepted DRUP/DRAT-trim proof were not reported.
- UNKNOWN is inconclusive. It must not be described as UNSAT, as a proof of nonexistence, or as evidence that all K43 graphs are impossible.
- The result does not change the established bounds: **43 <= R(5,5) <= 46**.
- The 18-vertex hitting set is a candidate-local repair restriction. Even a future independently verified UNSAT proof for this formula would exclude only this exact candidate-specific neighbourhood.

## Workflow and artifact integrity

GitHub Actions reports the job completed with conclusion `success`; the exact repair step and raw evidence upload both completed. GitHub reported the uploaded artifact digest above. This report records that server-reported archive digest; it is not a recomputed local ZIP hash.

**Audit limitation:** the artifact ZIP's internal files have not yet been independently unpacked and audited in this report. In particular, the ZIP's complete file inventory, any solver sidecar files, and internal per-file hashes still require local inspection. No claim of independent SAT-model or DRUP-proof verification is made.

## Reproduction

1. Download the artifact from the workflow run.
2. Verify the ZIP SHA-256 against the digest above.
3. Inspect the complete archive inventory and campaign result JSON.
4. Recompute the CNF hash and compare it with the recorded value.
5. If a SAT model exists, validate it with the repository's independent graph verifier.
6. If a DRUP proof exists, validate the exact CNF/proof pair using the pinned DRAT-trim binary and preserve its explicit acceptance output.
7. Retain UNKNOWN unless one of those independent checks establishes a valid witness or accepted proof.

## Conclusion

This is a completed, reproducible workflow execution with an **UNKNOWN** mathematical outcome. It neither discovers nor eliminates a K43 witness. The result is archived as an inconclusive candidate-local experiment only.
