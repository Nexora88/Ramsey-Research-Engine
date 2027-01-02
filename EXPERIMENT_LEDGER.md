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
| Paired 328-core extension | Run 49092036977; artifact 16666713849 | Baseline + strengthened encodings for all supplied cores | Each arm: 328 UNSAT / 0 SAT / 0 inconclusive; 328 DRAT-trim accepted; independent rebuild matched 328 CNFs and fresh DRAT-trim accepted 328 proofs | Restricted to the 328 supplied labelled cores; not catalogue completeness. Archive 3,465,611 bytes; SHA-256 cdba1a6b81512b3343525980b6481b98aaf3b9849bafe7c9ef5d0241284b7787 |
| Inside-out campaign | Run 48966961955 | K22/K24/K26 seeds, switches, excess audit | K22 and K26 completed; K24 failed graph6 decode: need 276 bits, got 264; switch/excess jobs succeeded | K24 output not accepted until diagnosed |
| K43–K45 campaign | Run 48963988170 | Orders 43, 44, 45 | DFS, SAT, SMT, cvc5, native DFS all UNKNOWN; no DRUP/Alethe artifacts | No witness and no nonexistence proof |
| K46 campaign | Job 150605308420 | Order 46 | Was still in progress at last recorded inspection | Recheck before reporting final status |
| PR #76 checks | Runs 48993014914, 48993014821, 48993014758, 48993014761, 48993014834, 48993014792, 48993014767, 48993014895 | Bitset audit, CI, proof checker, multi-candidate repair, extension, order-43 campaign | CI, proof checker, solver integration, switch discovery, extension, multi-candidate repair, and order-43 campaign completed successfully; exact single-neighbourhood job cancelled | K43 campaign itself ended UNKNOWN; no witness/proof. Multi-repair: 12 unique candidates, 8 attempted, 6 proof-checked UNSAT local neighbourhoods, 2 UNKNOWN, 4 skipped. Bitset tests passed; raw certificate workflow added in commit ca1f105c4e0296f7aa9365026908ff6fcc55177d and must finish |
| PR #70 checks | Runs 48993089153, 48993089156, 48993089186, 48993089168, 48993089151, 48993089118, 48993089150 | Compact repair, CI, proofs, discovery, extension, targeted repair | Historical statuses only; refresh from GitHub before quoting | Do not reuse local UNSAT claims without the exact formula/proof pair |

| PR #84 Cube-and-Conquer smoke | Run 49093263844; artifact 16667860699 | March_cu → CaDiCaL/Kissat → DRAT-trim LRAT conversion → CakeLPR | 17 unit tests passed; one exhaustive cube on a 3-variable / 8-clause toy CNF; CakeLPR accepted LRAT | Prototype plumbing verified only on toy fixture, not K43-scale. Artifact 6,668 bytes; SHA-256 70460fbee49869918428fdc49a7074ceb49207455aa888ed31953a7c783d32f1 |
| PR #84 K43 jobs | Runs 49093263927, 49093263905, 49093263874 | Research campaign and repair workflows | Pending at last inspection | No conclusions until terminal status and artifact review |
| K42 oriented inventory | Run 49093263896; artifact 16667880564 | 328 supplied graphs + their colour complements | 656 oriented records; all source/complement records passed round-trip and independent/RRE verification | 656 is not 656 independent isomorphism classes; catalogue remains incomplete/unknown |

## Archived K43–K45 artifacts
Run 48963988170 recorded:
| Order | Artifact ID | Bytes | Status |
|---:|---:|---:|---|
| 43 | 16618226095 | 64,992,852 | All recorded solver paths UNKNOWN |
| 44 | 16617958214 | 73,226,224 | All recorded solver paths UNKNOWN |
| 45 | 16623331285 | 82,244,060 | All recorded solver paths UNKNOWN |

Recorded limits included 100,000,000 SAT conflicts, 1,800,000 ms SMT timeout, 3,600 seconds wall time, and 1,800 seconds proof timeout. These are resource settings, not evidence of exhaustive search. Inspect manifests before publication.

## Ge et al. Example 6.2 audit

