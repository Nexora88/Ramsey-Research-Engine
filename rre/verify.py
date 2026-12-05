"""Exact monochromatic-clique verification."""
from __future__ import annotations

from itertools import combinations
from time import perf_counter
from typing import Any

from .graph import Graph

K = 5


def _find_clique(rows: tuple[int, ...], k: int) -> tuple[int, ...] | None:
    """Return a k-clique using recursive bitset intersections, or None."""
    n = len(rows)

    def visit(chosen: tuple[int, ...], candidates: int) -> tuple[int, ...] | None:
        if len(chosen) == k:
            return chosen
        if candidates.bit_count() < k - len(chosen):
            return None
        while candidates:
            bit = candidates & -candidates
            candidates ^= bit
            v = bit.bit_length() - 1
            result = visit(chosen + (v,), candidates & rows[v])
            if result is not None:
                return result
        return None

    return visit((), (1 << n) - 1)


def find_monochromatic_k5(graph: Graph) -> dict[str, list[int]] | None:
    red = _find_clique(graph.adjacency, K)
    if red is not None:
        return {"color": "red", "vertices": list(red)}
    full = (1 << graph.n) - 1
    complement = tuple((~row) & full & ~(1 << i)
                       for i, row in enumerate(graph.adjacency))
    blue = _find_clique(complement, K)
    if blue is not None:
        return {"color": "blue", "vertices": list(blue)}
    return None


def verify_graph(graph: Graph) -> dict[str, Any]:
    started = perf_counter()
    clique = find_monochromatic_k5(graph)
    elapsed = perf_counter() - started
    return {
        "valid": clique is None,
        "vertices": graph.n,
        "edges": graph.edge_count,
        "monochromatic_k5": clique,
        "verification_seconds": elapsed,
        "graph_sha256": graph.digest(),
        "method": "exact-bitset-clique-search",
    }
