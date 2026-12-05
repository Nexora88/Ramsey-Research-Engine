# McKay 42-to-43 fixed-core extension experiment

## Purpose

Search for a 43-vertex two-colouring of the complete graph with no monochromatic K5 by extending each supplied, independently validated 42-vertex McKay record by one new vertex. This is a targeted witness search, not a proof that the supplied catalog is complete.

## Reduced encoding

For a fixed 42-vertex core, all 861 old-edge colours are constants. Introduce exactly 42 Boolean variables: variable i+1 represents the edge from old vertex i to the new vertex; true means red and false means blue.

A monochromatic K5 involving the new vertex must consist of a monochromatic K4 already present in the core plus four new incident edges of that same colour. Therefore each red core K4 {a,b,c,d} contributes the clause (-x_a OR -x_b OR -x_c OR -x_d), and each blue core K4 contributes (x_a OR x_b OR x_c OR x_d). No other clauses are needed for excluding newly created monochromatic K5s because the fixed core is validated first.

The formula has 42 variables and exactly red-core-K4-count plus blue-core-K4-count clauses. Counts and runtimes must be measured; no minutes-scale guarantee is assumed.

## Complement-pair economy

The complement of a core has a valid extension if and only if the original core has one: complement every old edge and invert all 42 new-edge colours. It is therefore sufficient to solve one orientation per supplied record rather than repeat each experiment for its complement. The 328 supplied records represent 656 complement-closed orientations. This does not deduplicate isomorphic records within the catalog.

## Interpretation

- SAT: independently reconstruct and verify the resulting 43-vertex graph. A valid model establishes R(5,5) >= 44.
- UNSAT: accept only with a solver proof independently checked by DRAT-trim. It proves only that this specific labelled core has no one-vertex extension.
- UNKNOWN, timeout, interruption, missing proof, or failed proof checking: inconclusive.
- UNSAT for all 328 supplied records does not prove no 43-vertex witness exists, because the supplied catalog is not asserted complete.

## Reproducibility and resource policy

Every core is identified by its graph digest; catalog bytes and provenance are hash-checked before use. Record solver/version, formula hash, variable and clause counts, elapsed time, peak RSS, status, model/proof hashes, and independent verification per core. Use per-core checkpoints so time-limited Actions jobs can resume without repeating completed cores.

The first pilot should report K4 counts and solve the first ten cores before scheduling all 328. Keep the existing 43-46 campaign as a separate baseline.

## Symmetry safety

Root-row symmetry rules for the unrestricted 43-vertex problem must not be blindly imposed on a fixed labelled core. A permutation of core vertices is safe only when it is an automorphism of that exact core and the formula/certificate mapping preserves that action. The fixed-core encoder intentionally adds no unproven symmetry constraints.
