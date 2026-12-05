# RRE Architecture

RRE is a reproducible research codebase, not a claim that R(5,5) has been solved.

## Layers

- `rre.graph`: validated undirected simple graphs encoded as Python integer bitsets.
- `rre.verify`: exact search for red K5 and blue K5 (a K5 in the complement).
- `rre.certificate`: versioned JSON serialization; imported claims are recomputed.
- `rre.native`: optional C++20/pybind11 acceleration adapter.
- `rre.cli`: command-line entry point.
- `cpp/`: native implementation.
- `tests/`: regression and contract tests.

## Trust boundaries

A certificate's stored verification result is descriptive only. Import validates the graph hash; callers must invoke the verifier to establish the graph property. The Python implementation is the reference implementation. Native results are checked against it in tests when the extension is available.

## Scope of v0.1

This milestone does not implement SAT solving, distributed scheduling, AI strategy generation, formal Lean proofs, or an exhaustive Ramsey-number proof.
