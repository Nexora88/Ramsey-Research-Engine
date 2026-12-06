# Glucose4 / CaDiCaL / Kissat same-CNF benchmark

The workflow installs python-sat 1.9.dev24, which exposes Glucose4,
CaDiCaL 1.9.5 and Kissat 4.0.4 through the same PySAT interface.

All three solvers receive the same unrestricted R(5,5) CNF generated once
from RRE, with symmetry breaking disabled. The DIMACS bytes and SHA-256 are
shared in the report. The default pilot uses K26 (325 edge variables and
131,560 K5-avoidance clauses).

Every SAT model is checked independently against every clause in the original
RRE formula. An UNSAT answer is labelled uncertified unless a proof is
actually emitted; any emitted proof still requires a separate external proof
check before it can support a mathematical claim. A backend error or UNKNOWN
is not a solver result.

This pilot measures backend behaviour on a manageable common instance. It
does not imply which solver will perform best on K43 or that a K43 proof is
within reach. Future comparisons should increase order only after reviewing
runtime, RSS, model/proof availability, and reproducibility.

PySAT documentation:
https://pysathq.github.io/docs/html/api/solvers.html
https://pysathq.github.io/updates/
