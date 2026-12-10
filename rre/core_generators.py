"""Structured K20--K24 core generation from vertex-transitive circulant graphs."""
from __future__ import annotations

from collections.abc import Iterator
from itertools import combinations

from .canonical import canonicalize_graphs
from .graph import Graph
from .verify import find_monochromatic_k5


def circulant_graph(order: int, red_distances: tuple[int, ...]) -> Graph:
    """Build a simple undirected circulant graph on Z_order.

    A distance d denotes both cyclic directions; for even order, order/2 is
    included only once. Vertex translations act transitively on every result.
    """
    if type(order) is not int or order < 5:
        raise ValueError("order must be an integer >= 5")
    maximum = order // 2
    distances = tuple(sorted(set(red_distances)))
    if any(type(distance) is not int or not 1 <= distance <= maximum
           for distance in distances):
        raise ValueError("red distances must lie in 1..floor(order/2)")
    selected = set(distances)
    edges = (
        (u, v)
        for u, v in combinations(range(order), 2)
        if min(v - u, order - (v - u)) in selected
    )
    return Graph.from_edges(order, edges)


def iter_circulant_graphs(order: int) -> Iterator[Graph]:
    """Enumerate every undirected circulant red-edge distance set."""
    if type(order) is not int or order < 5:
        raise ValueError("order must be an integer >= 5")
    distances = tuple(range(1, order // 2 + 1))
    for mask in range(1 << len(distances)):
        selected = tuple(
            distance for index, distance in enumerate(distances)
            if mask & (1 << index)
        )
        yield circulant_graph(order, selected)


def generate_circulant_cores(
    order: int,
    *,
    max_candidates: int | None = None,
    max_cores: int | None = None,
    canonical_deduplicate: bool = True,
    labelg: str = "labelg",
) -> Iterator[Graph]:
    """Yield K5-free circulant cores, optionally quotienting relabeling/colour swap.

    This is a structured candidate family, not a complete census of all
    K5-free graphs or all vertex-transitive graphs of the given order.
    """
    if max_candidates is not None and (
        type(max_candidates) is not int or max_candidates < 1
    ):
        raise ValueError("max_candidates must be positive or None")
    if max_cores is not None and (type(max_cores) is not int or max_cores < 1):
        raise ValueError("max_cores must be positive or None")

    seen: set[str] = set()
    scanned = 0
    accepted = 0
    for graph in iter_circulant_graphs(order):
        if max_candidates is not None and scanned >= max_candidates:
            break
        scanned += 1
        if find_monochromatic_k5(graph) is not None:
            continue
        if canonical_deduplicate:
            record = canonicalize_graphs(
                [graph], executable=labelg, colour_policy="swap"
            )[0]
            if record.canonical_sha256 in seen:
                continue
            seen.add(record.canonical_sha256)
        accepted += 1
        yield graph
        if max_cores is not None and accepted >= max_cores:
            break


def circulant_candidate_count(order: int) -> int:
    """Number of distinct cyclic distance sets considered for this order."""
    if type(order) is not int or order < 5:
        raise ValueError("order must be an integer >= 5")
    return 1 << (order // 2)
