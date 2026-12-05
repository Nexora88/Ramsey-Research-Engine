# Proof and Evidence Standard

RRE distinguishes:

1. **Candidate:** an object produced by a heuristic or search.
2. **Verified witness:** a graph independently checked to contain no red or blue K5.
3. **SAT result:** a solver's satisfiable/unsatisfiable response.
4. **Proof certificate:** a solver proof artifact accepted by an independent checker.
5. **Formal proof:** a theorem checked in a proof assistant with explicit definitions and assumptions.

A heuristic failing to find a witness is not evidence that none exists. An UNSAT result is not accepted as a mathematical proof unless the encoding, solver version, proof artifact, and independent proof checker are documented.
