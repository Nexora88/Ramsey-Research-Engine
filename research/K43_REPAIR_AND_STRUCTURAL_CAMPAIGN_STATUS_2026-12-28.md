# K43 repair and K42 structural campaign status — 2026-12-28

**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**PR:** [#106](https://github.com/Nexora88/Ramsey-Research-Engine/pull/106)  
**Branch/head audited:** `feat/exhaustive-kempe-and-campaign-audit` / `21aa8bb0c19528249505e9bd621097d95077d554`  
**Scientific conclusion:** no verified K43 witness, no unrestricted K43 impossibility proof, and no change to the known interval (43 \le R(5,5) \le 46).

## Executive result

The latest workflow batch is mixed. CI and four supporting research workflows succeeded. The multi-candidate restricted repair produced six proof-checked candidate-neighbourhood UNSAT results, but the larger single-candidate repair returned UNKNOWN after its full 100-million-conflict budget. The structural Gauthier/gluing/cycle workflow was cancelled by the runner before its campaign command completed and before artifact upload; no structural certificates were produced by that run.

## Workflow ledger

| Run | Workflow | Terminal state | Evidence / interpretation |
|---|---|---|---|
| [52137406658](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52137406658) | CI | success | CI completed successfully. |
| [52137406676](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52137406676) | Solver integration | success | Integration checks completed successfully. |
| [52137406691](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52137406691) | External proof checker | success | External proof-checker workflow completed successfully. This does not itself establish a K43 theorem. |
| [52137406684](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52137406684) | McKay 42-vertex switch discovery | success | Workflow succeeded; interpret candidate results only through its archived evidence and exact graph verification. |
| [52137406665](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52137406665) | McKay 42-to-43 extension pilot | success | Workflow succeeded; this is not a global K43 exclusion result. |
| [52137406722](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52137406722) | K43 multi-candidate small-budget hitting-set repair | success | 12 candidates: 6 restricted-neighbourhood UNSAT proofs reported verified, 2 UNKNOWN, 4 repair-attempt-cap reached, 0 verified K43 witnesses. See the 517 MB artifact and the earlier six-proof audit record. |
| [52137406686](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52137406686) | K43 hitting-set-guided exact SAT repair | success (workflow); solver result UNKNOWN | The exact SAT step ran with 100,000,000 conflict budget and returned UNKNOWN. Raw evidence artifact ID: `18006655884`; ZIP size 69,648,442 bytes; GitHub SHA-256 `5b5970d1c506e0fcdb0306f8011eee1ef57a924f06443ea3d55a7a28c1d9c162`. |
| [52137406754](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52137406754) | K42 Gauthier / Angeltveit–McKay gluing / exhaustive cycles / K43 audit | failure (runner cancellation) | The research command was cancelled after a runner shutdown signal; artifact-upload step was skipped; no artifacts were published. This is an infrastructure/termination outcome, not a mathematical result. |

## Exact K43 repair — run 52137406686

The downloaded artifact's `k43-hitting-set-repair/result.json` records:

- Status: `unknown`.
- Candidate order: 43; initial energy and violation hyperedges: 260.
- Movable vertices: 18; frozen vertices: 25.
- CNF: 603 variables and 499,914 clauses.
- Conflict budget: 100,000,000.
- Solver elapsed time: 12,173.1857 seconds (about 3 h 23 min).
- CNF SHA-256: `90935b84ebf8b8820c25386dc107fdb190116804f4b8a3e8305a8ceaea2cd0d2`.
- Scope: only this candidate-specific hitting-set neighbourhood, not unrestricted K43.

The workflow and artifact upload succeeded, but the solver did not produce SAT or UNSAT. No proof artifact was emitted. The ZIP digest above is the digest reported by GitHub's artifact API; it is not a mathematical certificate.

## Multi-candidate restricted repair — run 52137406722

The 12-candidate campaign completed with:

- 6 candidate-specific restricted-neighbourhood UNSAT results marked proof-verified by the campaign's pinned DRAT-trim checker;
- 2 UNKNOWN;
- 4 candidates reaching the configured repair-attempt cap;
- 0 verified K43 witnesses.

The six UNSAT results exclude only their respective encoded repair neighbourhoods. They do not exclude every possible K43 graph. The previous local audit recomputed the six CNF and DRUP file hashes and matched the hashes recorded in the artifact manifest. That confirms byte-level consistency with the manifest; the proof acceptance itself is the campaign's pinned DRAT-trim result. A separate local DRAT-trim rerun and independent CNF reconstruction remain follow-up tasks.

## Structural coverage cancellation — run 52137406754

The job completed setup, built the pinned DRAT-trim checker, and installed dependencies. Its main research step was marked cancelled. The raw log ends with a runner shutdown signal and “The operation was canceled”; the upload step was skipped. Consequently, there are no Gauthier split certificates, gluing transcripts, cycle summaries, K43 CNFs, witnesses, or DRAT proofs to inspect from this run. Do not infer either success or mathematical failure from the absence of artifacts.

The next attempt should checkpoint at a finer granularity (per source graph and per subtask), upload checkpoints with `if: always()`, and split the 328-record catalogue into resumable batches. Keep Gauthier, gluing, cycle enumeration, and candidate extension as separately auditable phases so a long cycle enumeration cannot erase completed structural work.

## Follow-up research queue

1. Independently rebuild the six proof-bearing restricted-repair CNFs from the source graph and exact movable/frozen sets; compare byte-for-byte and semantically, then rerun pinned DRAT-trim on each DRUP.
2. Re-run the two UNKNOWN candidates using solver diversity (Glucose/CaDiCaL/Kissat where compatible), controlled seeds, incremental budgets, and recorded memory/time limits. Preserve every solver output and proof stream.
3. Diagnose the four attempt-cap candidates: capture each attempted neighbourhood, candidate generation reason, conflict/timeout counters, and whether the cap is algorithmic or merely budget-driven.
4. Expand repair regions systematically: vary movable-set sizes and selection strategies; create overlapping neighbourhoods; record union coverage and duplicate/overlap metrics. No union of local UNSAT results should be called global unless a formal coverage theorem proves the union is exhaustive.
5. Re-run Gauthier and gluing as resumable per-candidate jobs. Publish checkpoint artifacts even on cancellation, with hashes and completed/expected counts.
6. Keep PR #106 draft and unmerged until the evidence is audited and CI is green on the final head.

## Interpretation

This batch is useful progress: six bounded regions have proof-checked exclusions, and the exact larger repair attempt has measured a much larger search budget without resolving the candidate. But the campaign has not produced a new Ramsey bound, a verified K43 witness, or an unrestricted K43 impossibility proof. The established interval remains unchanged.


## Raw evidence pointer for the six restricted UNSAT results

The multi-candidate archive from run [52137406722](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52137406722) is artifact ID `17990745505` (approximately 517 MB), GitHub ZIP SHA-256 `8d6d003b69c2224372bdb83954fa9af1b55a06d2a1d9e9d3ab4e8d8e68060235`. The six candidates reported with restricted-neighbourhood UNSAT and proof verification are: `archived-best`, `circulant-sa-03`, `circulant-sa-11`, `circulant-sa-02`, `circulant-sa-06`, and `circulant-sa-08`. The two UNKNOWN candidates are `circulant-sa-10` and `circulant-sa-09`. The four attempt-cap candidates are `circulant-sa-01`, `circulant-sa-07`, `circulant-sa-05`, and `circulant-sa-04`. For each of the six proof-bearing entries, the prior local audit recomputed CNF and DRUP file SHA-256 values and matched the archive manifest. That hash audit is not a substitute for a fresh independent DRAT-trim rerun.

## Artifact-level clarification — 2026-12-28

A second pass over the 517 MB multi-candidate ZIP (artifact 17990745505) clarifies the four repair-attempt-cap entries. The campaign-wide configuration allowed eight repair attempts total, and the first eight candidates consumed that allowance. The four remaining candidates (circulant-sa-01, circulant-sa-07, circulant-sa-05, circulant-sa-04) have repair_skipped=true; they were not solver-UNSAT results and were not actually sent through repair. This is a scheduling/budget-allocation gap, not evidence against those four candidates.

The downloaded 69,648,442-byte exact-repair ZIP (artifact 18006655884) was rehashed locally: ZIP SHA-256 5b5970d1c506e0fcdb0306f8011eee1ef57a924f06443ea3d55a7a28c1d9c162. Its hitting-set-repair.cnf is 20,261,014 bytes and its recomputed SHA-256 matches 90935b84ebf8b8820c25386dc107fdb190116804f4b8a3e8305a8ceaea2cd0d2. The archived 43-order parent campaign reports all five engines UNKNOWN; Glucose4 emitted no DRUP, cvc5 emitted no Alethe proof, and the Z3 adapter has no independent proof backend.