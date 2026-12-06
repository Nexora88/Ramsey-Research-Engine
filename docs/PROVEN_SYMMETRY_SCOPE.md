# Proven symmetry scope for R(5,5) searches

This note records exactly which symmetry reductions are currently justified.
It does not introduce any new symmetry constraints.

## 1. Unrestricted K_n colouring formulas

A two-colouring is represented by red/blue edge variables. The property
"contains no monochromatic K5" is invariant under:

1. Any permutation of the n vertex labels (the action of S_n).
2. Global interchange of red and blue.

For the SAT formula's root-row reduction, start with any colouring:

1. If edge (0,1) is blue, globally swap the two colours. The edge (0,1)
   becomes red and the Ramsey property is unchanged.
2. Permute vertices 1,...,n-1 so that all red edges incident to vertex 0
   precede all blue edges in the ordered root row.

The resulting colouring satisfies the SAT clauses fixing (0,1) red and
forbidding a blue-then-red adjacent pair in the root row. Therefore every
unrestricted solution orbit has at least one representative satisfying the
reduced formula. This proves equisatisfiability, not uniqueness of the
representative. The reduction is opt-in and is used only for unrestricted
K_n formulas.

The exact DFS uses a slightly stronger but still sound root-row convention:
after a global colour swap, choose the orientation in which red is a
majority (ties may remain either way), then sort red before blue. A colour
class of size at least ceil((n-1)/2) always exists, so this loses no orbit.

The repository's exhaustive small-order tests check every K5 colouring
against the root-row SAT clauses and test the canonicalization properties.

## 2. Fixed-core / partial-repair formulas

A fixed-core or hitting-set repair formula is not an unrestricted K_n
formula. Some edge colours are frozen. A vertex permutation is admissible
only if it preserves the frozen/variable partition and maps the frozen
coloured induced subgraph to itself. The relevant group is a subgroup of
the automorphism group of that coloured frozen structure, not all of S_n.

Permuting only movable vertices is admissible when every edge incident to a
movable vertex is a variable and the frozen vertices/edges remain fixed.
Any larger group must be derived explicitly and tested against the exact
formula. Colour complementation is not automatically admissible if it would
change frozen edge colours.

No new fixed-core symmetry clauses are added by this note. Arbitrary row
sorting, regularity assumptions, circulant restrictions, and unproved
lex-leader constraints remain prohibited as completeness-preserving
reductions.

## 3. Acceptance rule

Before a symmetry is enabled in a proof-producing run:

- State the group action and prove that it maps every valid colouring to a
  representative satisfying the constraints.
- Verify the action preserves the exact frozen/variable partition.
- Exhaustively compare solution existence on small orders where all
  colourings can be enumerated.
- Record the symmetry mode and formula hash in every artifact.

A solver result under a restricted family is never described as unrestricted
UNSAT unless the reduction's completeness proof is part of the certificate
chain.
