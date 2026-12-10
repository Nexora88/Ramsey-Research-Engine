# K43 Core Expansion Engine

## Scope

The rre.core_expansion.expand_one_vertex function performs deterministic,
exact one-vertex extensions of a supplied labelled two-colouring. The graph
model stores red edges; every absent edge is blue. For a source on m vertices,
the extension space has exactly 2^m masks. Bit i selects a red edge from the
new vertex to source vertex i; a zero bit selects blue.

Every returned child is checked with RRE's exact monochromatic-K5 verifier.
A source containing a monochromatic K5 is rejected before enumeration.

## Layered use

The function adds one vertex. A caller can feed accepted children into the
next layer, for example K24 -> K25 -> ... -> K43. This is a search primitive,
not a promise that the full frontier fits in memory or can be completed.
Use bounded mask intervals and explicit experiment budgets.

Example:

    from rre.core_expansion import expand_one_vertex
    from rre.graph import Graph

    core = Graph.from_edges(24, seed_edges)
    batch = expand_one_vertex(
        core,
        target_order=43,
        red_degree_bounds=(18, 24),
        max_masks=100_000,
    )
    print(batch.manifest())

## Degree feasibility

When red_degree_bounds=(L, U) is supplied, the engine applies only these
necessary conditions for a final red degree in [L, U]. After adding one
vertex, let r=target_order-(m+1) be the number of still-unadded vertices. Every current
vertex with red degree d must satisfy d <= U and d+r >= L. These tests do not
assert that a completion exists; they only discard partial states that
cannot reach the requested interval.

For K43, [18, 24] is the intended degree interval when justified by the
R(4,5)=25 bound. The engine does not hard-code this interval.

## Checkpoint and completeness semantics

A batch records start_mask, next_mask, and the source graph SHA-256. To
continue the same fixed-source mask scan, call the function again with
start_mask=previous_batch.next_mask and identical target order and degree
bounds. The caller must preserve those parameters alongside the manifest.

- status="exhaustive": this single batch starts at mask zero and examines all
  2^m masks.
- status="continuation_reaches_end": this interval reaches the final mask but
  starts after zero. It is only the final segment of a scan; it is not an
  exhaustive result by itself.
- status="budget_exhausted": this batch stopped before the end. It is not
  an UNSAT result and says nothing about unexamined masks.
- Degree pruning is a necessary-condition filter, not a proof of catalogue
  completeness.
- Exhausting one source does not cover other labelled or non-isomorphic cores,
  and does not establish unrestricted K43 nonexistence.

The current API returns accepted graphs in memory. Large searches should use
small batches and persist each batch's manifest and accepted graph
certificates externally. No new Ramsey bound or K43 witness is claimed by
this module.
