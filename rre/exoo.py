"""Source-faithful K43 seed colourings from Ge et al. (2022).

These are deliberately near-witnesses, not valid Ramsey witnesses. The
reported monochromatic-K5 multiplicities are regression targets.
"""
from __future__ import annotations

from .graph import Graph

EXOO_RED_LENGTHS = frozenset({1, 2, 7, 10, 12, 13, 14, 16, 18, 20, 21})
EXOO_K43_RECOLOURED_EDGES = (
    (4, 5), (5, 6), (6, 7), (7, 8),
    (13, 14), (14, 15), (15, 16), (16, 17),
    (23, 24), (24, 25), (30, 31), (33, 34),
    (39, 40), (40, 41), (41, 42), (11, 32),
)
EXOO_K43_EXTRA_RECOLOUR = (21, 22)


def exoo_cyclic_k43() -> Graph:
    """Return Exoo's original cyclic(43) red graph."""
    edges = {
        (min(u, (u + distance) % 43), max(u, (u + distance) % 43))
        for distance in EXOO_RED_LENGTHS
        for u in range(43)
    }
    return Graph.from_edges(43, edges)


def exoo_k43_seed_family() -> tuple[tuple[str, Graph], ...]:
    """Return the two explicit K43 near-witness variations from Ge et al.

    The first variation has 4 red and 9 blue monochromatic K5s. The second
    has 1 red and 8 blue monochromatic K5s. The original cyclic graph is a
    baseline. None is a valid K43 Ramsey witness.
    """
    base = exoo_cyclic_k43()
    base_edges = {tuple(edge) for edge in base.edges()}
    first_edges = base_edges.difference(EXOO_K43_RECOLOURED_EDGES)
    second_edges = first_edges.difference({EXOO_K43_EXTRA_RECOLOUR})
    return (
        ("exoo-cyclic-43", base),
        ("exoo-same-flips-no-deletion", Graph.from_edges(43, first_edges)),
        ("exoo-same-flips-plus-21-22", Graph.from_edges(43, second_edges)),
    )
