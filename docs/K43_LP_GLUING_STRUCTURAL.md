# K43 LP interval, structural and pair-common-neighbour pilot

**Status:** exact small reproduction and necessary-condition pilot; not a new Ramsey bound.

## Mathematical source

Angeltveit and McKay (2026), *R(5,5) <= 46*, Journal of Graph Theory 112(3), 198-208, DOI: https://doi.org/10.1002/jgt.70029 ; author preprint: https://arxiv.org/abs/2409.15709.

The paper states that for a hypothetical member of R(5,5,m), every vertex degree satisfies
m-25 <= d(v) <= 24, using R(4,5)=25. Thus for m=43, each red and blue degree is 18..24.
The paper's Table 1 gives the minimum and maximum edge counts for R(4,5,n) at orders 18..24:

| n | minimum edges | maximum edges |
|---:|---:|---:|
| 18 | 50 | 85 |
| 19 | 57 | 92 |
| 20 | 68 | 100 |
| 21 | 77 | 107 |
| 22 | 88 | 114 |
| 23 | 101 | 122 |
| 24 | 116 | 132 |

## Exact K43 interval relaxation

For a vertex v of red degree d, its red neighbourhood has order d and is an R(4,5,d) graph. Its dual neighbourhood has order 42-d; complementing that induced graph gives an R(4,5,42-d) graph. Consequently:

- e(F_v^+) lies in [e_min(d), E_max(d)].
- e(F_v^-) lies in [C(42-d,2)-E_max(42-d), C(42-d,2)-e_min(42-d)].

The excess identity from Equation (1) of the paper is

  sum_v [e(F_v^-) - e(F_v^+) - d(v)(43-2d(v))/2] = 0.

rre/lp.py stores twice each contribution, avoiding floating-point arithmetic. It then treats each vertex's excess as an independent interval variable q_v and checks whether zero lies in the sum of those intervals. This is a deliberately weak box-LP relaxation: it drops correlations between neighbourhoods and therefore cannot prove existence. Infeasibility for a supplied degree sequence would exclude that sequence; feasibility is only a necessary condition.

The exact per-vertex doubled excess intervals are:

| d | dual order | e(F_v^-) interval | e(F_v^+) interval | doubled excess interval |
|---:|---:|---:|---:|---:|
| 18 | 24 | [144,160] | [50,85] | [-8,94] |
| 19 | 23 | [131,152] | [57,92] | [-17,95] |
| 20 | 22 | [117,143] | [68,100] | [-26,90] |
| 21 | 21 | [103,133] | [77,107] | [-29,91] |
| 22 | 20 | [90,122] | [88,114] | [-26,90] |
| 23 | 19 | [79,114] | [101,122] | [-17,95] |
| 24 | 18 | [68,103] | [116,132] | [-8,94] |

All seven individual degree-class intervals straddle zero. Therefore this first box-LP relaxation is non-pruning for every handshake-feasible degree sequence in 18..24. That negative finding is explicit in the API and test suite; the next LP iteration must add joint constraints between neighbourhoods rather than overstate this baseline.

## Structural transfer

rre/structural.py now applies all published R(4,5,n) maximum-edge bounds for n=18..24, rather than only 21..24. For a globally K5-valid graph, it checks both the red neighbourhood and the blue graph induced by the blue neighbourhood. It also preserves the degree and total-edge necessary conditions.

These conditions are not sufficient, and they must not be inserted into an unrestricted SAT encoding as if every candidate must be regular. In particular, 21-regularity is not assumed.

## Pair-common-neighbour condition

For every red edge uv, the red common neighbourhood N_R(u) intersect N_R(v) must be triangle-free: a red triangle there together with uv would form a red K5. The same holds for every blue edge in the blue graph. Checking this condition over every pair is equivalent to K5-freeness: every monochromatic K5 supplies an edge and a same-colour triangle in its common neighbourhood.

rre/pair_structure.py audits all pairs, reports common-neighbour counts and induced same-colour edge counts, and returns explicit five-vertex witnesses for violations. The test suite cross-checks this independent characterization against the existing bitset K5 verifier for all 1,024 two-colourings of K5.

## Existing gluing primitive and limitations

rre/gluing.py already implements the doubled excess identity and exhaustive cross-edge assignments for a small labelled overlap. Its current K4-overlap test is a finite toy example. It does **not** reproduce the paper's complete pointed-graph catalogue, LP case split, Theorem 5.4 gluing schedule, or proof of R(5,5)<=46.

The next mathematical step is to construct pointed-neighbourhood records for K43 using the table above, prove which classes must occur via a K43-specific LP, and only then enumerate the corresponding edge gluings. No K43-specific complete coverage theorem is claimed here.

## Reproduction

```sh
python -m pytest tests/test_gluing.py tests/test_structural.py tests/test_lp.py tests/test_pair_structure.py
```

The LP arithmetic uses integers only. The pair-common-neighbour implementation is separately tested against the exact K5 verifier over every labelled colouring of K5.
