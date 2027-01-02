# K42 search baseline audit — 2026-12-27

## Scope

This note records two bounded experiments from PR #106 before the energy-landscape sampler correction. It is a diagnostic baseline, not a Ramsey proof and not a completeness claim.

- Repository: `Nexora88/Ramsey-Research-Engine`
- Baseline source revision: `a51e132d9852ef0354316b26cdea1da58a022c35`
- Workflow run: https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/52136754871
- McKay source catalogue: 328 supplied order-42 records
- Artifact: `rre-k42-energy-landscape-52136754871` (ID `17987405593`, SHA-256 `207628039cef3bf7f460db0a5b1e829a8b54a6a35cb4ba87a94bd96d737a521c`)
- Kempe artifact: `rre-kempe-k42-k43-52136754871` (ID `17987187205`, SHA-256 `cc56af3fe9d80be5db84f7942075e4e0c5dd3dcac831d60e91e7baa2066890f4`)

## 1. Kempe discovery: observed zero yield

The run sampled 500 alternating cycles over the 328-record catalogue:

- 500/500 sampled a cycle (length 4: 166, length 6: 157, length 8: 177).
- 500/500 switched candidates failed the exact K5-free verifier.
- Every returned witness was a red monochromatic K5.
- 0 new canonical K42 classes were produced.

Interpretation: the sampled one-cycle Kempe switches, with seed 20261226 and the configured bounded sampler, all broke K5-freeness. This is evidence about those 500 sampled moves only; it does not exclude other Kempe cycles, move sequences, other move families, or new K42 classes.

## 2. Energy landscape baseline: proposal starvation

The original four-start, 100-proposal-per-start campaign reported:

| Move family | Valid proposals / 400 | Accepted moves | Local probes actually evaluated | Reported sampled minima | Escape successes |
|---|---:|---:|---:|---:|---:|
| Four-cycle | 52 | 0 | 9 | 4/4 | 0 |
| Kempe-cycle | 30 | 0 | 7 | 4/4 | 0 |
| Multi-edge | 400 | 5 | 96 | 4/4 | 0 |

The cycle-family proposal code used a random vertex permutation and then attempted a Kempe switch. Most proposals were rejected because the selected cycle did not alternate colours. Consequently, the local-minimum labels for the cycle families were based on only 9 and 7 successful probes in total, not the configured 96 each. All three families also used a fixed temperature of 1.0; no uphill moves were accepted by the cycle families.

The original “4/4 sampled local minima” result is therefore not a meaningful comparison between cycle-move neighbourhoods. It must not be interpreted as a local-optimality result.

## 3. Corrective experiment committed

The branch now changes the cycle proposal mechanism to call `sample_alternating_cycle`, so cycle moves are generated from actual alternating cycles. It also uses a deterministic cooling schedule (temperature 16 down to 1) and reports valid-proposal and acceptance rates.

The follow-up campaign has been expanded to 12 shared starts, 250 proposals per family/start, 64 local probes and 128 escape steps. The corrected run must be judged from its own artifact and source revision; no outcome is assumed here.

## 4. Research interpretation and next decision

The most actionable finding is methodological: prior energy-landscape comparisons under-sampled valid cycle moves and overstated their sampled-minimum coverage. The next run should first establish that cycle proposal success rates are high and that the probe counts reach their configured budgets. Only then compare best-energy distributions and escape rates.

Even a corrected bounded search with no zero-energy state would not prove nonexistence. A zero-energy state must be independently verified as a K5-free 42-vertex colouring; any K43 UNSAT claim still requires an independently checked proof artifact.
