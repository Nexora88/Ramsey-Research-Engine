# K43 pair-correlated constraints and pointed-neighbourhood catalogue pilot

**Status:** exact combinatorial correlation audit and labelled pointed-record infrastructure. Not a complete K43 LP, complete pointed-graph census, or Ramsey proof.

## Pair/neighbourhood correlation variables

For each unordered pair of vertices {u,v}, define
- c_R(u,v) = |N_R(u) intersect N_R(v)|,
- c_B(u,v) = |N_B(u) intersect N_B(v)|.

For red degrees d_R(v) and blue degrees d_B(v)=42-d_R(v), double counting gives the exact identities

`sum_{u<v} c_R(u,v) = sum_w binom(d_R(w),2)`

`sum_{u<v} c_B(u,v) = sum_w binom(d_B(w),2)`.

Restricting the pair sum to red edges gives

`sum_{uv in E_R} c_R(u,v) = sum_w e_R(N_R(w))`,

and the blue analogue holds. The implementation stores all 903 pair variables for K43 and verifies these equalities using integers. These are the missing cross-neighbourhood correlations that the independent-interval box relaxation in PR #64 omitted. The current module audits a supplied graph; it does not yet solve a free-variable LP over all possible pair assignments. It therefore must not be described as a pruning LP or as a K43 exclusion result.

## Pointed neighbourhoods

For each root and each colour, the implementation records the induced same-colour graph on that root's same-colour neighbours, its degree sequence, pair common-neighbour counts, and a SHA-256 signature of the exact labelled record. The signatures are intentionally labelled: they are safe keys for reproducibility and exact record matching, but they are not claimed to be canonical graph-isomorphism representatives.

The coverage checker compares observed signatures against an explicitly declared expected universe, reporting missing, unexpected, and duplicate entries. "Complete" means complete relative to that declared list only. It does not prove that the declared list exhausts every mathematically possible K43 pointed neighbourhood.

## Seed integration

Candidate reports should retain exact K5 validation as the first gate. Degree/neighbourhood constraints are only applicable as Ramsey necessities after exact K5 validity. Pair correlation and pointed-record diagnostics are descriptive for every seed, including invalid near-witnesses. A restricted seed-family failure remains inconclusive for unrestricted K43.

## Next mathematical work

1. Formulate a free-variable integer/linear relaxation with pair variables, degree-class counts, local edge extrema, and the excess identity; independently verify every coefficient and bound.
2. Establish a genuinely exhaustive pointed-neighbourhood universe (or cite a proved catalogue) before calling any gluing coverage complete.
3. Enumerate gluing assignments only after overlap compatibility and coverage certificates are checked.
4. Add automorphism-based lex-leader constraints only with a proof that the group action preserves the full SAT formula.
