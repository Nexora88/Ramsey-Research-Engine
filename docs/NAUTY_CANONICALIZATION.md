# Nauty/Traces canonicalization and isomorphism cleanup

RRE includes a batch canonicalization adapter for nauty/Traces' labelg.
Install nauty so that labelg is on PATH, then install the research extra:

```sh
sudo apt-get install nauty
python -m pip install -e ".[dev,research]"
```

The adapter sends graph6 records to labelg -q, validates output cardinality
and graph order, decodes every result, and checks that each canonical form is
isomorphic to its input. NetworkX VF2 recovers a candidate bijection; RRE
independently checks that bijection against every unordered vertex pair.

Two equivalence policies are deliberately separate:

- fixed: graph isomorphism without swapping red and blue;
- swap: graph isomorphism after optionally taking the global colour
  complement, represented by the lexicographically smaller canonical graph6.

Hashes are lookup accelerators. Canonical graph6 strings determine buckets,
and a positive duplicate decision still requires an exact mapping followed
by RRE's edge-by-edge verification.

This component canonicalizes and deduplicates supplied candidate sets; it
does not establish that the McKay catalogue is complete. A candidate absent
from the known catalogue is only new relative to that supplied catalogue,
not a proof of global novelty or completeness.
