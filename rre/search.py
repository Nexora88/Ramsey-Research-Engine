"""Deterministic exact backtracking for two-color Ramsey graph candidates."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from .graph import Graph

Color = int
RED: Color = 0
BLUE: Color = 1


@dataclass(frozen=True, slots=True)
class SearchResult:
    """Outcome of one exact search run; budget exhaustion is inconclusive."""
    status: str
    graph: Graph | None
    decision_nodes: int
    pruned_branches: int
    symmetry_breaking: bool


def _has_triangle(candidates: int, rows: list[int]) -> bool:
    """Return whether the induced graph on candidates contains a triangle."""
    remaining = candidates
    while remaining:
        bit = remaining & -remaining
        remaining ^= bit
        vertex = bit.bit_length() - 1
        neighbors = rows[vertex] & candidates
        scan = neighbors
        while scan:
            neighbor_bit = scan & -scan
            scan ^= neighbor_bit
            neighbor = neighbor_bit.bit_length() - 1
            if rows[neighbor] & neighbors:
                return True
    return False


def _completes_monochromatic_k5(rows: list[int], u: int, v: int) -> bool:
    """Check K5s completed by the current lexicographic edge (u, v)."""
    if u < 3:
        return False
    common = rows[u] & rows[v] & ((1 << u) - 1)
    return _has_triangle(common, rows)


def search_r55_candidate(
    vertices: int,
    *,
    node_limit: int | None = None,
    symmetry_breaking: bool = True,
) -> SearchResult:
    """Find a K5-free two-coloring of K_n by deterministic exact DFS.

    The graph stores red edges; its complement stores blue edges. Fixing
    edge (0, 1) red is a sound color-swap symmetry break. No stronger
    graph-isomorphism pruning is performed.
    """
    if type(vertices) is not int or vertices < 0:
        raise ValueError("vertices must be a non-negative integer")
    if node_limit is not None and (type(node_limit) is not int or node_limit < 1):
        raise ValueError("node_limit must be a positive integer or None")
    if type(symmetry_breaking) is not bool:
        raise TypeError("symmetry_breaking must be a bool")

    pairs = list(combinations(range(vertices), 2))
    red_rows = [0] * vertices
    blue_rows = [0] * vertices
    red_edges: list[tuple[int, int]] = []
    decisions = 0
    pruned = 0
    budget_hit = False
    solution: Graph | None = None

    def visit(index: int) -> bool:
        nonlocal decisions, pruned, budget_hit, solution
        if index == len(pairs):
            solution = Graph.from_edges(vertices, red_edges)
            return True

        u, v = pairs[index]
        colors = (RED, BLUE)
        if symmetry_breaking and index == 0:
            colors = (RED,)

        for color in colors:
            if node_limit is not None and decisions >= node_limit:
                budget_hit = True
                return False
            decisions += 1
            rows = red_rows if color == RED else blue_rows
            rows[u] |= 1 << v
            rows[v] |= 1 << u
            if color == RED:
                red_edges.append((u, v))

            if _completes_monochromatic_k5(rows, u, v):
                pruned += 1
                found = False
            else:
                found = visit(index + 1)

            if color == RED:
                red_edges.pop()
            rows[u] &= ~(1 << v)
            rows[v] &= ~(1 << u)

            if found:
                return True
            if budget_hit:
                return False
        return False

    found = visit(0)
    status = "found" if found else ("budget_exhausted" if budget_hit else "exhausted")
    return SearchResult(status, solution, decisions, pruned, symmetry_breaking)
