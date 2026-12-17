# Two-block circulant K44 search plan

## Research question

Can a two-colouring of the complete graph on 44 vertices avoid monochromatic K5s? A verified K44 example immediately yields a K43 example by deleting one vertex. This is a stronger target than K43 alone, but failure of a heuristic search at order 44 says nothing about impossibility.

## Restricted family

Partition the vertices into two blocks
\[
A_0,\ldots,A_{m-1},\qquad B_0,\ldots,B_{m-1}
\]
with \(m=22\). The colour of an edge is determined by one of:

- the cyclic distance \(d=\min(|i-j|,m-|i-j|)\) when both endpoints are in the same block; the same distance pattern is used in both blocks;
- the directed offset \(t=(j-i)\bmod m\) for an edge \(A_iB_j\).

This produces \(m/2+m=33\) Boolean orbit variables for K44, instead of 946 independent edge variables. The family is invariant under simultaneous cyclic rotation of both blocks. The implementation enumerates one representative from each orbit of five-vertex sets, then adds two clauses per representative: one forbids all ten edges red, and one forbids all ten edges blue.

The optional colour-swap symmetry breaker fixes the first within-block distance variable to blue. This is valid because complementing every edge colour maps the family to itself.

## Interpretation rules

- **SAT + independent verifier passes:** a valid K44 witness has been found. Its induced K43 subgraph is also checked and recorded.
- **UNSAT + DRAT-trim accepts:** only the exact two-block circulant family encoded by this formula is excluded.
- **UNKNOWN, timeout, or missing/invalid proof:** inconclusive.
- No result from this restricted family proves global K44 or K43 impossibility.

## Next stage: near-circulant perturbations

For a circulant K43 seed, compute all current monochromatic K5s and rank edges by how many violations they touch. Build candidate edge pools using deterministic greedy edge-hitting sets, then solve an exact flip-variable CNF with a cardinality bound \(1\leq k\leq16\). The CNF must include constraints for every five-vertex set, not only the K5s present in the seed, because a flip can create new monochromatic K5s. Every SAT graph is independently verified; every UNSAT claim is limited to the selected seed and candidate-edge pool and requires an externally checked proof.

## Why we search 44 first, but do not “advance to 45” after a collision

A K44 witness implies a K43 witness by taking an induced subgraph. But a failed candidate or a local-search collision at K44 is not a proof that K44 is impossible. Increasing the order after such a failure is not a valid inference. The experiment therefore treats K44 as a stronger witness target while keeping all failed searches as inconclusive.

## Reproducibility

Run the bounded pilot with:

\`\`\`bash
python scripts/run_two_block_circulant.py \\
  --m 22 \\
  --output-dir artifacts/two-block-circulant \\
  --conflict-budget 5000000 \\
  --drat-trim third_party/drat-trim/drat-trim
\`\`\`

The summary records the orbit encoding, CNF SHA-256, solver status, elapsed time, witness hash or proof hash, and the exact scope of the result.
