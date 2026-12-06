# McKay 42-vertex one-vertex cut-switch discovery

Run after installing nauty/Traces and the pinned research dependencies:

```sh
python -m pip install -e ".[dev,solvers,research]"
sudo apt-get install nauty
python scripts/discover_mckay_42_switches.py --output-dir artifacts/mckay-42-switches
```

The pilot enumerates 42 single-vertex cut switches for each of the 328
published source representatives (13,776 attempts). A switch toggles exactly
the edges crossing the cut containing one vertex. The 328 colour complements
need not be processed separately because the deduplication policy explicitly
quotients global colour interchange.

Every generated graph is checked by RRE's exact monochromatic-K5 verifier.
Only valid candidates enter nauty/Traces canonicalization. Candidate
canonical forms are compared against all supplied source representatives
and earlier accepted candidates under graph isomorphism plus global colour
swap. Every positive duplicate mapping is checked edge-by-edge by RRE.

The manifest records all attempt counts, rejected candidates, accepted
candidates, canonicalizer binary hash, dataset hash, output hashes, and
sampled duplicate mappings. The candidate graph6 file retains every valid
switch output; the new-representatives file retains only candidates not
equivalent to the supplied catalogue or an earlier accepted candidate.

This is intentionally a narrow, reproducible first search family. Zero new
representatives would mean only that this one-vertex switching experiment
found none. It would not show that no other 42-vertex Ramsey graphs exist,
and it would not establish completeness of McKay's 656 known colourings.


## First archived pilot result

GitHub Actions run 47673135844 completed the full 13,776-attempt campaign on 2026-12-06. All 13,776 switched candidates were rejected by the exact K5 verifier; there were 0 valid candidates, 0 duplicates, and 0 new representatives. This is a negative result for this single-vertex cut-switch family only, not a completeness result for the 42-vertex catalogue.

Artifact: `rre-mckay-42-switch-discovery-47673135844`
Artifact SHA-256: `b51175ea749b7a59f465dfa72f51dd4abe0a0dbf21a41db4abb67b08bf321dbb`
Source catalog SHA-256: `067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb`


## McKay K42-to-K43 fixed-core extension pilot

GitHub Actions run 47673343892 tested the first 10 source cores. All 10 fixed-core extension CNFs returned UNSAT; each proof passed RRE's internal DRUP checker and the pinned external DRAT-trim checker. The records are individually terminal and externally verified.

This excludes only a one-vertex K43 extension of each of these 10 selected 42-vertex cores. It is not an unrestricted K43 UNSAT proof and does not imply that the full 42-vertex source catalogue is complete.

Artifact: `mckay-42-to-43-10-47673343892`
Artifact SHA-256: `1de78baf26085575f8fd61a21f221a197424a55ba3a889751527cb98a58020bc`
External DRAT-trim commit: `effa1dcce85c878236f8313133dff1a2b766cd7c`
