# Exhaustive K43 circulant-family census

## Mathematical scope

An undirected circulant two-colouring of K43 is determined by the 21 cyclic distances 1,...,21. The two colours can be swapped without changing the existence of a monochromatic K5. Fixing distance 21 to blue therefore leaves exactly 2^20 = 1,048,576 colour-complement representatives.

For any valid (5,5,43)-colouring, every vertex has red and blue degree between 18 and 24. If one colour degree were at least 25, the corresponding neighbourhood would have 25 vertices; R(4,5)=25 forces either a monochromatic K4 in that colour (which combines with the centre vertex to make K5) or a K5 in the other colour. Thus the bound is necessary. In the canonical circulant representation, red degree is twice the number of selected distances 1,...,20, so only masks with popcount 9,...,12 need an exact clique check.

A circulant is vertex-transitive. If any monochromatic K5 exists, a cyclic shift sends one of its vertices to vertex 0. Therefore it is enough to find a monochromatic K4 in the red or blue neighbourhood of vertex 0. The C++20 enumerator stores one such K4 for every degree-feasible representative. The Python checker independently verifies the exact colour of all ten edges of every recorded five-vertex set and checks complete mask coverage.

## Locally reproduced result (GitHub Actions rerun pending)

- Colour-complement representatives: 1,048,576.
- Excluded immediately by the necessary degree bound: 401,930.
- Degree-feasible representatives checked: 646,646.
- Red K5 witnesses: 551,808.
- Blue K5 witnesses: 94,838.
- Representatives without a monochromatic K5 witness: 0.

This is a complete exclusion of the 43-vertex circulant family, not a proof that no K43 graph exists. The local C++20 run completed in 1.44516 seconds. A separate Python direct-edge checker independently verified all 646,646 witnesses and complete mask coverage in 2.55 seconds. The witness CSV is 12,066,613 bytes with SHA-256 `3eb6efb17a964b56cd1a83222bf4ac339ec232b576a0e4c24494f57b8d24a93a`. The complete local archive SHA-256 is `036af741426101d54fcc544259226faee477b5b0b07629e1ae1d0882ff875753`. The branch-specific GitHub Actions workflow is authored but has not yet produced a hosted run artifact.

## Reproduction

```bash
g++ -O3 -std=c++20 -Wall -Wextra -Werror research/circulant_k43/circulant_census.cpp -o circulant_census
./circulant_census artifacts/circulant-witnesses.csv artifacts/circulant-summary.json
python scripts/verify_circulant_k43_certificate.py \
  --witnesses artifacts/circulant-witnesses.csv \
  --summary artifacts/circulant-summary.json \
  --output artifacts/circulant-verification.json
```

The result must not be generalized beyond circulant colourings. The complete certificate and all hashes are stored in the workflow artifact.
