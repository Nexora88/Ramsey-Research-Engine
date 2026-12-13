# Proof and Evidence Status

**Researcher:** Ahmet Eymen Bakraç  
**Last recorded status:** 2026-12-13 (UTC)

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
