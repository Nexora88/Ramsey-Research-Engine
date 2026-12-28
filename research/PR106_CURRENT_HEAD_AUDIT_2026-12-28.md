# PR #106 current-head experiment audit — 2026-12-28

**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**PR:** [#106](https://github.com/Nexora88/Ramsey-Research-Engine/pull/106)  
**Audited PR head:** `0cd1f5e76e0396a281d2750bc4ac94d4264e5ffe`  
**Scientific conclusion:** no new Ramsey bound, no verified K43 witness, and no unrestricted K43 impossibility proof. The established interval remains \(43 \le R(5,5) \le 46\).

## Executive result

The current PR head has a clean CI, solver-integration, and external-proof-checker result. More importantly, the fresh independent McKay audit rebuilt all 328 fixed-core CNFs exactly and freshly verified all 328 DRAT proofs with zero failures. The corrected K42 energy campaign now has a 100% valid-proposal rate for all three move families, fixing the proposal-starvation flaw in the earlier baseline. Neither bounded search found a zero-energy K42 witness or a new canonical K42 class.

The K43 exact repair, multi-candidate repair, and structural Gauthier/gluing/cycle workflows were still pending with no jobs or artifacts when this snapshot was taken. The prior structural run 52137406754 had been cancelled by a runner shutdown signal, so it produced no certificates.

## Workflow ledger for PR head 0cd1f5e

| Run | Workflow | Result | Interpretation |
|---|---|---|---|
| [52304048570](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52304048570) | CI | success; 7/7 jobs | Linux/Windows Python 3.11/3.12 tests, corrected K42 energy, Kempe campaign, and independent 328-core audit all passed. |
| [52304048641](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52304048641) | Solver integration | success; 6/6 jobs | Linux/Windows solver matrix plus external Alethe and DRAT-trim checks passed. |
| [52304048584](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52304048584) | External proof checker | success | External proof-checker job passed. |
| [52304048598](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52304048598) | McKay 42-vertex switch discovery | success | 13,776 single-vertex-cut attempts; 13,776 rejected by exact K5 verifier; zero valid candidates and zero new representatives. |
| [52304048657](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52304048657) | McKay 42-to-43 extension pilot | success | Ten catalogue cores in the baseline encoding and the same ten with neighbourhood interval constraints; all 20 UNSAT proofs marked verified by external DRAT-trim. This is a ten-core pilot, not all 328 cores. |
| [52304048590](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52304048590) | K43 exact hitting-set repair | pending at snapshot | No job or artifact had appeared. |
| [52304048696](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52304048696) | K43 multi-candidate repair | pending at snapshot | No job or artifact had appeared. |
| [52304048604](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52304048604) | Gauthier / gluing / 6- and 8-cycle structural campaign | pending at snapshot | No job or artifact had appeared. The earlier run 52137406754 was cancelled before artifact upload. |

## Fresh independent McKay 328-core proof audit

Run [52304048570](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52304048570), artifact ID `18052773778`:

- 328 records processed.
- 328/328 independently rebuilt CNFs matched the recorded CNF hashes exactly.
- 328/328 DRAT proofs freshly accepted by external DRAT-trim.
- Zero failures.
- Standalone Python implementation; no imports from the RRE package.
- Elapsed time: 65.732 seconds.
- Artifact ZIP: 49,961 bytes; SHA-256 `518a5a981bf2d6e8ae68696be63d17e8b503a8505c9d2a0eb7d3278c5405ae45`.

This independently validates the fixed-core one-vertex extension exclusions for the supplied 328 labelled McKay records. It does not establish that the 328 records are every possible K42 core, so it is not a global K43 nonexistence proof.

## Corrected K42 energy landscape

Run [52304048570](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52304048570), artifact ID `18053219258`, ZIP SHA-256 `56cf64b59391712bcc69aea8a78ebe58108c463027e0b776761f2dcdd2edf532`.

Configuration: 12 shared starts, 250 proposals per start and move family, 64 local probes, 128 escape steps, seed 20261226. The internal energy JSON hash matches its manifest.

| Move family | Valid proposals | Accepted moves | Sampled local minima | Escape successes |
|---|---:|---:|---:|---:|
| Four-cycle | 3,000/3,000 | 477 | 3/12 | 1/3 |
| Kempe-cycle | 3,000/3,000 | 137 | 7/12 | 1/7 |
| Multi-edge | 3,000/3,000 | 604 | 1/12 | 1/1 |

All families reached 100% proposal validity and all configured local probes were executed. Best energy was 10; no zero-energy graph was found. These are bounded randomized comparisons, not exhaustive neighbourhood-minimality claims and not a nonexistence proof.

## Kempe and cut-switch discovery

The corrected CI Kempe campaign artifact ID `18052952708`, ZIP SHA-256 `c29be9397affebaed6a85ae251616b66ec356ec3f9ae15fe6552c93df734c911`, records 500 bounded alternating-cycle trials over the 328-record source catalogue and zero new canonical K42 classes.

The separate switch-discovery artifact ID `18052099479`, ZIP SHA-256 `c66cc6620e3ac3e3936823f09e3cdfd4523a49420374c737c44499e5629368`, records 13,776 single-vertex-cut transformations, all rejected by the exact K5 verifier, with zero valid candidates and zero new representatives.

These zero-yield results describe only the tested move families, catalogue and seeds.

## Ten-core 42-to-43 extension pilot

Run [52304048657](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52304048657), artifact ID `18053407472`, 771,287 bytes, GitHub ZIP SHA-256 `695ada892fe9ce870605f547c2061deaa53944bedebfe4cf5e726af6b45489d4`.

- Baseline fixed-core extension: 10/10 UNSAT, 10/10 external DRAT-trim verified.
- Neighbourhood-interval constrained extension: 10/10 UNSAT, 10/10 external DRAT-trim verified.
- The downloaded archive's 20 CNF and DRUP file hashes all match their respective manifests.
- Scope: the first ten selected records of the supplied catalogue only.

This is a proof-checked pilot of the encoding and interval constraints, not an exhaustive result over all 328 cores or all possible K42 graphs.

## Artifact ledger

| Evidence | Artifact ID | ZIP size | ZIP SHA-256 |
|---|---:|---:|---|
| Corrected energy landscape | 18053219258 | 21,396 bytes | `56cf64b59391712bcc69aea8a78ebe58108c463027e0b776761f2dcdd2edf532` |
| Kempe cycle campaign | 18052952708 | 59,213 bytes | `c29be9397affebaed6a85ae251616b66ec356ec3f9ae15fe6552c93df734c911` |
| Independent 328-core audit | 18052773778 | 49,961 bytes | `518a5a981bf2d6e8ae68696be63d17e8b503a8505c9d2a0eb7d3278c5405ae45` |
| Single-vertex-cut discovery | 18052099479 | 1,270 bytes | `c66cc6620e3ac3e3936823f09e3cdfd4523a49420374c737c44499e5629368` |
| Ten-core extension pilot | 18053407472 | 771,287 bytes | `695ada892fe9ce870605f547c2061deaa53944bedebfe4cf5e726af6b45489d4` |

The SHA-256 values above were recomputed from the downloaded ZIP bytes in this audit. Actions artifacts are temporary evidence; preserve the raw ZIPs in a versioned GitHub Release and a DOI-backed deposit before their retention expires.

## Next research actions

1. Let the three pending current-head K43/structural workflows start and finish; inspect their job logs and raw artifacts, not just their green/red workflow badges.
2. For the six restricted-repair UNSAT candidates, independently rebuild each CNF from the graph and movable/frozen vertex sets, then rerun pinned DRAT-trim on each DRUP.
3. Re-run the two UNKNOWN candidates with solver diversity and staged time/conflict/memory budgets.
4. Diagnose the four repair-attempt-cap cases and distinguish algorithmic caps from solver resource limits.
5. Systematically enumerate overlapping movable/frozen sets, track the union of covered repair regions, and prove any claimed coverage theorem before calling it global.
6. Re-run Gauthier, gluing and cycle audits in resumable per-record jobs with checkpoint artifacts uploaded even on cancellation.
7. Keep PR #106 draft and unmerged until all pending workflows are terminal and the mathematical scope of each certificate is reviewed.

## Interpretation

The fresh 328-core audit is a genuine reproducibility result; the corrected energy campaign fixes a real methodology defect; and the ten-core extension pilot provides 20 additional proof-checked, bounded exclusions. The switch and Kempe searches yielded no new K42 representatives. The larger K43 repair and structural coverage campaigns have not yet supplied a general result. None of these findings changes the known Ramsey interval or proves unrestricted K43 impossibility.

## Latest PR-head evidence addendum — 2026-12-28

Latest audited PR head: 9b1f103a604e4af443a2a3603e6762aa440b523a (PR #106 remains open, draft, and unmerged).

### Latest CI and supporting workflows

- CI run https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52309930345: all seven jobs completed successfully, including the Linux/Windows Python test matrix, lint, corrected K42 energy campaign, Kempe campaign, independent McKay proof audit, and 656-row inventory generation.
- Independent McKay audit artifact 18057130716: ZIP SHA-256 fc52692feafe8ff846d8dc64009bfb00022fd8442674f2d3a844a08ae3e7f6b3. Standalone implementation (no RRE imports) independently rebuilt 328/328 CNFs with exact hash matches and freshly verified 328/328 DRAT proofs; zero failures; 49.184 seconds.
- Corrected energy artifact 18054829784: ZIP SHA-256 13619e47e2e21defb811168a70c57ed658bb012cac3dbb322d2dd67329398591. The embedded energy JSON hash matches its manifest. Across 12 shared starts and 3,000 proposals per family, all 9,000 proposals were valid. Accepted moves: four-cycle 477, Kempe-cycle 137, multi-edge 604. Best energy was 10; no zero-energy graph was found. Sampled local minima were 3/12, 7/12, and 1/12 respectively; escape successes were 1/3, 1/7, and 1/1. These are bounded randomized measurements, not exhaustive neighbourhood proofs.
- Kempe artifact 18057270088: ZIP SHA-256 4699b514a875a0207d5cab52466518b5f861996bdb7f9a72b0c35a37a697daae. The 500-trial log records 166 four-cycles, 157 six-cycles, and 177 eight-cycles; all 500 switched graphs were rejected by the exact verifier with a monochromatic K5 witness; zero new canonical K42 classes.
- Single-vertex-cut discovery run https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52309930383, artifact 18055308229, ZIP SHA-256 d2959077f401c0ae6fab6707dd2cc2da5e73cd39c597fdab4fa996aae527db5d: 13,776 cut transformations (328 source records × 42 vertices), all 13,776 rejected by the exact K5 verifier; zero valid candidates and zero new representatives.
- 656-row oriented inventory artifact 18054789283, ZIP SHA-256 733216e946b68bba25684f56c35a3179ae0d7b73fbdad6b867cee63b7b5a248e: 328 source records plus their 328 colour complements. Inventory and graph6 hashes match the manifest; complement involution, graph6 round-trip, and both verifiers pass for every oriented record. This validates the supplied corpus and its complements, not catalogue completeness.
- 42-to-43 extension pilot run https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52309930378, artifact 18056816861, ZIP SHA-256 3e2cccfce92349842193c62b44c1b3bb1147cc60791f1f258fa8e9768470ed76: ten selected cores under baseline encoding and the same ten with neighbourhood interval constraints. All 20 CNFs and DRUP files match their manifests; all 20 results are UNSAT and externally DRAT-trim verified. This remains a ten-core pilot over the supplied corpus, not a proof over every possible K42 core.

### Current long-running research jobs

At the latest poll, the new-head runs below were pending and had no jobs yet: exact K43 repair https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52309930313, multi-candidate repair https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52309930397, and Gauthier/gluing/cycle coverage https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52309930451. Do not infer any result until their jobs start, finish, and raw artifacts are audited. The earlier structural run https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52137406754 was cancelled by a runner shutdown signal before the campaign command completed; upload was skipped and it produced no certificates.

### Interpretation

The strongest reproducibility result is now the fresh 328/328 independent fixed-core CNF rebuild and DRAT re-verification. The ten-core extension pilot adds 20 more bounded proof-checked exclusions. The energy search is methodologically repaired and all move proposals are valid, but its best energy remains 10. Kempe and cut-switch discovery have zero yield under their tested families. The exact K43 repair remains UNKNOWN and the structural campaign still needs a complete run. No result changes 43 ≤ R(5,5) ≤ 46 or proves unrestricted K43 impossibility.