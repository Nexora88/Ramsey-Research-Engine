# Angeltveit–McKay (2026): Small Exact LP and Gluing Reproduction

**Source:** V. Angeltveit and B. D. McKay, “R(5,5) ≤ 46,” *Journal of Graph Theory* 112(3), 198–208 (2026), DOI: https://doi.org/10.1002/jgt.70029.

## Scope and caution

This fixture reproduces two small, transparent pieces of the published method using exact integer/rational arithmetic:

1. the four degree-class lower bounds obtained by rewriting the excess identity in Section 4; and
2. a miniature pointed-graph gluing problem with a one-vertex overlap and four unknown cross-edges.

It is **not** a reproduction of the paper's full linear-programming argument, the large R(4,5,n) graph catalogues, Proposition 5.3, Theorem 5.4, or either author's production-scale gluing computations. It must not be described as verifying the theorem R(5,5) ≤ 46.

## 1. Exact local LP slices from the excess identity

For a hypothetical F in R(5,5,46), the paper gives the exact identity

    excess(F) = sum_v [ e(F_v^-) - e(F_v^+) - (1/2)d(v)(46 - 2d(v)) ] = 0.

The degree bound from R(4,5)=25 restricts each degree to 21, 22, 23, or 24. The paper rewrites the contribution for each degree class as follows:

| d(v) | lower bound for e(F_v^-) | upper bound for e(F_v^+) | constant c_d | minimum L-U+c_d |
|---:|---:|---:|---:|---:|
| 24 | 104 | 127 | 24 | 1 |
| 23 | 119 | 118 | 0 | 1 |
| 22 | 135 | 112 | -22 | 1 |
| 21 | 149 | 106 | -42 | 1 |

Each row is the exact two-variable linear optimisation

    min x-y+c_d  subject to x >= L_d, y <= U_d.

The optimum is exactly 1 in all four cases. Therefore, if every neighbourhood lies outside the paper's exceptional set E, and every dual neighbourhood lies outside its complementary exceptional set, every vertex contributes at least 1 and the total excess is at least 46, contradicting the identity 0. This reproduces the local arithmetic step in Section 4, not the subsequent exceptional-case classification.

## 2. Toy pointed-graph gluing

The script builds two pointed graphs with roots a,b, shared overlap K={k}, and exclusive neighbourhood vertices A={x1,x2}, B={y1,y2}. The edge ab is fixed. Edges internal to each pointed graph and to the overlap are fixed; the four A×B cross-edges are left unknown.

All 2^4=16 completions are enumerated. Each completion is checked exactly for red and blue K5s by inspecting all C(8,5)=56 five-vertex subsets. The toy instance has 15 valid completions and one invalid completion; the all-red cross-edge assignment creates the red K5 {k,x1,x2,y1,y2}.

This illustrates the mechanics of gluing: preserve the two pointed neighbourhoods and their common overlap, then enumerate only the unspecified cross-edges and reject completions that create a forbidden monochromatic clique. The toy graph is not one of the paper's large catalogue inputs and its counts are not a theorem about R(5,5).

## Reproduction

Run the following commands:

    python scripts/reproduce_angeltveit_mckay_toy.py
    python -m pytest -q tests/test_angeltveit_mckay_toy.py

The script uses only the Python standard library. The LP minima are exact integers represented through fractions.Fraction; no floating-point solver is involved.
