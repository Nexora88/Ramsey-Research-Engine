# Proof and Evidence Status

**Researcher:** Ahmet Eymen Bakraç  
**Last recorded status:** 2026-12-13 (UTC)

## Current validation update — 2026-12-28

The latest full-CNF March_cu attempt did **not** produce a partition. AddressSanitizer identified a heap-use-after-free in the pinned upstream `microsat.c`: `getMemory()` can move the clause database with `realloc()` while solver arrays and watch-list pointers still refer to the old allocation; the subsequent `addWatch()` read then accesses freed memory. This is an infrastructure defect in the pinned March_cu implementation, not a SAT/UNSAT result.

RRE now carries an exact-match, fail-closed patch script that rebases all database-relative solver pointers when the allocation moves. The patch and the rebuilt full-CNF workflow are awaiting fresh CI validation. Until that run passes, the K43 partition is **FAILED VALIDATION / OPEN**, no cubes have been independently dual-solved, and no global K43 conclusion follows.

The repository is enabled in Zenodo's GitHub integration (confirmed by the account owner's settings screenshot). No GitHub Release or version-specific Zenodo DOI has yet been verified. The first archival release remains gated on reviewed source, passing CI, and an evidence package with verified hashes and proof scope.

## Mathematical status
RRE has not solved R(5,5). The project baseline is 43 ≤ R(5,5) ≤ 46. No verified K43 witness is recorded in the evidence summarized here. No new global upper-bound proof is recorded here.

## Exact finite checks
- Red K5s are K5s in G; blue K5s are K5s in the complement.
- The McKay reference file is pinned at 328 records, 42 vertices each, 47,888 bytes, SHA-256 067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb. Auditing supplied records does not prove completeness.
- The implemented Angeltveit–McKay excess identity was exhaustively checked on 33,867 labelled simple graphs of orders 1–6 with no counterexample in that finite domain. This does not reproduce the paper's complete proof.
- PR #77 merged at 99380e1ef6b9dec3bb4990f17c787ceea32ec655. Its tests/workflows establish only software and experiment behaviour within their tested scope.

## Restricted proof-backed results
- The earlier 10-core 42→43 pilot reported 10 UNSAT CNFs accepted by DRAT-trim. This excludes those exact encoded extension instances only, assuming archived formulas, proofs, and manifests match.
- Full paired 328-core campaign (run 49092036977; artifact 16666713849): baseline and strengthened arms each recorded 328 UNSAT, 0 SAT, 0 inconclusive; all 328 per-core DRAT-trim checks were accepted. Independent rebuild matched all 328 CNFs and fresh DRAT-trim accepted all 328 proofs. Archive SHA-256 cdba1a6b81512b3343525980b6481b98aaf3b9849bafe7c9ef5d0241284b7787. This is a finite proof-backed exclusion for the exact one-vertex extension encodings of the 328 supplied cores only.
- Compact repair UNSAT results, if validated, exclude only the exact fixed-edge neighbourhood encoded.

- PR #84 Cube-and-Conquer prototype: toy fixture with 3 variables and 8 clauses had one exhaustive cube; CaDiCaL/Kissat returned UNSAT, DRAT-trim converted to LRAT, and CakeLPR accepted the exact LRAT. This verifies only a tiny smoke fixture, not K43-scale proof readiness.
- A 656-record oriented McKay inventory represents 328 supplied graphs plus 328 colour complements; it passed graph6 round-trip and independent/RRE checks. It does not mean 656 distinct isomorphism classes.

## Inconclusive
- K43 campaign run 48993014895 completed with UNKNOWN/timeouts and no verified witness or proof-backed UNSAT. Its artifact is 16629938940 (64,992,844 bytes; SHA-256 34dbd0b1f81e7a6aa6fb51b5de6dda7b4d09ff7616545a474247fc2bb4f2b6da). The older K43–K45 campaign run 48963988170 also reported UNKNOWN across its recorded solver paths.
- Successful workflow conclusion means the experiment job completed, not a mathematical success.
- K24 seed campaign failed with graph6 decoding error: need 276 bits, got 264. The offending record is not diagnosed in this snapshot.
- Ge et al. Example 6.2: the second bitset implementation and regression tests passed CI, examining all 962,598 five-vertex subsets and reproducing 1 red / 11 blue K5s. Raw JSON certificate uploaded as artifact 16667788349 (archive SHA-256 5664a2f7ff4648cf1012afdc659388f34812fa3b2ec6d575429ab26affe82623; JSON SHA-256 ad5ff1382a664b309767d74a695bc2e621b13644ca28137d9267a6f51be5ff02; Example 6.2 payload hash 92caa3099cd04e12eddb8bad2ecbea066b2de746e14c772fa8bec691ec387198). external expert/author review is not yet recorded. Treat as a provisional example-level discrepancy only.
- Timeout, budget exhaustion, memory limit, missing proof, nonzero checker exit, or unverified model is inconclusive.

