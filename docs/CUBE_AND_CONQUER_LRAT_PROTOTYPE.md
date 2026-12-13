# Cube-and-Conquer and LRAT prototype

This PR now includes a real-tool smoke pipeline for March_cu partitioning, CaDiCaL child solving, DRAT-trim LRAT conversion, and independent CakeLPR checking. The Python layer validates variable-depth cube coverage and exact child-CNF reconstruction. The smoke test is a small integration fixture, not a production-scale K43 proof run.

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


## Real March_cu and LRAT integration added

The RRE adapter now parses March_cu's actual `-o` output format:
`a <signed assumptions> 0`. Unlike the original fixed-depth enumerator, the
new `verify_cube_partition` accepts variable-length cubes and proves that the
partial assignments are pairwise disjoint and cover the complete Boolean
assignment space. It uses recursive Shannon splitting over the remaining
variables; any overlap or uncovered branch is rejected.

`verify_march_cu_lrat_campaign` additionally checks:

- the exact parent CNF and March_cu partition SHA-256 values;
- the cube list parsed from the raw partition file against the manifest;
- every child CNF by rebuilding parent CNF plus the exact cube unit clauses;
- every DRAT proof hash;
- conversion using the pinned DRAT-trim `-L` LRAT output path;
- independent LRAT acceptance by CakeLPR, requiring exit code zero and the
  exact `s VERIFIED UNSAT` line.

The parent is reported verified only if the partition is complete and every
child proof passes both conversion and the independent CakeLPR checker.

### Pinned toolchain smoke workflow

The new workflow
`.github/workflows/cube-conquer-lrat-integration.yml` builds these upstream
sources at fixed commits:

| Component | Upstream revision | Role |
|---|---|---|
| March_cu (CnC) | `705b60c6491ef2b61988b3ce6ac674be1b90571d` | Look-ahead cuber |
| CaDiCaL | `e4d9bd93af444c6575a908a24da2c4130cb2a1c7` | Child SAT solving with DRAT proof output |
| DRAT-trim | `2e3b2dc0ecf938addbd779d42877b6ed69d9a985` | DRAT checking and `-L` LRAT generation |
| CakeLPR | `033aad53d1733bd4b8ca41cf6f1b5fb5d84f8de2` | Independent LRAT proof checking |

The workflow runs `scripts/cube_conquer_lrat_toolchain_smoke.py` on a small
three-variable UNSAT fixture. It records raw cuber/solver logs, child CNFs,
DRAT/LRAT files, the manifest, and the final checker result as a 90-day
Actions artifact. The smoke fixture proves tool interoperability only; it
does not establish performance or scalability on the large RRE K43/gluing
formulas. CI must pass before this integration is considered operational.

## Remaining production gates

- Validate March_cu's partition on a nontrivial RRE-generated CNF and preserve
  its raw output, tool binary hash, and coverage result.
- Run multiple CaDiCaL and Kissat workers in parallel on the resulting cubes;
  record SAT/UNSAT/UNKNOWN separately and never treat UNKNOWN as proof.
- For each UNSAT child, preserve solver DRAT, DRAT-trim-generated LRAT, and
  CakeLPR result, all tied to exact child-CNF and proof hashes.
- Stress-test CakeLPR memory/stack settings on large LRAT proofs; a checker
  resource exhaustion is inconclusive, not rejection or acceptance.
- Only after those tests pass, use the pipeline for the 24–36 vertex gluing
  instances. This PR's smoke fixture is not itself a gluing experiment.