PR #76's second implementation uses integer adjacency bitsets rather than the original colour-matrix enumeration. Its regression suite examined all 962,598 five-vertex subsets and recorded Example 6.2 as 1 red K5 and 11 blue K5s, with two additional blue tuples pinned. CI and related PR checks passed. Raw JSON certificate uploaded as artifact 16667788349. Archive SHA-256 5664a2f7ff4648cf1012afdc659388f34812fa3b2ec6d575429ab26affe82623; JSON SHA-256 ad5ff1382a664b309767d74a695bc2e621b13644ca28137d9267a6f51be5ff02; Example 6.2 payload hash 92caa3099cd04e12eddb8bad2ecbea066b2de746e14c772fa8bec691ec387198. No independent external graph theorist or paper author review is recorded yet. The discrepancy is limited to the finite example count, not the paper's main theorem.

## Content-addressed experiment cache
Recommended key: SHA-256 of schema version, source graph hash, generator/version, normalized parameters, seed, canonicalizer identity, formula-builder version, and formula hash.

Store immutable records, inputs, formulas, artifacts, and an index mapping exact keys to experiment IDs. Normalize parameters and explicit defaults. Include seeds and tool hashes. Revalidate artifact checksums and proof/witness checks before reuse. UNKNOWN and failed runs may be cached as historical attempts, never as mathematical exclusions. A larger budget is a new configuration linked to its predecessor. Never overwrite a completed manifest.

## Next sequence
1. Complete the new raw Ge Example 6.2 certificate workflow and arrange independent external review.
2. Poll PR #84 K43 workflows to terminal state and inspect their exact artifacts; do not rerun already proof-excluded hitting-set neighbourhoods.
3. Diagnose the K24 source record and producer-side truncation; preserve the malformed original.
4. Formalise K42 catalogue coverage: canonicalise under vertex permutations and colour swap, and prove coverage by exhaustive generation or a structural reduction before making any all-core claim.
5. Reproduce one exact-rational LP and gluing example from the 2026 paper.
6. Freeze all run manifests, CNFs, DRUP/LRAT/Alethe proofs, raw solver logs, tool versions, and failed/UNKNOWN records in a content-addressed archive.
7. Only then finalise the report, poster, and oral-presentation materials.

Never delete failed runs. Append a superseding record and explain corrections.


## Current audit snapshot — 2026-12-13

