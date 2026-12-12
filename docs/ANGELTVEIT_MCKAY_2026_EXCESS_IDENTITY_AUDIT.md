# Reproduction notes: Angeltveit–McKay (2026), excess identity

## Source and exact scope

V. Angeltveit and B. D. McKay, “R(5,5) ≤ 46”, *Journal of Graph Theory*
112(3), 198–208 (first published 20 March 2026),
https://doi.org/10.1002/jgt.70029.

The paper's Equation (1) states, for every finite simple graph F of order n,

\[
\sum_{v\in V(F)}\left(e(F_v^-)-e(F_v^+)
-\frac12 d(v)(n-2d(v))\right)=0,
\]

where F_v^+ is the induced graph on the neighbours of v and F_v^- is
the induced graph on the non-neighbours of v (excluding v).

This RRE audit independently implements the two induced-edge counts directly
from adjacency bitsets. It multiplies the identity by two so every checked
quantity is an integer:

\[
2\sum_v(e(F_v^-)-e(F_v^+))
-\sum_v d(v)(n-2d(v))=0.
\]

## Exhaustive small-instance validation

Run:

~~~bash
python scripts/audit_angeltveit_mckay_excess_identity.py \
  --max-order 6 --output artifacts/excess-identity-audit.json
~~~

The script enumerates every labelled simple graph for each order 1 through 6.
At order 6 this includes all 2^15 = 32,768 graphs. For every graph it
recomputes all neighbourhood and dual-neighbourhood edge counts and checks
the integer identity exactly. The test suite separately checks all labelled
graphs through order 5.

## What this does and does not reproduce

**Reproduced and exhaustively checked:** the foundational excess identity
(Equation (1)) on every labelled graph through order 6, using a second direct
bitset implementation.

**Not reproduced:** the paper's high-edge R(4,5,n) catalogues, the LP
feasible-region reductions in Section 4, Proposition 5.3 / Theorem 5.4,
pointed-graph pair selection, gluing along an edge, or the complete proof of
R(5,5) ≤ 46. Those steps depend on large, structured graph families and
computer calculations not represented by this tiny identity check.

This is a deliberately limited mathematical reproduction, not an RRE
implementation of the published LP/gluing proof. No LP cut is introduced
into RRE's candidate search by this audit.

## Next proof-reproduction milestone

A faithful small LP/gluing reproduction must first freeze a specific
published subcase and its exact input catalogue. It must then:
1. transcribe every variable and constraint with source page/equation;
2. supply a rational primal/dual certificate or exact integer derivation;
3. independently enumerate the same small feasible set without LP;
4. compare the two feasible sets exactly; and
5. reproduce one bounded pointed-graph gluing case, validating every output
   with the independent K5 checker.

Until those steps pass, the paper's LP/gluing proof remains **not reproduced**.

## Scientific safeguards

- The McKay 328 graph6 records are not treated as a complete K42 census.
- Induced 22/24/26 seeds are sampled discovery inputs, not complete
  R(4,5,n) catalogues.
- A bounded switch run is not an exhaustive switch census.
- No zero-witness result from these families proves K43 impossible.
