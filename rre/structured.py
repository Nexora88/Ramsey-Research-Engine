"""Deterministic generators for restricted Ramsey-colouring candidate families.

These generators are heuristic search spaces only. Failure to find a witness
never rules out unrestricted colourings.
"""
from __future__ import annotations

import random
from collections.abc import Iterable

from .graph import Graph


def circulant_graph(vertices: int, distances: Iterable[int]) -> Graph:
    """Return a circulant red graph from inverse-closed cyclic distances."""
    if type(vertices) is not int or vertices < 3:
        raise ValueError("vertices must be an integer >= 3")
    chosen = set(distances)
    maximum = vertices // 2
    if any(type(d) is not int or d < 1 or d > maximum for d in chosen):
        raise ValueError("distances must be integers in 1..floor(vertices/2)")
    edges: set[tuple[int, int]] = set()
    for v in range(vertices):
        for d in chosen:
            u = (v + d) % vertices
            if u != v:
                edges.add((min(u, v), max(u, v)))
    return Graph.from_edges(vertices, sorted(edges))


def sample_circulant_graphs(
    vertices: int, *, trials: int, seed: int
) -> Iterable[tuple[tuple[int, ...], Graph]]:
    """Yield reproducible random circulants; odd-order degrees are necessarily even."""
    if type(trials) is not int or trials < 1:
        raise ValueError("trials must be a positive integer")
    rng = random.Random(seed)
    distances = list(range(1, vertices // 2 + 1))
    for _ in range(trials):
        selected = tuple(d for d in distances if rng.getrandbits(1))
        yield selected, circulant_graph(vertices, selected)


def random_regular_graph(
    vertices: int, degree: int, *, seed: int
) -> Graph:
    """Generate one seeded d-regular graph using NetworkX's configuration sampler."""
    if type(vertices) is not int or vertices < 1:
        raise ValueError("vertices must be a positive integer")
    if type(degree) is not int or not 0 <= degree < vertices:
        raise ValueError("degree must satisfy 0 <= degree < vertices")
    if (vertices * degree) % 2:
        raise ValueError("a d-regular graph requires vertices * degree to be even")
    try:
        import networkx as nx
    except ImportError as exc:  # pragma: no cover - exercised in minimal installs
        raise RuntimeError("install the 'research' extra to generate regular graphs") from exc
    graph = nx.random_regular_graph(degree, vertices, seed=seed)
    return Graph.from_edges(vertices, graph.edges())


def bicirculant_22_22(
    *,
    left_distances: Iterable[int] = (),
    right_distances: Iterable[int] = (),
    cross_offsets: Iterable[int] = (),
) -> Graph:
    """Build a 44-vertex 22+22 bi-circulant red graph.

    Each within-part block is circulant on Z_22. Cross edges join A_i to
    B_(i+s mod 22) for each selected offset s.
    """
    size = 22
    left = set(left_distances)
    right = set(right_distances)
    cross = set(cross_offsets)
    for values, maximum, name in (
        (left, 11, "left_distances"),
        (right, 11, "right_distances"),
    ):
        if any(type(d) is not int or d < 1 or d > maximum for d in values):
            raise ValueError(f"{name} must contain integers in 1..11")
    if any(type(s) is not int or not 0 <= s < size for s in cross):
        raise ValueError("cross_offsets must contain integers in 0..21")

    edges: set[tuple[int, int]] = set()
    for start, distances in ((0, left), (size, right)):
        for i in range(size):
            for d in distances:
                j = (i + d) % size
                if i != j:
                    edges.add((start + min(i, j), start + max(i, j)))
    for i in range(size):
        for offset in cross:
            u, v = i, size + ((i + offset) % size)
            edges.add((u, v))
    return Graph.from_edges(2 * size, sorted(edges))


def sample_bicirculant_22_22(*, trials: int, seed: int) -> Iterable[Graph]:
    """Yield reproducible 44-vertex bi-circulants from random block parameters."""
    if type(trials) is not int or trials < 1:
        raise ValueError("trials must be a positive integer")
    rng = random.Random(seed)
    for _ in range(trials):
        left = [d for d in range(1, 12) if rng.getrandbits(1)]
        right = [d for d in range(1, 12) if rng.getrandbits(1)]
        cross = [s for s in range(22) if rng.getrandbits(1)]
        yield bicirculant_22_22(
            left_distances=left, right_distances=right, cross_offsets=cross
        )
