# Necessary K43–K45 degree, neighbourhood and edge constraints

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
by two.

Angeltveit–McKay (2026) also give exact maximum edge counts for the known
dense R(4,5,n) neighbourhood classes:

| neighbourhood order | maximum edges E(4,5,n) |
|---|---:|
| 21 | 107 |
| 22 | 114 |
| 23 | 122 |
| 24 | 132 |

For a valid K5-free colouring, the red graph induced by a red neighbourhood
is (4,5)-good, so its red-edge count cannot exceed the table. Likewise the
blue graph induced by a blue neighbourhood is (4,5)-good, so its blue-edge
count cannot exceed the same table. The implementation reports these local
edge counts for every vertex, but marks the constraints applicable only if
the entire candidate first passes the exact K5 verifier. It intentionally
leaves orders 18–20 without a claimed maximum because these values are not
established by the cited table.

These filters are mathematically necessary, not sufficient. Passing them
does not prove that a colouring is K5-free; failing them excludes a
hypothetical K5-free colouring only when the premises are met. No heuristic
regularity or circulant restriction is imposed, and no Ramsey bound is claimed.

Literature: Angeltveit & McKay (2026), R(5,5) <= 46,
https://doi.org/10.1002/jgt.70029; R(4,5)=25.