- PR #84's new K43 campaign and two repair workflows were still pending at the latest inspection; their eventual status is OPEN until terminal and audited.
- Angeltveit–McKay (2026) LP and gluing reproduction is still OPEN. The finite excess-identity test is not a substitute for that proof.

## Evidence needed
A K43 lower-bound witness requires a complete 903-edge graph encoding, stable certificate, SHA-256, independent reconstruction, and exact confirmation that both graph and complement are K5-free.

An upper-bound or nonexistence claim requires a complete mathematical reduction over the claimed domain and proof certificate accepted by an independent checker. Bare solver UNSAT is insufficient. A restricted family proof must be labelled restricted.

## Labels
- **PROVED (finite claim):** exact finite statement and independently checked certificate/exhaustive enumeration.
- **VERIFIED WITNESS:** complete graph independently passes red/blue K5 validation.
- **REPRODUCED:** independent run matches a cited result within stated scope.
- **OBSERVED:** output recorded but not elevated to proof.
- **UNKNOWN:** no mathematical conclusion.
- **FAILED VALIDATION:** candidate/proof did not pass independent checker.
- **OPEN:** not resolved.

Do not use “solved”, “disproved”, “counterexample to the paper”, or “complete classification” unless the full proof obligation is met.


## 2026-12-13 audit update

### Confirmed finite results
- **Paired McKay 328-core campaign (run 49083514920):** baseline artifact 16663644457 and strengthened artifact 16664187941 each contain 328 per-core manifests; both arms report 328 UNSAT, 0 SAT, 0 inconclusive, and 328 DRAT-trim-accepted proofs. All formula/proof hashes matched their manifests. Baseline archive SHA-256: `06c3570573bfc6f7410b153d5e3395dd82ff76e4da4af1f17b86f919fbbec111`; strengthened archive SHA-256: `4880b322e43ad878ac7191f18ade29ed6e4eaf48986054a54db326a13ced6d27`. The 328-core pilot artifact 16664276897 duplicates the baseline CNF/proof pairs.
- **Independent rebuild (run 49094543977, artifact 16667749126):** 328/328 graph-core hashes, CNF rebuild checks, proof hashes, and fresh DRAT-trim checks passed; zero failures. Against the newer baseline artifact, the DIMACS comment metadata differs, but the non-comment clause bodies and proof bytes match 328/328.
- **K42 cut-switch discovery (run 49083514915, artifact 16664276954):** 13,776 candidate attempts, 13,776 rejected by exact K5 verification, zero valid candidates, zero new representatives. Archive SHA-256: `c8ff9d2553608705947322ed43310edc181e51f52dcdc03e8f3a2af566c5b972`.
- **K43 multi-candidate repair (run 49083514905, artifact 16666133781):** 12 unique candidates; 8 repair attempts; 6 candidate-specific UNSAT neighbourhoods with DRAT-trim verification; 2 UNKNOWN; 4 skipped by the attempt cap. All six CNF/proof hashes match the summary. Archive size 517,017,954 bytes; SHA-256: `b45d4368499ea3796c6028bbce57652073ee41c1f426f03950ba9c25d258c48a`. The six UNSAT results exclude only those exact local repair neighbourhoods.
- **Ge et al. Example 6.2 (run 49095201041, artifact 16668282819):** two separate implementations (bitset and explicit Boolean matrix) each examined 962,598 five-vertex subsets and independently returned Example 6.1 = 4 red / 9 blue K5 and Example 6.2 = 1 red / 11 blue K5. The two extra blue K5s are (13,16,17,21,22) and (16,17,21,22,25). Archive SHA-256: `a777afbfecd79e3368f01e99595943ac533f9178c924543308a70aa32065ac5f`. External expert/author review is still pending.
- **Cube-and-Conquer/LRAT smoke test (run 49093263844, artifact 16667860699):** one exhaustive cube over a 3-variable / 8-clause fixture; CaDiCaL and Kissat returned UNSAT; DRAT-trim converted DRAT to LRAT; CakeLPR accepted the LRAT. Archive SHA-256: `70460fbee49869918428fdc49a7074ceb49207455aa888ed31953a7c783d32f1`. This is a toolchain smoke test only.
- **Circulant K43 family (local run 2026-12-13):** all 1,048,576 colour-complement representatives enumerated; 401,930 excluded by the necessary degree bound; 646,646 remaining representatives each have an independently checked monochromatic K5 witness (551,808 red, 94,838 blue); zero unexcluded circulants. Witness CSV SHA-256: `3eb6efb17a964b56cd1a83222bf4ac339ec232b576a0e4c24494f57b8d24a93a`; local archive SHA-256: `036af741426101d54fcc544259226faee477b5b0b07629e1ae1d0882ff875753`. Source and checker are on branch `research/circulant-census-20261213`; its hosted GitHub Actions run has not yet been observed. This excludes circulant K43 graphs only.

