"""Exact SAT encoding for bounded edge-flip perturbations of a seed graph."""
from __future__ import annotations

from collections.abc import Iterable
from itertools import combinations
from typing import Any

from .graph import Graph


def monochromatic_k5s(graph: Graph) -> list[tuple[str, tuple[int, ...]]]:
    """Enumerate every red and blue K5 in a graph colouring."""
    red = {
        (u, v)
        for u in range(graph.n)
        for v in range(u + 1, graph.n)
        if graph.adjacency[u] & (1 << v)
    }
    found: list[tuple[str, tuple[int, ...]]] = []
    for group in combinations(range(graph.n), 5):
        pairs = tuple(combinations(group, 2))
        if all(edge in red for edge in pairs):
            found.append(("red", group))
        elif all(edge not in red for edge in pairs):
            found.append(("blue", group))
    return found


def _normalise_edge(edge: tuple[int, int] | list[int], n: int) -> tuple[int, int]:
    if not isinstance(edge, (tuple, list)) or len(edge) != 2:
        raise ValueError("each candidate edge must contain two endpoints")
    u, v = edge
    if type(u) is not int or type(v) is not int:
        raise ValueError("candidate edge endpoints must be integers")
    if not (0 <= u < n and 0 <= v < n) or u == v:
        raise ValueError("candidate edge endpoints must be distinct valid vertices")
    return (u, v) if u < v else (v, u)


def edge_flip_candidate_pool(
    graph: Graph, extra_edges: Iterable[tuple[int, int]] = (),
) -> list[tuple[int, int]]:
    """Return the union of edges in all current monochromatic K5s plus extras."""
    pool: set[tuple[int, int]] = set()
    for _, vertices in monochromatic_k5s(graph):
        pool.update(combinations(vertices, 2))
    for edge in extra_edges:
        pool.add(_normalise_edge(edge, graph.n))
    return sorted(pool)


def build_edge_flip_cnf(
    graph: Graph, candidate_edges: Iterable[tuple[int, int]],
) -> tuple[list[list[int]], dict[str, Any], list[tuple[int, int]]]:
    """Encode every K5 constraint for flips restricted to candidate_edges.

    Variable x_e=true means flip edge e relative to the seed.  For every
    5-vertex set, the generated clauses forbid the post-flip colouring from
    making all ten edges red or all ten edges blue.  Edges outside the pool
    remain fixed.  This is exact for the selected edge pool, not unrestricted
    over all graph edges.
    """
    pool = sorted({_normalise_edge(edge, graph.n) for edge in candidate_edges})
    edge_to_var = {edge: index for index, edge in enumerate(pool, 1)}
    red = {
        (u, v)
        for u in range(graph.n)
        for v in range(u + 1, graph.n)
        if graph.adjacency[u] & (1 << v)
    }
    violations = monochromatic_k5s(graph)
    clauses: list[list[int]] = []
    seen: set[tuple[int, ...]] = set()
    empty_clause_count = 0

    for group in combinations(range(graph.n), 5):
        pairs = tuple(combinations(group, 2))
        fixed = [edge for edge in pairs if edge not in edge_to_var]

        # A red K5 is possible only when every fixed edge is red.
        if all(edge in red for edge in fixed):
            clause = [
                edge_to_var[edge] if edge in red else -edge_to_var[edge]
                for edge in pairs
                if edge in edge_to_var
            ]
            canonical = tuple(sorted(set(clause)))
            if not canonical:
                empty_clause_count += 1
            if canonical not in seen:
                seen.add(canonical)
                clauses.append(list(canonical))

        # A blue K5 is possible only when every fixed edge is blue.
        if all(edge not in red for edge in fixed):
            clause = [
                -edge_to_var[edge] if edge in red else edge_to_var[edge]
                for edge in pairs
                if edge in edge_to_var
            ]
            canonical = tuple(sorted(set(clause)))
            if not canonical:
                empty_clause_count += 1
            if canonical not in seen:
                seen.add(canonical)
                clauses.append(list(canonical))

    pool_set = set(pool)
    covers_seed_violations = all(
        any(edge in pool_set for edge in combinations(vertices, 2))
        for _, vertices in violations
    )
    metadata: dict[str, Any] = {
        "schema": "rre.bounded-edge-flip-k5-cnf",
        "schema_version": 1,
        "vertices": graph.n,
        "seed_graph_sha256": graph.digest(),
        "seed_monochromatic_k5_count": len(violations),
        "seed_red_k5_count": sum(color == "red" for color, _ in violations),
        "seed_blue_k5_count": sum(color == "blue" for color, _ in violations),
        "candidate_edge_count": len(pool),
        "candidate_pool_covers_seed_violations": covers_seed_violations,
        "clauses": len(clauses),
        "empty_clause_count": empty_clause_count,
        "scope": "all K5 constraints, with flips restricted to the supplied candidate edge pool",
    }
    return clauses, metadata, pool


def apply_edge_flips(
    graph: Graph, candidate_edges: Iterable[tuple[int, int]],
) -> Graph:
    """Return the graph obtained by toggling the supplied red/blue edge colours."""
    red = {
        (u, v)
        for u in range(graph.n)
        for v in range(u + 1, graph.n)
        if graph.adjacency[u] & (1 << v)
    }
    for raw_edge in candidate_edges:
        edge = _normalise_edge(raw_edge, graph.n)
        if edge in red:
            red.remove(edge)
        else:
            red.add(edge)
    return Graph.from_edges(graph.n, sorted(red))
