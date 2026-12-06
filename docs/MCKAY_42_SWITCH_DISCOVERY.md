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
