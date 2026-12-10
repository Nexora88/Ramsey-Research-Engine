# Inside-out K43 frontier

## Strategy

The discovery path starts from verified K5-free K42 cores, extracts induced
K20-K24 subgraphs, canonicalizes them, and grows a persistent frontier one
vertex at a time:

`K20/K21/K22/K23/K24 -> ... -> K43`

Every induced seed is K5-free because it is an induced subgraph of a verified
K5-free source. Each extension is checked by RRE's exact monochromatic-K5
verifier. For target order 43, the necessary red-degree interval 18..24 is
applied at every layer; the lower-bound check includes the number of vertices
still available to each current vertex.

## Avoiding repeated work

The SQLite frontier store uses nauty `labelg` canonical graph6 strings as
unique keys. With colour policy `swap`, a graph and its global colour
complement share one canonical key. Canonical outputs are independently
checked against their input graphs using NetworkX isomorphism mappings before
they are stored.

The store persists:
- canonical representatives by layer;
- duplicate provenance (candidate hash, parent hash, extension mask);
- the next unexamined mask for each source graph and target order.

Mask intervals must be contiguous. Re-running a layer resumes at the stored
cursor; already canonicalized states are not inserted a second time.

## Heuristic and exactness boundary

Seed extraction samples low-degree, high-degree and seeded-random induced
subsets. Optional beam selection ranks partial graphs by current red-degree
balance. These are discovery heuristics and can omit possible K43 witnesses.

For each supplied source graph, the one-vertex mask enumeration and K5/degree
filters are exact. A layer is called exhaustive only relative to the supplied
source set. It does not establish that the sampled K20-K24 seeds cover every
possible K43 witness, nor does it prove unrestricted K43 UNSAT.

A K43 graph must still pass RRE's independent full-graph verifier before it is
reported as a witness. UNKNOWN, budget exhaustion, or an incomplete frontier
is never treated as UNSAT.
