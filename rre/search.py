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


def canonicalize_coloring(
    vertices: int, colors: tuple[int, ...]
) -> tuple[int, ...]:
    """Map a complete coloring to a representative under color swap and S_(n-1).

    Vertex 0 is fixed. We choose the globally swapped color orientation in
    which RED is at least as frequent on the edges incident to vertex 0, then
    permute vertices 1..n-1 so those RED edges precede BLUE edges.
    """
    pairs = list(combinations(range(vertices), 2))
    if len(colors) != len(pairs) or any(
        type(color) is not int or color not in (RED, BLUE) for color in colors
    ):
        raise ValueError("colors must assign RED or BLUE to every edge")
    edge_colors = {edge: color for edge, color in zip(pairs, colors, strict=True)}
    root_edges = [(0, vertex) for vertex in range(1, vertices)]
    red_count = sum(edge_colors[edge] == RED for edge in root_edges)
    blue_count = len(root_edges) - red_count
    swap = red_count < blue_count
    if swap:
        edge_colors = {edge: 1 - color for edge, color in edge_colors.items()}
    permutation = [0] + sorted(
        range(1, vertices),
        key=lambda vertex: edge_colors[(0, vertex)],
    )
    return tuple(
        (1 - edge_colors[tuple(sorted((permutation[u], permutation[v])))] if swap
         else edge_colors[tuple(sorted((permutation[u], permutation[v])))])
        for u, v in pairs
    )


def _validate_prefix(
    vertices: int, prefix: tuple[int, ...], symmetry_breaking: bool
) -> None:
    pairs = list(combinations(range(vertices), 2))
    if len(prefix) > len(pairs):
        raise ValueError("prefix is longer than the complete edge list")
    if any(type(color) is not int or color not in (RED, BLUE) for color in prefix):
        raise ValueError("prefix colors must contain only RED or BLUE")
    if not symmetry_breaking or not prefix:
        return
    root_length = max(0, vertices - 1)
    if prefix[0] != RED:
        raise ValueError("symmetry-reduced prefixes must start with a red edge")
    root_prefix = prefix[:root_length]
    if BLUE in root_prefix and RED in root_prefix[root_prefix.index(BLUE) + 1:]:
        raise ValueError("root-row prefix must place all red edges before blue edges")
    if len(prefix) >= root_length:
        required_red = (root_length + 1) // 2
        if root_prefix.count(RED) < required_red:
            raise ValueError("root-row prefix violates the red-majority symmetry break")


def search_r55_candidate(
    vertices: int,
    *,
    node_limit: int | None = None,
    symmetry_breaking: bool = True,
    _prefix_colors: tuple[int, ...] = (),
) -> SearchResult:
    """Find a K5-free two-coloring of K_n by deterministic exact DFS.

    The graph stores red edges; its complement stores blue edges. With
    symmetry_breaking enabled, color swap makes red a majority at vertex 0,
    and a permutation of vertices 1..n-1 sorts its red neighbors first.
    This is a sound orbit representative rule, not full graph-isomorphism
    canonicalization.
    """
    if type(vertices) is not int or vertices < 0:
        raise ValueError("vertices must be a non-negative integer")
    if node_limit is not None and (type(node_limit) is not int or node_limit < 1):
        raise ValueError("node_limit must be a positive integer or None")
    if type(symmetry_breaking) is not bool:
        raise TypeError("symmetry_breaking must be a bool")
    if not isinstance(_prefix_colors, tuple):
        raise TypeError("prefix colors must be a tuple")
    _validate_prefix(vertices, _prefix_colors, symmetry_breaking)

    pairs = list(combinations(range(vertices), 2))
    root_length = max(0, vertices - 1)
    required_red = (root_length + 1) // 2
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
        if symmetry_breaking and index < root_length:
            red_count = red_rows[0].bit_count()
            blue_count = blue_rows[0].bit_count()
            remaining_after = root_length - index - 1
            if index == 0:
                colors = (RED,)
            elif blue_count:
                colors = (BLUE,)
            elif red_count + remaining_after < required_red:
                colors = (RED,)
            elif red_count >= required_red:
                colors = (RED, BLUE)
            else:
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

    if node_limit is not None and len(_prefix_colors) > node_limit:
        return SearchResult("budget_exhausted", None, 0, 0, symmetry_breaking)

    prefix_valid = True
    for index, color in enumerate(_prefix_colors):
        u, v = pairs[index]
        rows = red_rows if color == RED else blue_rows
        rows[u] |= 1 << v
        rows[v] |= 1 << u
        if color == RED:
            red_edges.append((u, v))
        decisions += 1
        if _completes_monochromatic_k5(rows, u, v):
            pruned += 1
            prefix_valid = False
            break

    found = visit(len(_prefix_colors)) if prefix_valid else False
    status = "found" if found else ("budget_exhausted" if budget_hit else "exhausted")
    return SearchResult(status, solution, decisions, pruned, symmetry_breaking)
