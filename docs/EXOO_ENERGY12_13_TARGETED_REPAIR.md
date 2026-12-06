# Exoo energy-12/13 targeted SAT repair

This experiment starts from the two archived PR32 local-search outputs, not from
the paper's original seed graphs:

- energy 12: `exoo-same-flips-plus-21-22.json`
- energy 13: `exoo-same-flips-no-deletion.json`

For each seed, the runner exhaustively enumerates every 5-subset of the 43
vertices and records every red or blue K5. The critical vertex set is the union
of the vertices in all those violations. Every edge incident to at least one
critical vertex is free; all other edge variables are fixed to the archived
seed's colour.

The expected deterministic scope is:

| Seed | Violations | Critical vertices | Free edges | Fixed edges |
|---|---:|---:|---:|---:|
| energy 12 | 12 | 19 | 627 | 276 |
| energy 13 | 13 | 18 | 603 | 300 |

Glucose4 and CaDiCaL run through python-sat; Kissat 4.0.4 runs through its
pinned native command-line build because the installed python-sat wheel does not
provide the `kissat404` backend. All three solvers receive byte-identical DIMACS
CNF, including identical unit clauses for fixed edges. Kissat emits ASCII DRAT
(`--no-binary`), which is independently checked by the same pinned DRAT-trim. The CNF, solver version, runtime, conflict statistics,
RSS before/after and delta, model/proof files and SHA-256 manifest are archived.

A SAT result is accepted only if its complete assignment satisfies the CNF,
respects every fixed edge, and the reconstructed 43-vertex graph passes RRE's
independent exact monochromatic-K5 verifier.

An UNSAT result is called certified only if a proof is emitted and the pinned
external DRAT-trim checker reports `s VERIFIED`. A solver's UNSAT status without
a checked proof remains uncertified. UNKNOWN, timeouts and backend errors are
inconclusive.

**Scope limitation:** this is a seed-specific constrained repair neighbourhood.
An UNSAT result excludes only this neighbourhood and does not establish
unrestricted K43 UNSAT or an upper bound on R(5,5). A SAT result that passes
the full graph verifier would be a valid K43 witness and would prove
R(5,5) >= 44.
