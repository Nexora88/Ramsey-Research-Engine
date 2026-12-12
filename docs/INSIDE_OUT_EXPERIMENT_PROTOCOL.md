# Inside-out frontier experiment protocol

## Purpose

Exercise the existing seed-extraction and resumable one-vertex frontier engine
without presenting a bounded search as a completeness result. The immediate
research question is whether structurally selected 22--26 vertex induced
subgraphs from independently validated K42/K43 sources produce useful,
non-isomorphic frontiers under exact K5 validation.

## Required inputs

- A graph6 source catalogue with provenance, licence/source citation, and
  SHA-256 manifest. Every source graph must be independently checked by
  `find_monochromatic_k5` before sampling.
- The exact graph6 parser/canonicalizer versions and the `labelg` executable
  identity.
- Fixed deterministic random seed and per-source sample budget.

The McKay 42-vertex catalogue is an input family, not a proven complete census
of all K42 colourings. Results must retain the source graph hash and sampled
vertex set.

## Staged experiment

1. Extract seed orders 22, 24, and 26 separately. For each source, retain
   degree-low, degree-high, and deterministic random induced subsets. Record
   source hash, selected vertices, strategy, seed, and child hash.
2. Independently validate every seed with the full monochromatic-K5 checker.
3. Canonicalize under the explicitly recorded colour policy; deduplicate only
   after the canonicalizer's independent isomorphism check.
4. Expand one layer at a time. Record mask intervals, degree-feasibility
   rejections, K5 rejections, accepted children, canonical duplicates,
   checkpoint identity, and resource use.
5. First run bounded smoke batches. Only call a layer exhaustive when every
   mask for every source in the stated frontier has been examined. A beam,
   source cap, or mask budget makes coverage incomplete.
6. Save exact input/output hashes and a machine-readable manifest for every
   run. SAT witnesses require independent RRE validation; UNSAT claims require
   an independently checked proof.

## Structural constraints: safe versus exploratory

For a final K43 colouring, the necessary red-degree interval
18 <= d_R(v) <= 24 may be used as exact degree-feasibility pruning, provided
the bound's R(4,5)=25 derivation and target order are recorded.

Do **not** hard-reject a candidate merely because a pair has more than 13
common red neighbours. That threshold is not established here as a universal
Ramsey-theoretic bound. Initially record the full pairwise common-neighbour
histogram (red and blue separately) and use it only for ranking/stratification.
Promote it to a hard constraint only after a proof or an independently
reproduced theorem establishes the bound.

## LP-supported pruning

LP cuts must be derived from explicit, documented counting identities or
valid inequalities over a stated induced-subgraph census. Each cut must carry
its coefficients, right-hand side, variable meaning, derivation reference,
and a small-instance exhaustive validation. Compare the uncut and cut
feasible sets on small orders before integrating the cut into SAT. A heuristic
score is not an LP proof and must never silently remove candidates.

## Interpretation

This is a discovery workflow over supplied sampled seeds and stored frontiers.
It is not a complete enumeration of K22--K26, K42, or K43, and it cannot prove
that the McKay catalogue is complete. A zero-witness result is only a result
for the exact recorded search scope.
