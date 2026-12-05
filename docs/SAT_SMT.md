# Independent SAT/SMT formulation for R(5,5)

## Mathematical encoding

For each unordered edge e={u,v} of K_n, introduce a Boolean variable x_e.
The convention is fixed: true means red and false means blue.

For every five-element vertex set S, let E(S) be its ten edges. A
monochromatic red K5 is forbidden by the clause OR over e in E(S) of not x_e.
A monochromatic blue K5 is forbidden by the clause OR over e in E(S) of x_e.

The conjunction of these two clauses for every five-set is satisfiable exactly
when a red/blue coloring of K_n has no monochromatic K5. The CNF has
binomial(n,2) variables and 2*binomial(n,5) clauses, each of width ten.
For n<5, there are no clauses and the formula is satisfiable.

This is a direct finite encoding, independent of RRE's DFS branching and
incremental triangle-pruning implementation. It does not imply that a solver
run has completed or that any particular Ramsey bound is proved.

## Reproducible exports

    rre encode-sat --vertices 42 --format dimacs --output r55-42.cnf
    rre encode-sat --vertices 43 --format smt2 --output r55-43.smt2

DIMACS variable IDs follow lexicographic edge order, starting at 1. The file
includes comments mapping each variable back to its edge. SMT-LIB2 uses named
Boolean edge variables and emits the same constraint family directly. Both
exporters are deterministic and require no third-party solver package. The CLI
streams large formulas to disk rather than materializing all clauses in memory.

## Independent checking and proof limits

The verify_boolean_model function checks a complete Boolean assignment against
every CNF clause; it does not trust a solver's SAT label. A SAT assignment can
be decoded to red edges and checked again with RRE's graph verifier. The test
suite compares the CNF truth value against that graph verifier for all 32,768
colorings of K6, and exhaustively checks all 1,024 K5 edge colorings: exactly
the two monochromatic assignments are rejected, while the other 1,022 pass.

This milestone exports and checks formulas; it does NOT yet invoke an external
SAT/SMT solver, parse solver proof logs, or certify UNSAT. A solver's bare UNSAT
output is not accepted as a mathematical proof. The next stage must add pinned
solver versions, complete run manifests, and independently checkable proof
artifacts (for example DRAT/LRAT for CNF), with solver output kept separate
from proof verification.

A timeout, crash, missing proof, or resource limit is inconclusive. No claim
that R(5,5) has been solved is made.