### K43 jobs without a conclusion
- Order-43 cross-solver campaign run 48993014895 (artifact 16629938940) completed with all five paths UNKNOWN: DFS and native DFS exhausted 50,000,000 nodes; SAT timed out at 3,600 seconds; Z3 and cvc5 returned UNKNOWN at 1,800 seconds; no DRUP/Alethe proof or verified witness exists. Archive SHA-256: `34dbd0b1f81e7a6aa6fb51b5de6dda7b4d09ff7616545a474247fc2bb4f2b6da`.
- The newer order-43 research campaign run 49083514969 was still in progress at the latest inspection. No result or artifact is recorded until it reaches a terminal state.
- Exact hitting-set-guided repair jobs were cancelled; cancellation is not an UNSAT result.
- PR #76's new Ge audit workflow passed; its broader CI and solver matrix were still in progress at the latest inspection. PR #76 K43 repair workflows were pending without jobs.
- PR #78's earlier K43 campaign and multi-candidate workflows were pending without jobs; its exact repair workflow was cancelled. Its extension pilot, external proof checker, and switch discovery had succeeded.
- PR #84's Cube-and-Conquer smoke, CI, solver integration, external proof checker, extension pilot, and switch discovery succeeded; its K43 research campaign and multi-candidate workflows were pending without jobs; its exact repair workflow was cancelled.

**Global conclusion remains unchanged:** no verified K43 witness; no proof that the 328-core catalogue is complete; no proof that R(5,5) equals any particular value. UNKNOWN, cancellation, and unstarted queued jobs carry no mathematical conclusion.


## Latest workflow poll — 2026-12-13 10:17 UTC

- PR #76 head `d386aa74eafc8bbe2897b15be22e767f0f1ab48b`: CI passed, including the independent 328-core rebuild and fresh DRAT-trim job; the Python test matrix passed on Ubuntu/Windows with Python 3.11/3.12. Solver integration passed on the same matrix, including external Alethe and DRAT-trim checks. Ge two-implementation audit, switch discovery, 10-core extension pilot, and external proof checker also passed.
- PR #76 switch discovery run 49095201050 repeated the earlier 13,776-attempt family. Its `discovery.manifest.json` is byte-identical to the earlier artifact (SHA-256 `81aa4b7764cb7173a195590e4e1f85c463066e1924a7739e67d30355cb3cf697`); it is a duplicate, not new evidence.
- PR #76 extension pilot run 49095200986 completed 10 baseline + 10 strengthened core cases, all 20 UNSAT and proof-verified. This is a small pilot, not a new 328-core campaign.
- PR #76 K43 hitting-set-guided repair run 49095201064 is in progress; K43 multi-candidate run 49095201030 and the general research campaign run 49095201018 are pending.
- PR #84 CI, solver integration, external proof checker, extension pilot, switch discovery, and Cube-and-Conquer smoke test passed. Its multi-candidate repair run 49093263905 is in progress; its general research campaign run 49093263927 is pending; its exact repair run 49093263874 was cancelled.
- PR #78's report, experiment ledger, proof status, related-work review, and presentation notes were updated with `[skip ci]`; no new workflow runs were triggered by those documentation commits.
- The main order-43 cross-solver campaign run 49083514969 remains in progress.

### Automation warning

The repository currently triggers some expensive K43 workflows on broad pull-request changes. Consequently, unrelated Ge-audit/documentation changes started or queued additional K43 repair workflows. These were not intentionally selected as new research experiments. The in-progress repair jobs must be compared against the archived candidate/formula hashes before being treated as new evidence. No available connected GitHub action in this session can cancel a running workflow. Add path filters or explicit manual dispatch to the expensive K43 workflows after these runs reach terminal status; do not trigger another run of an unchanged neighbourhood.
