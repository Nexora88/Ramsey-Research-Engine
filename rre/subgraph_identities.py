"""Exact neighbourhood/complement-neighbourhood subgraph-count identity.

Implements the excess identity used by Angeltveit--McKay (2026), Eq. (1):
sum_v (e(F_v^-) - e(F_v^+) - d(v)(n-2d(v))/2) = 0.
All arithmetic is rational and exact.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations

from rre.graph import Graph


def induced_edge_count(graph: Graph, vertices: tuple[int, ...] | list[int]) -> int:
    chosen = set(vertices)
    if any(type(v) is not int or not 0 <= v < graph.n for v in chosen):
        raise ValueError("vertex outside graph")
    return sum(
        1
        for u in chosen
        for v in chosen
        if u < v and graph.adjacency[u] & (1 << v)
    )


def neighbourhoods(graph: Graph, vertex: int) -> tuple[tuple[int, ...], tuple[int, ...]]:
    if type(vertex) is not int or not 0 <= vertex < graph.n:
        raise ValueError("vertex outside graph")
    row = graph.adjacency[vertex]
    plus = tuple(v for v in range(graph.n) if row & (1 << v))
    minus = tuple(v for v in range(graph.n) if v != vertex and not (row & (1 << v)))
    return plus, minus


def excess_identity(graph: Graph) -> dict[str, object]:
    """Return every exact summand and the total; total must equal Fraction(0)."""
    n = graph.n
    terms: list[dict[str, object]] = []
    total = Fraction(0)
    for vertex in range(n):
        plus, minus = neighbourhoods(graph, vertex)
        degree = len(plus)
        e_plus = induced_edge_count(graph, plus)
        e_minus = induced_edge_count(graph, minus)
        term = Fraction(e_minus - e_plus, 1) - Fraction(degree * (n - 2 * degree), 2)
        total += term
        terms.append({
            "vertex": vertex,
            "degree": degree,
            "neighbourhood_edges": e_plus,
            "dual_neighbourhood_edges": e_minus,
            "exact_term": str(term),
        })
    return {
        "schema": "rre.angeltveit-mckay-excess-identity",
        "schema_version": 1,
        "source": "Angeltveit-McKay, R(5,5)<=46, JGT 2026, Eq. (1), DOI 10.1002/jgt.70029",
        "vertices": n,
        "terms": terms,
        "exact_total": str(total),
        "verified": total == 0,
    }


def enumerate_graphs(n: int):
    """Yield every labelled simple graph on n vertices (small n only)."""
    if type(n) is not int or not 0 <= n <= 8:
        raise ValueError("exhaustive enumeration is restricted to 0 <= n <= 8")
    edges = list(combinations(range(n), 2))
    for mask in range(1 << len(edges)):
        yield Graph.from_edges(n, (edge for i, edge in enumerate(edges) if mask & (1 << i)))
