# Necessary K43–K45 degree and neighbourhood-order constraints

For a hypothetical two-colouring of K_n with no monochromatic K5, each
vertex degree d in either colour must satisfy n-25 <= d <= 24, using
R(4,5)=25. Consequently the induced red and blue neighbourhood orders lie
in the same interval.

| n | degree / neighbourhood order | red-edge count |
|---|---:|---:|
| 43 | 18–24 | 387–516 |
| 44 | 19–24 | 418–528 |
| 45 | 20–24 | 450–540 |

The edge-count interval follows from summing all vertex degrees and dividing
by two. The implementation reports both colour-degree histograms and checks
these necessary conditions against candidate graphs.

These filters are mathematically necessary, but not sufficient: passing them
does not prove that a colouring is K5-free, and failing them excludes only
that candidate. No SAT/UNSAT claim or Ramsey-bound improvement is inferred.

Literature basis: Angeltveit & McKay (2026), R(5,5) <= 46,
https://doi.org/10.1002/jgt.70029; the degree interval is derived from
R(4,5)=25.
