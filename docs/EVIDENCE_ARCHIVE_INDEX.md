# RRE research evidence archive index

**Snapshot date:** 2026-12-29 (includes the verified K42 switch-family artifact; verify retention at release time)  
**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**Scientific status:** the known interval remains \(43 \le R(5,5) \le 46\). None of the benchmark artifacts below establishes a new Ramsey-number bound.

## Verified evidence packages

| Package | Workflow / source | Artifact ID | SHA-256 | Current retention |
| K42 one-vertex-cut switch family | [Run 52369659326](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52369659326) | 18079843820 | `9faf00c0b312e50f5e8162cca7cb27ecc1337a67df1d1ec6f8d49f0e62cfe7bf` | Verify actual retention in GitHub before release |
|---|---|---:|---|---|
| 328 McKay fixed-core extensions | [Run 47616472533](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47616472533), commit `6ae61ab467662b37257986db81027dbe6d084ae9` | 15973308634 | `b10d8a2b170c4e0247a92002d1be7bb059e1a0153f5417a2ad10d7c1549c5943` | 2027-01-05 |
| K43 five-engine research campaign | [Run 47636792582](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47636792582), RRE revision `f35a9fe07b8c631e956c21898ae0253fc83bff09` | 15991257985 | `e8556dfdec3f918c8897fde8713ee6b178fb344e16eeb9cbbda60c7519057b96` | 2027-01-05 |
| Energy 12 targeted repair | [Run 47636792581](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47636792581), commit `b9ff0d0eaaa99988613b9d0ec11ade539bea4ea8` | 15988495566 | `d9e6e8c63c6ab25f8504325d6c10b5f0a6d08085828e5ba1c262ffa33060774f` | 2027-03-06 |
| Energy 13 targeted repair | [Run 47636792581](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47636792581), commit `b9ff0d0eaaa99988613b9d0ec11ade539bea4ea8` | 15987926885 | `7b502412ee17eef36202213cda8085a3741e1658c10f84a867e4650054dfc893` | 2027-03-06 |
| C++20 DFS orders 43–44 | [Run 47567562119](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47567562119), commit `d481d8b8c2a4d09f21a8ecf51b291918ebc49102` | 15953240351 | `0fec14e1f3e19cd603ff027e60b14622d57da0918078aa6348d44f23f095514f` | 2027-01-04 |
| C++20 DFS orders 45–46 | [Run 47567562119](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47567562119), commit `d481d8b8c2a4d09f21a8ecf51b291918ebc49102` | 15952856440 | `7b23d0177fe2629b98fbb04dd86de3139700c874c26fe12f06a742664500355b` | 2027-01-04 |

The ZIP digests above were recomputed after downloading the artifacts and matched the digests returned by GitHub's artifact API.

## Package-specific verification

### McKay 328 fixed-core extension archive

The 3,336,852-byte ZIP contains 328 CNFs, 328 DRUP proofs, 328 per-core manifests, a campaign summary and checkpoint. A local audit checked:
- 328/328 terminal UNSAT records;
- 328/328 `proof_verified=true`;
- 328/328 external DRAT-trim statuses equal `verified`, with explicit `s VERIFIED` output;
- every CNF hash against its per-core manifest and campaign summary;
- every DRUP hash against its per-core manifest and campaign summary;
- zero mismatches.

Scope is limited to the supplied catalogue and the fixed-core one-vertex extension encoding. This is not an exhaustive classification of all 42-vertex cores.

### K43 five-engine research campaign

The order-43 campaign artifact was downloaded and its ZIP digest matched GitHub's artifact API. The campaign manifest and comparison manifest hashes match. The SAT CNF, both SMT2 formula copies, cvc5 manifest and Z3 manifest hashes were recomputed and matched their recorded values. Python DFS, C++20 DFS, Glucose 4, Z3 and cvc5 all returned UNKNOWN/budget-exhausted outcomes; no SAT witness, DRUP proof or Alethe proof was produced. See [the detailed campaign report](R55_ORDER43_CAMPAIGN_47636792582.md).

### Energy 12 and 13 five-million-conflict repair archives

Both ZIPs were inspected. All five entries in each internal SHA-256 manifest matched the extracted bytes. Glucose 4 and CaDiCaL 1.9.5 returned UNKNOWN at their conflict budgets; Kissat 4.0.4 timed out at the wall-clock limit. The partial Kissat DRAT streams are not certified proofs. Full metrics and scope are in [the 5M benchmark report](EXOO_ENERGY12_13_5M_RESULTS.md).

### C++20 DFS benchmark archives

Both JSON payloads were inspected. All eight configurations show exact Python/native parity at one million decision nodes, with budget exhaustion and no witness. Native throughput ranges from 86.25M to 115.09M nodes/s. See [the C++20 benchmark report](CXX20_NATIVE_BENCHMARK.md).

### Ge et al. Example 6.2 counting audit

