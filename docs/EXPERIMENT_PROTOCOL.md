# Experiment Protocol

Every experiment must record:

- RRE version and source commit.
- Input graph SHA-256.
- Algorithm and parameters.
- Random seed, if applicable.
- Python/compiler/platform versions.
- Start/end time and elapsed duration.
- Exit status and verification output.

Randomized runs must accept an explicit seed. Failed, interrupted, and timed-out experiments must remain visible in the experiment log. Never convert a search timeout or heuristic failure into an UNSAT claim.
