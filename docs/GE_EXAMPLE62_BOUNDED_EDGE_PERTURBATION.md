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
