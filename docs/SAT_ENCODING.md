# Solver-Independent SAT Encoding for R(5,5)

RRE's SAT encoding is an original implementation of the elementary two-color
Ramsey constraint, not a claim that the underlying mathematical idea is new.
It is intended to make later solver experiments reproducible and independently
checkable.

## Variable convention

For every unordered pair of vertices \(0 \le u < v < n\), create exactly one
1-based DIMACS variable in lexicographic edge order. A true variable means the
edge is red; a false variable means it is blue.

The variable number is

\[
x(u,v)=\frac{u(2n-u-1)}{2}+(v-u).
\]

Thus there are \(\binom{n}{2}\) variables.

## Clauses

For every 5-element vertex set \(S\), let \(E(S)\) be its ten edge variables.
Emit exactly two clauses:

- \(\bigvee_{e\in E(S)} \neg e\), forbidding all ten edges from being red;
- \(\bigvee_{e\in E(S)} e\), forbidding all ten edges from being blue.

The clauses are emitted deterministically: 5-sets in lexicographic order,
red-forbidding clause first, blue-forbidding clause second. The total is
\(2\binom{n}{5}\) clauses for \(n\ge5\), and zero otherwise.

The implementation streams DIMACS output; it does not need to retain the
entire formula in memory. The CLI reports the exact variable count, clause
count, and SHA-256 of the emitted file.

## Validation and limits

The test suite checks the encoding's truth table against RRE's graph verifier
for every labeled graph on five vertices. This is a finite implementation
cross-check, not a proof of the Ramsey number.

A SAT assignment can be converted to a graph and checked with the exact graph
verifier. An UNSAT answer is not accepted as proof merely because a solver
prints UNSAT. A future UNSAT workflow must pin the solver and version,
preserve the exact CNF and its hash, emit a proof artifact (for example DRAT or
LRAT), and validate that artifact with a separately maintained checker.
Timeouts, crashes, missing proof files, and unsupported proof formats are
inconclusive—not UNSAT proofs.

## Provenance and authorship

The CNF emitter and DIMACS serialization in RRE are project implementations.
The encoding follows directly from the definition of a red/blue edge coloring
with no monochromatic K5. It does not import another project's graph catalog
or claim any external solver's result as an RRE discovery.
