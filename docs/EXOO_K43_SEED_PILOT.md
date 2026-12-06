# Exoo K43 seed-family pilot

The pilot starts C++20 simulated annealing independently from the three
source-defined Exoo K43 colourings. It first checks the exact initial
monochromatic-K5 energy with the native counter, then runs one million
edge-flip iterations per seed by default. Every best graph is rechecked by
the independent Python graph verifier.

The source-defined initial energies are:
- cyclic(43): 43 red + 0 blue = 43
- Example 6.1 variation: 4 red + 9 blue = 13
- Example 6.2 literal variation: 1 red + 11 blue = 12 (see the documented
  discrepancy with the paper's stated 1+8 count).

Only a verified zero-energy K43 graph is a witness. Positive energy means
only that this bounded heuristic did not find a witness. It is not an UNSAT
result and does not change Ramsey bounds.