| Experiment | Run / artifact | Re-audited result | Scope / interpretation |
|---|---|---|---|
| Paired 328-core baseline | Run 49083514920; artifact 16663644457 | 328 UNSAT, 0 SAT, 0 inconclusive; 328 DRAT-trim accepted; all manifest CNF/proof hashes match. ZIP SHA-256 `06c3570573bfc6f7410b153d5e3395dd82ff76e4da4af1f17b86f919fbbec111`. | Exact one-vertex extensions of the 328 supplied representatives only. |
| Paired 328-core strengthened | Run 49083514920; artifact 16664187941 | 328 UNSAT, 0 SAT, 0 inconclusive; 328 DRAT-trim accepted; 84 neighborhood interval constraints per core. ZIP SHA-256 `4880b322e43ad878ac7191f18ade29ed6e4eaf48986054a54db326a13ced6d27`. | Same 328 core identities as baseline; strengthened encoding only. |
| Independent 328 rebuild | Run 49094543977; artifact 16667749126 | 328/328 core hashes, CNF rebuild checks, proof hashes, and fresh DRAT-trim checks; zero failures. ZIP SHA-256 `e2107f750d76589689083ae96e357e4856e2ceb055fa3f2e3ac96e1dcef0ca50`. | Newer baseline DIMACS comment metadata differs; non-comment clauses and proof bytes match 328/328. |
| K42 single-vertex cut discovery | Run 49083514915; artifact 16664276954 | 13,776 attempts; 13,776 exact-K5 rejections; 0 valid candidates; 0 new representatives. ZIP SHA-256 `c8ff9d2553608705947322ed43310edc181e51f52dcdc03e8f3a2af566c5b972`. | Only the documented cut-{v} toggle family. |
| K43 multi-candidate repair | Run 49083514905; artifact 16666133781 | 12 unique candidates; 8 attempts; 6 verified local UNSAT; 2 UNKNOWN; 4 skipped. ZIP SHA-256 `b45d4368499ea3796c6028bbce57652073ee41c1f426f03950ba9c25d258c48a`. | The six UNSAT results exclude only their candidate-specific repair neighbourhoods. Do not rerun unchanged neighbourhoods. |
| Ge et al. Example 6.2, two implementations | Run 49095201041; artifact 16668282819 | Both bitset and explicit-matrix implementations enumerate 962,598 five-sets; Example 6.2 = 1 red / 11 blue K5. ZIP SHA-256 `a777afbfecd79e3368f01e99595943ac533f9178c924543308a70aa32065ac5f`. | Example-level discrepancy only; external author/expert review pending. |
| Cube-and-Conquer/LRAT smoke | Run 49093263844; artifact 16667860699 | One exhaustive cube, 3 variables, 8 clauses; CaDiCaL/Kissat UNSAT; DRAT→LRAT; CakeLPR accepted. ZIP SHA-256 `70460fbee49869918428fdc49a7074ceb49207455aa888ed31953a7c783d32f1`. | Toy toolchain test, not K43-scale. |
| K43 circulant census | Local C++20 + independent Python run; branch `research/circulant-census-20261213` | 1,048,576 colour-complement representatives; 401,930 degree-excluded; 646,646 K5 witnesses (551,808 red / 94,838 blue); 0 unexcluded. CSV SHA-256 `3eb6efb17a964b56cd1a83222bf4ac339ec232b576a0e4c24494f57b8d24a93a`; local archive SHA-256 `036af741426101d54fcc544259226faee477b5b0b07629e1ae1d0882ff875753`. | Complete exclusion of the circulant family only. Hosted Actions run not yet observed. |
| K43 full order-43 cross-solver | Run 48993014895; artifact 16629938940 | DFS/native DFS 50M nodes; SAT 3,600s timeout; Z3/cvc5 UNKNOWN at 1,800s; no proof/witness. ZIP SHA-256 `34dbd0b1f81e7a6aa6fb51b5de6dda7b4d09ff7616545a474247fc2bb4f2b6da`. | Inconclusive; no global conclusion. |
| Current order-43 campaign | Run 49083514969 | In progress at 2026-12-13 latest poll. | Await terminal status and artifact; do not infer a result. |

### Repeat-control rule

The six proof-checked K43 repair neighbourhoods from run 49083514905 are closed for the current formula. Re-run only if the graph candidate, movable set, constraints, or mathematical rationale changes and the new formula hash is recorded. The two UNKNOWN cases are not exclusions; any continuation must be a new budget/configuration linked to the old manifest, not an overwrite. The four skipped candidates remain untested but lower priority than the two UNKNOWN cases and the newly completed circulant-family exclusion.

### External research leads (not yet RRE-verified)

- The public Ramsey Graph Repository lists 656 known order-42 (5,5)-graphs, described as 328 complementary pairs; it explicitly says completeness is conjectured, not proved.
- An independent open-source project reports a two-edge-toggle scan over 242,870,880 unordered edge pairs around 656 colourings, with 11,136 valid endpoints and no one-vertex extension. RRE has inspected the source outline but has not independently reproduced the run or its proof scope.
- The same project reports DRAT-certified restrictions on several automorphism classes. RRE has not independently checked those certificates.
- A separate project reports a complete circulant census. RRE has now independently reproduced the restricted-family exclusion with its own C++20 enumerator and direct Python witness checker; this does not validate every additional claim made by that project.
- Reddit searches did not surface a new, independently checkable mathematical result. Informal discussions are not used as evidence.


### Latest workflow poll — 2026-12-13 10:17 UTC

