# Nauty canonicalization, 42-vertex discovery, and unrestricted K43 SAT

## Canonicalization and equivalence policy

RRE uses the pinned `pynauty==2.8.8.1` binding, which bundles nauty 2.8.8.
The binding is GPL-3.0; review the dependency/license implications before
redistributing a combined binary. Traces is not silently claimed as active:
this implementation uses nauty through pynauty.

Two equivalence relations are reported separately:

1. labelled-colour isomorphism (vertex relabelling only);
2. colour-isomorphism (vertex relabelling plus one global colour swap).

Canonical certificates are compared as exact byte strings. SHA-256 is only an
index/fingerprint. Any reported isomorphism map is checked against every pair
of vertices, including both edges and non-edges. The map verifier does not call
nauty.

## 42-vertex discovery pilot

`rre.discovery.run_mutation_search` is a deterministic, seed-pinned baseline:
it samples edge-flip mutations from supplied valid 42-vertex representatives,
then applies the exact full RRE monochromatic-K5 verifier. Only zero-conflict
graphs proceed to nauty deduplication and candidate storage. The JSONL log
records every trial, including rejected candidates and zero-yield outcomes.

This is intentionally a control experiment, not a claim that blind mutations
are an efficient discovery method. Subsequent search strategies should include
conflict-directed repair and switching with exact verification, each with
separate seeds, budgets, and provenance.

## Unrestricted K43 exact SAT target

The repository's unrestricted `build_r55_cnf(43, symmetry_breaking=False)`
is the mathematical target. It has 903 edge variables and
2 * binom(43,5) = 1,925,196 clauses. No Exoo seed, regularity condition,
circulant restriction, fixed-core assumption, or 22+22 partition is permitted
to remove assignments from this target.

An AI-guided controller may rank branch variables, choose cube sizes, and
allocate solver time from measured conflict/propagation data. It may not:
- remove or weaken clauses;
- prune a cube without a sound proof;
- infer SAT/UNSAT from a model prediction;
- report a partial cube cover as a global result.

For cube-and-conquer, cubes must be disjoint and their union must cover the
entire assignment space. Global UNSAT requires a checked UNSAT proof for every
cube plus a machine-checkable coverage manifest. Any SAT model is checked by
RRE's full graph verifier. Each UNSAT proof must be checked by an independent
DRAT/DRUP checker. UNKNOWN, timeout, crash, OOM, missing proof, failed proof,
or incomplete cube coverage is inconclusive.

Interpretation:
- a verified unrestricted K43 SAT witness proves R(5,5) >= 44;
- a verified unrestricted K43 UNSAT proof proves R(5,5) <= 43; combined with
  the established lower bound 43, this would establish R(5,5)=43;
- fixed-core UNSAT results exclude only those specific extension cases.

## Current implementation boundary

This change installs the canonicalization and candidate-deduplication
foundation plus a bounded reproducible mutation baseline. It does not claim
that a new graph has been found or that the full K43 SAT campaign has completed.
The unrestricted K43 formula is defined by existing RRE code; a production
AI-guided cube-and-conquer controller and proof-complete global run remain
separate engineering/research work. Do not describe a timeout or UNKNOWN as
evidence for either outcome.
