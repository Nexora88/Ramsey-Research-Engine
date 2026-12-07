# McKay 42 single-vertex cut discovery — run 47841899169

- Source commit: `0a153dac9861fa93fbb3b50dc078b382cfe46331`
- Workflow: [McKay 42-vertex switch discovery](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47841899169)
- Artifact: `rre-mckay-42-switch-discovery-47841899169` (ID `16067879450`)
- Artifact size: 1,270 bytes
- Artifact SHA-256: `66408d4044224b9e446ff12aa42f143d2159e1638aabc40de1bc3961d4b4be47`
- Actions artifact expiry at capture: 2027-03-07T14:26:26Z

## Recorded result

| Metric | Result |
|---|---:|
| Supplied source representatives | 328 |
| Candidate attempts | 13,776 |
| Exact K5-valid candidates | 0 |
| Rejected by exact K5 verifier | 13,776 |
| New representatives after canonicalization | 0 |
| Duplicate candidates | 0 |

The transformation toggled every edge crossing the singleton cut `{v}), for each vertex of each supplied 42-vertex source record. Candidate canonicalization used nauty/Traces `labelg` with colour-swap equivalence. The artifact records the canonicalizer binary SHA-256 as `1081c1a80591034a0525a2ef27ee9b8521282415f10551d2defa5c3eb0985b570` and the pinned source catalogue SHA-256 as `067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb`.

## Interpretation

This is a reproducible negative result for this specific 13,776-member single-vertex-cut switch family: no candidate survived exact monochromatic-K5 verification. It does not establish completeness of the supplied catalogue, rule out other transformations, or prove that no new 42-vertex cores exist.

The raw Actions artifact is retained by GitHub only until the expiry above. This report preserves its run identity and digest; it is not a substitute for a permanent binary deposit.