The repository contains two independent implementations and a raw JSON certificate workflow. The recorded result is 1 red and 11 blue K5s for the construction as written, compared with 1 red and 8 blue stated in Example 6.2. This is an example-level discrepancy pending independent external review, not a theorem correction. The reported discrepancy is 1 red and 11 blue K5s for the construction as written, versus 1 red and 8 blue stated in Example 6.2. It does not affect the Ramsey bounds.

## Permanent publication status

As of the 2026-12-23 repository snapshot, no verified permanent GitHub Release or Zenodo DOI is recorded. The PR #96 evidence ledger adds further artifact IDs and hashes, including independent 328-core proof re-audit, candidate-neighbourhood repairs, and restricted structured K43/K44 families. Those exact records must be incorporated into the immutable release after digest and embedded-manifest validation. Actions artifacts remain temporary and must not be treated as a permanent research archive.

Recommended publication sequence:
1. Merge the documentation and reproducibility PRs only after all CI checks pass.
2. Download the exact artifacts and verify their SHA-256 digests and internal manifests.
3. Publish the unchanged raw ZIPs, source commit identifiers, reports, and checksums in a versioned GitHub Release.
4. Deposit that release and metadata in Zenodo to obtain a DOI.
5. Cite the DOI and repository commit in any paper or preprint.

Do not remove the scope limitations when publishing. The archive is a reproducibility and benchmark record, not a proof that R(5,5) has been solved.


## PR #96 evidence extension

