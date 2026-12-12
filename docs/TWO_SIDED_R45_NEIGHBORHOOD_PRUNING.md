# Two-sided R(4,5,n) neighbourhood pruning in K43 extension SAT

## Mathematical implication

Assume a red/blue edge-colouring of K43 contains no monochromatic K5.
For any vertex v, its red neighbourhood, with the inherited colouring, has
no red K4 and no blue K5. Its blue neighbourhood, viewed in the blue colour,
has the same property by colour duality. Each is therefore an
(R(4,5,d))-graph at its respective order d.

The Angeltveit–McKay (2026) Appendix A, Table 1, gives the minimum and maximum
edge counts e(4,5,d), E(4,5,d) for d=18,...,24. Thus the same-colour edge
count inside each such neighbourhood must lie in the inclusive interval
[e(4,5,d), E(4,5,d)].

## Fixed-core extension derivation

Let G be a verified 42-vertex core and let x_u be the Boolean variable that
means the new vertex is joined red to old vertex u. For an old vertex v, let
R_v and B_v be its red and blue neighbourhoods in G.

If x_v is red, its new red-neighbourhood order is |R_v|+1. The number of red
edges induced by that neighbourhood is

    e_G(R_v) + sum(x_u : u in R_v).

The first term is fixed by the core; the second is a cardinality expression
in the 42 extension variables. The R(4,5,d) lower and upper bounds can
therefore be encoded as guarded sequential-counter constraints, activated
only when x_v is red.

If x_v is blue, the corresponding blue-neighbourhood edge count is

    e_blue,G(B_v) + sum(1-x_u : u in B_v),

and its interval is guarded by the blue assignment of x_v. The same
construction also enforces the K43 degree interval 18..24.

This turns published extremal information into actual constraints in the
42-variable fixed-core extension CNF. It does not add any variables for
unknown edges inside the old core; auxiliary variables are only sequential
counter variables used to encode cardinality bounds.

## Implementation and experiment

- `build_extension_cnf(core, neighborhood_bounds=True)` enables the
  necessary degree and local edge-interval constraints for 42-vertex cores.
- `neighborhood_bounds=False` preserves the previous K4-only extension CNF
  for a controlled A/B comparison.
- The 42 extension-edge variables remain first in the variable map; auxiliary
  counter variables follow them and are included in the DIMACS header and
  proof-checker variable count.
- Baseline and strengthened campaigns use separate checkpoint files and
  output directories so their results cannot be mixed.
- SAT models are still reconstructed and independently checked by the full
  RRE K5 verifier. UNSAT is accepted only after the exact strengthened DIMACS
  proof is checked by RRE and external DRAT-trim.

The interval data are transcribed from Angeltveit–McKay (2026), Appendix A,
Table 1. The source defines e(4,5,n) and E(4,5,n) as the minimum and maximum
number of edges among all (4,5,n)-graphs. See
https://doi.org/10.1002/jgt.70029.

## Proof boundary

These constraints are necessary, not sufficient. An UNSAT proof for one
fixed core excludes only extensions of that exact core. Even UNSAT for all
328 supplied McKay records does not prove that the catalogue contains every
42-vertex Ramsey graph. A SAT result is only a K43 witness after the
independent graph verifier accepts it.
