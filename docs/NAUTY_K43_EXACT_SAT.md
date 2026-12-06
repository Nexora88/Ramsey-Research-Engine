# Nauty canonicalization, 42-vertex discovery, and unrestricted K43 SAT

## Canonicalization and equivalence policy

RRE uses the pinned `pynauty==2.8.8.1` binding, which bundles nauty 2.8.8.
The binding is GPL-3.0; review dependency/license implications before
redistributing a combined binary. Traces is not silently claimed as active:
this implementation uses nauty through pynauty.

Two equivalence relations are reported separately:

1. labelled-colour isomorphism (vertex relabelling only);
2. colour-isomorphism (vertex relabelling plus one global colour swap).

Canonical certificates are compared as exact byte strings. SHA-256 is only an
index/fingerprint. Every reported isomorphism map is checked against all
vertex pairs, including both edges and non-edges, independently of nauty.

## 42-vertex discovery pilot

The primary pilot, `rre.discovery.run_incremental_annealing_search`, grows a
random K30 colouring to K42 one vertex at a time. At each order it uses the
compiled C++ simulated-annealing engine to reduce the exact monochromatic-K5
count. It appends the next vertex only after energy reaches zero and the
independent Python verifier confirms the graph. Each stage records its seed,
iteration budget, energy trace, graph hash, and restartable checkpoint.

At order 42, nauty canonical certificates are compared byte-for-byte against
the 328 supplied representatives under the selected colour-swap policy.
Every duplicate decision carries a vertex bijection checked against all
edges and non-edges. New candidates are stored separately from known classes.
A bounded edge-flip mutation search remains available as a control experiment.

The incremental construction is inspired by a method described in the
McKay-Radziszowski paper; this is a new reproducible seed/parameter campaign,
not a claim that the underlying search idea is novel. Stalled stages,
zero-yield runs, and time-budget exhaustion are inconclusive.

## Unrestricted K43 exact SAT target

The repository's unrestricted `build_r55_cnf(43, symmetry_breaking=False)`
is the mathematical target. It has 903 edge variables and
2 * binom(43,5) = 1,925,196 clauses. No Exoo seed, regularity condition,
circulant restriction, fixed-core assumption, or 22+22 partition may remove
assignments from this target.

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

This change installs canonicalization, duplicate-map auditing, and a bounded
incremental K30-to-K42 search pilot. It does not claim a new graph, catalogue
completeness, or a completed K43 SAT/UNSAT result. The existing order-43
research campaign runs the unrestricted formula with large finite budgets.
The adaptive AI-guided cube-and-conquer controller and proof-complete global
UNSAT coverage remain separate engineering/research work. Never treat a
timeout or UNKNOWN as evidence for either outcome.
