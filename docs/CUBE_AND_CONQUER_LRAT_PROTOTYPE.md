# Cube-and-Conquer and LRAT prototype

This prototype adds auditable proof orchestration primitives. It does **not**
claim to implement a cuber, a SAT solver, a DRAT-to-LRAT converter, or an LRAT
proof checker.

## Cube partition contract

`rre.cube_and_conquer.enumerate_cubes` enumerates every assignment to an
explicit ordered list of split variables. For each cube, the child CNF is
constructed as the exact parent CNF plus one unit clause per cube literal.
The campaign manifest records:

- the parent CNF path and SHA-256;
- split variables;
- every cube's signed assumptions;
- each child CNF and its SHA-256;
- each proof and its SHA-256.

`verify_cube_campaign` rejects missing/duplicate/non-exhaustive cubes, changed
parent or child inputs, and changed proof files. It rebuilds each child CNF and
requires byte-for-byte hash identity before invoking the configured external
DRAT-trim executable. The parent is classified UNSAT only if every cube is
present and every child proof is externally accepted. Any timeout, missing
proof, or checker rejection leaves the campaign inconclusive.

The first prototype deliberately limits explicit enumeration to at most
(2^{20}) cubes. This is a manifest/verification layer, not a scalable
lookahead cuber. A production March_cu or equivalent adapter must additionally
record cuber version, decision trace, cube assumptions, parent formula hash,
and a complete cube-coverage certificate.

## DRAT to LRAT adapter contract

`convert_drat_to_lrat` and `verify_lrat_with_checker` execute caller-supplied
argument arrays without a shell. Commands accept these placeholders:

- converter: `{cnf}`, `{drat}`, `{lrat}`;
- checker: `{cnf}`, `{lrat}`.

The caller must pin and record the converter/checker source revision, build
recipe, binary SHA-256, and exact success marker. Conversion success is
explicitly **not** proof verification. The LRAT checker adapter accepts a
result only on exit code zero and an exact configured success-marker line.
Timeouts and all other outcomes are not verified.

No particular LRAT tool is bundled or represented as tested by this PR.
Before a publication-grade run, select a concrete maintained converter and
independent LRAT checker, pin their source commits, build reproducibly, and add
integration tests using real certificates. Compare proof size, conversion
time, checker time, and peak RSS against the existing DRAT-trim baseline.

## Reproducibility and scope

All proof acceptance is scoped to the exact CNF SHA-256 and proof SHA-256
recorded in the output. Child proofs certify child formulas only; the parent
UNSAT conclusion additionally depends on the exhaustive, disjoint cube
partition check. None of this establishes a global Ramsey-number result or
proves the completeness of the McKay 42-vertex catalogue.