| PR / run | State | Interpretation |
|---|---|---|
| PR #76 CI 49095201031 | Success | Independent 328-core rebuild + fresh DRAT-trim and Ubuntu/Windows Python 3.11/3.12 test matrix passed. |
| PR #76 solver integration 49095201075 | Success | OS/Python solver matrix and external Alethe/DRAT-trim checks passed. |
| PR #76 Ge audit 49095201041 | Success | Both exhaustive implementations and raw certificate artifact passed. |
| PR #76 switch discovery 49095201050 | Success | Repeated 13,776-attempt family; manifest is byte-identical to earlier run, so duplicate only. |
| PR #76 extension pilot 49095200986 | Success | 10 baseline + 10 strengthened cases, all 20 UNSAT/proof-verified; small pilot only. |
| PR #76 exact hitting-set repair 49095201064 | In progress | Auto-triggered after unrelated PR change; compare candidate/formula hashes to closed neighbourhoods before accepting any output. |
| PR #76 multi-candidate repair 49095201030 | Pending | No job output yet; avoid treating as a new experiment unless candidate/formula hashes differ. |
| PR #76 general research campaign 49095201018 | Pending | No result. |
| PR #84 multi-candidate repair 49093263905 | In progress | Auto-triggered; candidate/hash comparison required. |
| PR #84 general research campaign 49093263927 | Pending | No result. |
| Main order-43 research campaign 49083514969 | In progress | No terminal result/artifact yet. |

**Workflow hygiene:** Broad PR triggers caused unintended K43 reruns. Once the current runs finish, add path filters or manual dispatch to prevent documentation/Ge-audit commits from re-running closed hitting-set neighbourhoods.


## Latest archived experiments

| K42 one-vertex-cut switch discovery | [Run 52369659326](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52369659326); artifact `18079843820` | 328 supplied order-42 records; 13,776 single-vertex-cut switch attempts | 13,776 rejected by exact K5 verifier; 0 valid candidates; 0 new canonical representatives; 0 duplicates | Negative result for this tested transformation family only; does not establish catalogue completeness or rule out other transformations. ZIP SHA-256: `9faf00c0b312e50f5e8162cca7cb27ecc1337a67df1d1ec6f8d49f0e62cfe7bf`; manifest SHA-256: `81aa4b7764cb7173a195590e4e1f85c463066e1924a7739e67d30355cb3cf697`. |

## Latest 2026-12-28 records


| K42 single-vertex-cut switch discovery | [Run 52369659326](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52369659326); artifact 18079843820; commit `830b30ae3958076587ea4ef01fcd3c282187794a` | All 328 supplied order-42 records and every one-vertex cut toggle (13,776 attempts) | 13,776 rejected by exact K5 verifier; 0 valid candidates; 0 new representatives; 0 duplicates | The tested switch family yielded no valid candidate. This does not establish catalogue completeness, rule out other transformations, or alter the known Ramsey interval. ZIP SHA-256: `9faf00c0b312e50f5e8162cca7cb27ecc1337a67df1d1ec6f8d49f0e62cfe7bf`; manifest SHA-256: `81aa4b7764cb7173a195590e4e1f85c463066e1924a7739e67d30355cb3cf697`. |
| K43 full-CNF March_cu partition retry | [Run 52369659273](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52369659273) | Exact 903-variable / 1,925,196-clause parent CNF; pinned March_cu with ASAN/UBSAN and RRE pointer-rebasing patch | Timed out after the 18,000-second budget; no complete partition or child-solver result was accepted | Not evidence of SAT or UNSAT. Do not claim full coverage until the partition verifier passes and every cube has two independent terminal solver outcomes. |
| External DRAT-trim smoke check (historical) | [Run 52369659344](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52369659344) | 10-variable / 12-clause forced-red K5 toy CNF | Internal checker and DRAT-trim accepted the one-line proof; 6 targeted tests passed; Ruff failed on two lint findings | Only a tiny proof-pipeline smoke test. Not K43 evidence. Ruff findings were corrected in later commits; re-run pending. |

## K43 March_cu diagnostic update — 2027-01-02

The full 903-variable / 1,925,196-clause parent-CNF run reached its 18,000-second wall-clock limit without producing a verified complete partition. Instrumentation records process memory (VmSize, VmRSS, VmHWM) and redirects solver output to files; the available evidence does not establish an out-of-memory failure. The timeout is therefore recorded as inconclusive. The next experiment must compare branching/lookahead and cube-splitting configurations on the same hashed parent CNF, with per-cube depth, size, elapsed time, peak RSS, and partition-coverage checks. No K43 nonexistence claim follows.
