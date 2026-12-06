# R(5,5): 328 Fixed-Core Extension Checks from 42 to 43 Vertices

**Experiment date:** 2026-12-05  
**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**GitHub Actions run:** https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47552055272  
**Raw artifact:** `rre-mckay-42-to-43-run-47552055272.zip`

## Abstract

We tested whether each of 328 supplied 42-vertex two-coloured complete graphs admits an extension by one new vertex while preserving the absence of a monochromatic K5. All 328 fixed-core extension CNFs returned UNSAT, and all 328 DRUP proofs were independently accepted by DRAT-trim. A local integrity audit recomputed all 328 formula hashes and all 328 proof hashes against the campaign summary and per-core manifests; no mismatches were found.

The result is limited to the supplied cores and their colour complements. The supplied McKay collection has not been proved exhaustive for all 42-vertex K5-free two-colourings up to isomorphism. Therefore this experiment does **not** prove that no 43-vertex witness exists, does not establish R(5,5)=43, and does not change the established Ramsey bounds.

## Data provenance

Brendan D. McKay, “Combinatorial Data - Largest known Ramsey(5,5)-graphs”:

- Catalogue: https://users.cecs.anu.edu.au/~bdm/data/ramsey.html
- Graph6 data: https://users.cecs.anu.edu.au/~bdm/data/r55_42some.g6
- Source licence recorded by the project: CC-BY-4.0
- Records: 328; source file size: 47,888 bytes
- Provenance manifest SHA-256: `067902e853d87b49bcef0d1c4e3bbadd238ee18bc65341b079a3ca4780eccb`

## Encoding

For each fixed 42-vertex core, the extension problem uses one Boolean variable for each edge from the new vertex to an existing vertex (42 variables total). Each red K4 in the core yields a clause requiring at least one of the four new incident edges to be blue. Each blue K4 yields a clause requiring at least one of the four new incident edges to be red. These clauses are exactly the conditions needed to prevent the new vertex from completing a monochromatic K5 with a K4 already present in that fixed core.

This is a fixed-core extension encoding, not an unrestricted 43-vertex encoding.

## Results

| Measure | Result |
|---|---:|
| Fixed cores processed | 328 / 328 |
| Terminal solver results | 328 UNSAT |
| DRAT-trim accepted proofs | 328 / 328 |
| SAT extensions | 0 |
| UNKNOWN / inconclusive cores | 0 |
| Distinct core hashes | 328 |
| Distinct formula hashes | 328 |
| Total CNF clauses | 758,044 |
| Variables per CNF | 42 |
| Clauses per CNF | 2,297–2,331 |
| Mean clauses per CNF | 2,311.11 |
| Solver-reported cumulative time | 0.6145 s |
| DRAT-trim cumulative time | 17.3071 s |
| Local hash mismatches | 0 |

Each proof checker result included the explicit `s VERIFIED` acceptance status.

## Reproducibility

- Artifact ID: `15946690145`
- Artifact size: 3,336,852 bytes
- Artifact SHA-256: `099e3e27ac2c09d1ca10a02df0863e74b26f9811fa2231f8d4eb8d01c14c7816`
- DRAT-trim source commit: `effa1dcce85c878236f8313133dff1a2b766cd7c`
- DRAT-trim binary SHA-256: `417f11148f3f62289f5932d33ea1fda1386f6af54e048e7db7934d4d155b94bd`

The raw ZIP contains 328 CNFs, 328 DRUP proofs, 328 per-core manifests, a campaign summary and checkpoint. Verify the archive hash first, then the individual formula/proof hashes, then rerun DRAT-trim against each exact CNF/DRUP pair.

## Mathematical interpretation

For each supplied core C, a verified UNSAT result establishes that C has no valid one-vertex extension. The same statement applies to the colour-complement of C by swapping red and blue. It does not follow that every possible 42-vertex K5-free core is represented in this collection.

A global conclusion would require either a verified K43 witness (proving R(5,5) >= 44), or a sound unrestricted K43 UNSAT encoding with a complete independently checked proof (proving R(5,5) <= 43). A green workflow status alone is not a mathematical result. Timeouts, UNKNOWN, budget exhaustion, missing proofs and unverified proofs are inconclusive.

## Conclusion

This is a proof-checked computational result for the 328 supplied fixed-core extension instances. Its contribution is the auditable exclusion of those specific extensions, not a new Ramsey-number bound. Preserve the raw evidence unchanged and retain this scope statement in any public release.


## Independent archived rerun (2026-12-06)

A second run independently reproduced the same catalogue-only result:

- Workflow: https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47616472533
- Source commit: `6ae61ab467662b37257986db81027dbe6d084ae9`
- Artifact ID: `15973308634`
- Artifact size: 3,336,852 bytes
- Artifact SHA-256: `b10d8a2b170c4e0247a92002d1be7bb059e1a0153f5417a2ad10d7c1549c5943`

I downloaded this second archive and audited its contents directly. It contains 328 CNFs, 328 DRUP proofs, 328 per-core manifests, a campaign summary and checkpoint. All 328 summary records are terminal UNSAT; all 328 per-core manifests report `proof_verified=true` and external DRAT-trim status `verified` with an explicit `s VERIFIED` line. I recomputed every CNF and DRUP SHA-256 against the per-core manifests and campaign summary: **328/328 matched, zero mismatches**. The archive ZIP digest also matched GitHub's artifact API digest.

This independent rerun strengthens the reproducibility record but does not expand the mathematical scope: it is still the same supplied 328-core catalogue and fixed-core extension encoding. It does not prove that the catalogue is exhaustive.
