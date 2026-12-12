# Proof and Evidence Status

**Researcher:** Ahmet Eymen Bakraç  
**Last recorded status:** 2026-12-12 (UTC)

## Mathematical status
RRE has not solved R(5,5). The project baseline is 43 ≤ R(5,5) ≤ 46. No verified K43 witness is recorded in the evidence summarized here. No new global upper-bound proof is recorded here.

## Exact finite checks
- Red K5s are K5s in G; blue K5s are K5s in the complement.
- The McKay reference file is pinned at 328 records, 42 vertices each, 47,888 bytes, SHA-256 067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb. Auditing supplied records does not prove completeness.
- The implemented Angeltveit–McKay excess identity was exhaustively checked on 33,867 labelled simple graphs of orders 1–6 with no counterexample in that finite domain. This does not reproduce the paper's complete proof.
- PR #77 merged at 99380e1ef6b9dec3bb4990f17c787ceea32ec655. Its tests/workflows establish only software and experiment behaviour within their tested scope.

## Restricted proof-backed results
- The earlier 10-core 42→43 pilot reported 10 UNSAT CNFs accepted by DRAT-trim. This excludes those exact encoded extension instances only, assuming archived formulas, proofs, and manifests match.
- Later 328-core rebuild/proof-audit jobs reported success. Before claiming every core is proof-backed excluded, inspect per-core manifest, formula hash, proof hash, and checker output.
- Compact repair UNSAT results, if validated, exclude only the exact fixed-edge neighbourhood encoded.

## Inconclusive
- K43, K44, K45 campaign run 48963988170 reported UNKNOWN for DFS, SAT, SMT, cvc5, and native DFS. No DRUP/Alethe artifacts were emitted in recorded logs. Neither SAT nor UNSAT follows.
- Successful workflow conclusion means the experiment job completed, not a mathematical success.
- K24 seed campaign failed with graph6 decoding error: need 276 bits, got 264. The offending record is not diagnosed in this snapshot.
- Ge et al. Example 6.2 discrepancy in PR #76 remains under review.
- Timeout, budget exhaustion, memory limit, missing proof, nonzero checker exit, or unverified model is inconclusive.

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
