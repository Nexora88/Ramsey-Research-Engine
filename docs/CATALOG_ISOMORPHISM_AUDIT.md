# Exact candidate-to-catalog isomorphism audit

RRE can compare every induced 42-vertex subgraph of a verified candidate
against each of the 328 supplied McKay catalog records and their 328
complements.

## Run

```sh
python -m pip install -e ".[dev,research]"
rre compare-catalog --candidate candidate.json --json
```

The candidate must be an RRE graph certificate and must independently pass
the exact red/blue K5 verifier. The catalog file is decoded with RRE's strict
graph6 parser. Its SHA-256, record count, and vertex order must agree with the
YAML provenance manifest. Every catalog record is also checked by RRE's
K5 verifier before matching.

For fast rejection, the audit indexes each stored graph and complement by
edge count, sorted degree sequence, and triangle count. These are isomorphism
invariants, not proofs of isomorphism. Surviving pairs are tested with the
pinned NetworkX VF2 matcher. For every positive result, RRE independently
checks the returned bijection against every adjacency pair and records the
mapping, candidate vertex subset, graph hash, catalog record and orientation.

## Complexity and limitations

For an n-vertex candidate the audit examines `binomial(n, 42)` induced
subgraphs. This is 1 for n=42, 43 for n=43, 946 for n=44, 12,341 for n=45,
and 135,751 for n=46. (The audit does not enumerate colorings; it audits one
candidate graph at a time.) Fingerprints reduce expensive exact isomorphism
checks, but worst-case runtime depends on candidate structure and hardware.

A match proves that the identified induced subgraph is isomorphic to a
specific supplied record or its complement. No match proves only that the
candidate's checked 42-subgraphs do not match this supplied dataset. It does
not prove novelty, completeness of the published catalog, or a new Ramsey
bound. The catalog source itself cautions that the known list may be
incomplete.

NetworkX is pinned to 3.4.2 as a search engine only. RRE does not delegate
the final positive claim to NetworkX: each mapping is checked independently
by RRE's own adjacency verifier. Source page, direct upstream URL, pinned
transport-mirror commit and dataset digest are retained in the result.
