# Structured K20--K24 core and layered frontier workflow

## Core family

`rre.core_generators` enumerates undirected circulant graphs on
`Z_n` by choosing a subset of cyclic red distances
`1..floor(n/2)`. Each graph is vertex-transitive. The candidate-space sizes
are 1,024 (K20), 1,024 (K21), 2,048 (K22), 2,048 (K23), and 4,096 (K24).
Every yielded core is independently checked for red and blue K5s.

Generate all valid canonical representatives:

```bash
python scripts/generate_circulant_cores.py --orders 20 21 22 23 24 \
  --output-dir artifacts/circulant-seeds
```

The generator's output is only a structured circulant subfamily. It is not
a complete census of K_m-free graphs or all vertex-transitive graphs.

## SAT model enumeration and resume

For each supplied core K_m, RRE creates m incidence variables and uses one
blocking clause after each model. It independently validates every expanded
K_(m+1) graph, then canonicalizes the child under nauty/Traces and global
colour swap before retaining it in the frontier.

`enumerate_extension_models` accepts a checkpoint path. The checkpoint binds
the source graph hash, exact formula hash, solver, canonicalizer, proof mode,
all blocking clauses, and graph6 encodings of retained models. A retry with a
larger model or conflict budget reloads the same checkpoint and continues.
Malformed or mismatched checkpoints fail closed.

The final residual UNSAT proof is paired with a DIMACS file containing the
base extension formula plus every blocking clause. Only a successful external
DRAT-trim verification yields
`MODEL_ENUMERATION_EXHAUSTIVE_PROOF_VERIFIED`. A solver's bare UNSAT result,
a model cap, or UNKNOWN is not a completed enumeration.

## Canonical ledger identity

The experiment key includes the canonical source graph SHA-256, canonical
order, exact formula SHA-256, canonical movable-edge coordinates, solver and
version, budget, task kind, and canonicalization policy. The raw labelled
source hash is retained as provenance but excluded from the key so that
isomorphic inputs do not create separate experiments. The canonical movable
edge list is produced only by `canonicalize_edge_set`, which independently
verifies the source-to-nauty vertex bijection. For one-vertex extensions, the
new vertex is fixed at canonical index m.

The append-only JSONL ledger retains UNKNOWN and incomplete runs but skips
only proof-backed terminal records. Validated graph6 children are persisted
with terminal records so the frontier can be reconstructed after restart.

## Resumable bounded run

```bash
python scripts/run_circulant_frontier.py --start-order 20 --target-order 24 \
  --ledger artifacts/frontier/experiments.jsonl --max-seed-cores 100 \
  --max-models-per-core 100 --conflict-budget 1000000 \
  --output artifacts/frontier/summary.json
```

The run is deliberately bounded. Its summary reports whether every processed
source core had a proof-verified exhaustive extension enumeration and whether
the frontier was truncated. Even a fully checked run covers only the selected
circulant seed subfamily; it is not an unrestricted K43 result.

## Publication reproduction

See [PAPER_REPRODUCTION_PROTOCOL.md](PAPER_REPRODUCTION_PROTOCOL.md) for the
separate Angeltveit--McKay (2026) graph-census audit. Do not conflate a
circulant seed experiment with reproduction of their full LP/gluing proof.


### Automorphism-safe movable-edge labels

A plain canonical labelling of an unmarked core is not enough to label a
selected repair neighborhood: an automorphism can move the selected vertices
while leaving the unmarked canonical graph unchanged. RRE therefore
canonicalizes a marked auxiliary graph. Each original vertex receives three
private leaves (identifying the original-vertex part); each movable vertex
receives an additional pendant path of length two. Nauty/Traces then
canonicalizes the core together with the selected movable-vertex class.
RRE independently verifies the source-to-canonical bijection and extracts
the core in that marked canonical order.

The current API intentionally accepts only two exact variable families:
all edges incident to the selected core vertices, or the incidence star from
those vertices to one distinguished appended vertex. Arbitrary edge subsets
are rejected rather than assigned potentially non-invariant labels. The
canonical record hash identifies the marked core, and the ledger also hashes
the explicit canonical movable-edge list.

The marked auxiliary graph uses standard extended graph6 order headers when
its order exceeds 62 vertices. The RRE small-graph decoder remains strict;
the dedicated extended codec is tested on the 252-vertex marker construction
used for K42 movable-neighborhood identities.
