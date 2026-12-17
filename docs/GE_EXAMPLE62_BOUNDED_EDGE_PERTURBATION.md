# Bounded edge-perturbation search around Ge et al. Example 6.2

## Seed

RRE reconstructs the order-43 colouring from Ge et al. (2022), Example 6.2. Two separate exhaustive implementations enumerate all 962,598 five-vertex subsets and find one red K5 and eleven blue K5s. This seed is therefore a near-witness with twelve known monochromatic K5 obstructions, not a valid Ramsey witness.

## Candidate edge pool

The first exact experiment takes the union of all ten edges in each of the twelve seed obstructions. Every existing monochromatic K5 is therefore touched by at least one variable edge. This pool is a deliberate restriction: a valid solution that requires flipping an edge outside the pool will not be found by this experiment.

## Exact flip encoding

Each candidate edge receives one Boolean variable \(x_e\), where true means that the edge is recoloured. The CNF scans **every** five-vertex subset of K43, not only the twelve obstructions in the seed. For each five-set it adds the clauses needed to forbid a red K5 and a blue K5 after the selected flips. Edges outside the candidate pool remain fixed. A sequential-counter cardinality encoding enforces at most 16 flips.

This matters because changing edges to destroy existing monochromatic K5s can create new monochromatic K5s. The full five-set encoding checks both effects simultaneously.

## Result interpretation

- **SAT + independent verifier passes:** a valid K43 witness has been found.
- **UNSAT + DRAT-trim accepts:** no valid colouring exists within the exact candidate-edge pool and the selected flip budget. This is not a global K43 impossibility result.
- **UNKNOWN, timeout, or an unverified proof:** inconclusive.

## Reproducibility

Run:

\`\`\`bash
python scripts/run_ge_example62_perturbation.py \\
  --output-dir artifacts/ge-example62-perturbation \\
  --max-flips 16 \\
  --conflict-budget 10000000 \\
  --drat-trim third_party/drat-trim/drat-trim
\`\`\`

The output includes the seed graph, exact candidate-edge pool, CNF, proof or witness, SHA-256 hashes, and a JSON interpretation of the search scope.

## Recorded pilot result — 2026-12-17

The first at-most-16-flip run returned UNSAT for the exact 60-edge candidate pool. The seed audit reported 1 red and 11 blue K5s; the pool covered all twelve seed obstructions. The formula contained 1,654 K5 clauses before cardinality encoding and 3,090 DIMACS clauses over 764 variables after the sequential-counter encoding.

Glucose4 reported UNSAT in approximately 0.0015 seconds but exported no ordinary DRUP lines. RRE therefore wrote the one-line empty-clause RUP candidate `0`; this was **not** accepted on solver output alone. The pinned external DRAT-trim checker independently accepted it in approximately 0.053 seconds, reporting UNSAT by unit propagation on the input instance.

- CNF SHA-256: `c9920870b2130544ec6d2b673d8a8d5e8aeac38b63db1a29c26b612c37b6f29c`
- Proof SHA-256: `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`
- Seed graph SHA-256: `8b12c9c7ba76732ce7ecad8c9d5abab525c0615b00b579b4e102d23ecb3e9d83`
- Permanent manifest: `proofs/ge-example62-perturbation-20261217/summary.json`
- Archived proof: `proofs/ge-example62-perturbation-20261217/proof.drup`
- Workflow artifact: [run 50131349089](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/50131349089)

This is a verified exclusion of the stated perturbation neighbourhood only. It does not rule out a different edge pool, more than 16 flips, or a K43 witness elsewhere.