The merged [PR #96 evidence ledger](../EVIDENCE_PR96_2026-12-22.md) is the authoritative index for its additional artifacts. It records an independent rebuild and fresh DRAT-trim audit of the 328 supplied fixed-core instances, candidate-specific repair neighbourhoods, and structured three-block/two-block K43/K44 formulas. These records must retain their formula-level scope; a restricted two-block K44 UNSAT proof is not a proof of unrestricted K44 nonexistence. The ledger also documents exact artifact identifiers, ZIP hashes, formula hashes, proof hashes, and retention dates.

## Release blockers

- [ ] Download and verify the exact PR #96 artifact set before the earliest stated expiry (2027-01-05).
- [ ] Verify the local circulant census archive and source revision, then decide whether it belongs in the permanent evidence package; it is not treated as publication-grade evidence in the current manuscript.
- [ ] Generate the versioned release only after the artifact manifest is complete.
- [ ] Confirm Zenodo integration and DOI resolution; until then, no DOI is claimed.


### K42 one-vertex-cut switch family — 29 December 2026

Run [52369659326](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52369659326) tested 13,776 single-vertex-cut switch attempts across 328 supplied order-42 records. The exact K5 verifier rejected all 13,776; there were zero valid candidates, zero new canonical representatives, and zero duplicates. Artifact ID: `18079843820`. ZIP SHA-256: `9faf00c0b312e50f5e8162cca7cb27ecc1337a67df1d1ec6f8d49f0e62cfe7bf`. Manifest SHA-256: `81aa4b7764cb7173a195590e4e1f85c463066e1924a7739e67d30355cb3cf697`. This is a negative result for the tested switch family only; it does not establish catalogue completeness or exclude other transformations. Verify artifact availability and retention again before preparing a permanent release.

## R(5,5) order 43–46 campaign — 2026-12-27

Run [52083753908](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52083753908) completed all four order-specific jobs and uploaded artifacts for orders 43–46. The final job summaries report DFS, SAT, SMT, cvc5, and native DFS as UNKNOWN for every order; no DRUP/Alethe proof or verified witness was emitted. This is a completed-but-inconclusive experiment, not a new Ramsey bound. GitHub-reported ZIP digests, artifact IDs, retention dates, and audit checklist are recorded in [the campaign report](../research/R55_ORDER43_46_CAMPAIGN_52083753908.md). The ZIPs and embedded manifests still require independent download and verification before permanent publication.


## K42 Kempe and energy-landscape baseline audit — 2026-12-27

Run [52136754871](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52136754871) produced a 500-trial Kempe discovery artifact and a four-start energy-landscape artifact. The Kempe search sampled 500 alternating cycles across 328 supplied K42 records; all 500 switched graphs failed exact K5-free verification with a red K5 witness, yielding zero new canonical classes. The baseline energy archive exposed a proposal-starvation problem: only 52/400 four-cycle and 30/400 Kempe-cycle proposals were valid, with only 9 and 7 local probes actually evaluated respectively. The cycle families accepted zero moves. This invalidates the strength of the original local-minimum comparison, not the underlying graph verifications. The correction and follow-up experiment are documented in [the baseline audit](../research/K42_ENERGY_LANDSCAPE_BASELINE_AUDIT_52136754871.md); corrected run evidence must be added after it completes.


## Independent McKay 328-core re-audit — 2026-12-27

The CI job in [run 52136754871](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52136754871) independently rebuilt all 328 fixed-core CNFs and freshly verified all 328 DRAT proofs with external DRAT-trim. The downloaded 49,931-byte report ZIP (artifact ID `17987016416`) has SHA-256 `d4d9d6d35b2fc95afe2ac5ba4dc17bb8f3551d352b8a03a7cd8c8b81f9ba2f37`; the extracted report records 328 exact CNF matches, 328 fresh proof verifications, zero failures, and 75.642 seconds elapsed. The independent audit is documented in [the detailed report](../research/MCKAY_328_INDEPENDENT_AUDIT_52136754871.md). Scope remains the 328 supplied fixed labelled cores only, not unrestricted K43 nonexistence.


## K43 repair and structural campaign status — 2026-12-28

The latest PR #106 batch is recorded in [the 2026-12-28 campaign report](../research/K43_REPAIR_AND_STRUCTURAL_CAMPAIGN_STATUS_2026-12-28.md). CI, solver integration, external proof checker, McKay switch discovery, and the 42-to-43 extension pilot succeeded. The 12-candidate restricted repair completed with six candidate-neighbourhood UNSAT results reported verified by pinned DRAT-trim, two UNKNOWN, four repair-attempt-cap outcomes, and no verified K43 witness. The larger 100-million-conflict exact repair completed but returned UNKNOWN (603 variables, 499,914 clauses, 18 movable / 25 frozen vertices); artifact 18006655884, GitHub ZIP SHA-256 `5b5970d1c506e0fcdb0306f8011eee1ef57a924f06443ea3d55a7a28c1d9c162`. The Gauthier/gluing/cycle campaign was cancelled by a runner shutdown signal before the research command completed; upload was skipped and no structural artifact exists for that run. These results do not change `43 ≤ R(5,5) ≤ 46` and do not establish unrestricted K43 impossibility. PR #106 remains draft and unmerged pending audit.

## PR #106 current-head audit — 2026-12-28

The latest PR head `0cd1f5e76e0396a281d2750bc4ac94d4264e5ffe` has a new detailed audit in [PR106_CURRENT_HEAD_AUDIT_2026-12-28.md](../research/PR106_CURRENT_HEAD_AUDIT_2026-12-28.md). It records a fresh independent rebuild and DRAT-trim verification of all 328 supplied McKay fixed-core CNFs (328 exact matches, 328 fresh proof checks, zero failures); the corrected 12-start K42 energy campaign (3,000/3,000 valid proposals per move family, best energy 10, no zero-energy graph); zero new K42 classes in the 500-trial Kempe campaign and zero valid candidates in 13,776 single-vertex-cut attempts; and a ten-core extension pilot with 20/20 baseline/interval UNSAT proofs externally verified. Downloaded ZIP digests are recorded in the report. Three larger current-head workflows (K43 exact repair, multi-candidate repair, and Gauthier/gluing/cycles) were still pending at the snapshot. These results do not change `43 ≤ R(5,5) ≤ 46` and do not prove unrestricted K43 impossibility.

## Latest PR #106 head evidence — 2026-12-28

The current PR head is 9b1f103a604e4af443a2a3603e6762aa440b523a. CI run https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52309930345 completed all seven jobs successfully. Its evidence includes: 328/328 independently rebuilt McKay fixed-core CNFs and 328/328 fresh DRAT-trim verifications (zero failures); corrected 12-start energy campaign with 3,000/3,000 valid proposals for each of three move families and best energy 10; 500 Kempe trials with zero new classes; and a validated 656-record oriented inventory (328 source graphs plus complements).

The ten-core 42-to-43 extension pilot https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52309930378 produced 20/20 externally verified UNSAT proofs (10 baseline, 10 neighbourhood-interval constrained). This is a bounded pilot, not complete K42 coverage. The single-vertex-cut run https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52309930383 tested 13,776 transformations; all were rejected by exact K5 verification, with zero new representatives.

The new-head exact K43 repair https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52309930313, multi-candidate repair https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52309930397, and Gauthier/gluing/cycle campaign https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52309930451 were pending without jobs at the latest poll. The prior structural attempt was cancelled before artifact upload, so it supplied no certificates. Full artifact hashes and detailed interpretations are recorded in the current-head audit.

Important budget clarification for the earlier 12-candidate repair: the campaign allowed eight repair attempts total. The first eight candidates used that allowance; the last four (circulant-sa-01, circulant-sa-07, circulant-sa-05, circulant-sa-04) were skipped (repair_skipped=true), not solver-UNSAT. The six verified UNSAT results remain limited to their individual candidate-specific neighbourhoods.

These results do not change 43 ≤ R(5,5) ≤ 46 and do not establish unrestricted K43 impossibility. Actions artifacts are temporary; permanent release/DOI publication remains outstanding.

## K43 March_cu diagnostic update — 2027-01-02

The exact parent CNF has 903 variables and 1,925,196 clauses (SHA-256 `4b931bc6fc5d50900b9f6920375dec5281ef23c2ff44199854ef1836288c296c`). The full March_cu attempt exhausted an 18,000-second wall-clock budget and did not produce a complete, independently verified partition. Memory telemetry was added, but the observed data do not demonstrate an OOM event. The run is inconclusive; a full dual-solver cube campaign cannot start until the partition is complete and its coverage verifier passes. Follow-up runs should vary split heuristics/lookahead and record cube-count/depth distributions, per-cube runtime, peak RSS, and solver progress under fixed resource budgets.
