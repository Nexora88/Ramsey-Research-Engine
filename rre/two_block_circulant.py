"""Exact SAT encoding for a two-block circulant two-colouring.

Vertices are A_0..A_(m-1), B_0..B_(m-1).  Edges inside either block
share a cyclic-distance colour variable; cross-block edges share a variable
indexed by their directed offset.  The resulting family has m + floor(m/2)
Boolean variables and is invariant under simultaneous cyclic rotation.
"""
from __future__ import annotations

from collections.abc import Mapping
from itertools import combinations
from typing import Any

from .graph import Graph


def _validate_m(m: int) -> None:
    if type(m) is not int or m < 3:
        raise ValueError("block size m must be an integer >= 3")


def two_block_orbit_variable(m: int, u: int, v: int) -> int:
    """Return the 1-based colour-variable ID for an unordered edge."""
    _validate_m(m)
    order = 2 * m
    if type(u) is not int or type(v) is not int or not (
        0 <= u < order and 0 <= v < order and u != v
    ):
        raise ValueError("edge endpoints must be distinct vertices in [0, 2m)")
    if u > v:
        u, v = v, u
    block_u, index_u = divmod(u, m)
    block_v, index_v = divmod(v, m)
    if block_u == block_v:
        forward = (index_v - index_u) % m
        backward = (index_u - index_v) % m
        return min(forward, backward)
    if block_u == 0:
        offset = (index_v - index_u) % m
    else:
        offset = (index_u - index_v) % m
    return m // 2 + 1 + offset


def two_block_circulant_graph(
    m: int, assignment: Mapping[int, bool],
) -> Graph:
    """Decode a complete orbit-variable assignment into a red-edge graph."""
    _validate_m(m)
    variable_count = m + m // 2
    if set(assignment) != set(range(1, variable_count + 1)):
        raise ValueError("assignment must define every orbit variable exactly once")
    if any(type(value) is not bool for value in assignment.values()):
        raise TypeError("assignment values must be bool")
    red_edges = [
        (u, v)
        for u in range(2 * m)
        for v in range(u + 1, 2 * m)
        if assignment[two_block_orbit_variable(m, u, v)]
    ]
    return Graph.from_edges(2 * m, red_edges)


def _rotate_group(group: tuple[int, ...], m: int, shift: int) -> tuple[int, ...]:
    return tuple(sorted(
        (vertex // m) * m + ((vertex % m + shift) % m)
        for vertex in group
    ))


def canonical_rotation_orbit(group: tuple[int, ...], m: int) -> tuple[int, ...]:
    """Canonical representative under simultaneous rotation of both blocks."""
    _validate_m(m)
    return min(_rotate_group(group, m, shift) for shift in range(m))


def build_two_block_circulant_cnf(
    m: int = 22, *, color_swap_breaking: bool = True,
) -> tuple[list[list[int]], dict[str, Any]]:
    """Build an exact CNF for all zero-monochromatic-K5 colourings in this family.

    A positive variable means red.  Each five-set orbit contributes one clause
    forbidding an all-red K5 and one forbidding an all-blue K5.  Simultaneous
    cyclic rotations preserve every edge orbit, so one representative per
    five-set orbit is sufficient.  Colour-swap symmetry may be broken by fixing
    the first within-block distance variable to blue.
    """
    _validate_m(m)
    if type(color_swap_breaking) is not bool:
        raise TypeError("color_swap_breaking must be bool")

    clauses: list[list[int]] = []
    seen: set[tuple[int, ...]] = set()
    for group in combinations(range(2 * m), 5):
        canonical = canonical_rotation_orbit(group, m)
        if canonical in seen:
            continue
        seen.add(canonical)
        variables = [
            two_block_orbit_variable(m, u, v)
            for u, v in combinations(canonical, 2)
        ]
        # All-red is forbidden by requiring at least one blue edge.
        clauses.append(list(dict.fromkeys(-variable for variable in variables)))
        # All-blue is forbidden by requiring at least one red edge.
        clauses.append(list(dict.fromkeys(variables)))

    if color_swap_breaking:
        # Global colour complementation pairs solutions; fixing x_1=false
        # retains at least one representative of every complementary pair.
        clauses.append([-1])

    metadata: dict[str, Any] = {
        "schema": "rre.two-block-circulant-k5-cnf",
        "schema_version": 1,
        "block_size": m,
        "vertices": 2 * m,
        "orbit_variables": m + m // 2,
        "within_block_distance_variables": m // 2,
        "cross_block_offset_variables": m,
        "five_set_rotation_orbits": len(seen),
        "clauses": len(clauses),
        "color_swap_breaking": color_swap_breaking,
        "rotation_symmetry": "simultaneous cyclic shift of both blocks",
        "scope": "the specified two-block circulant family only",
    }
    return clauses, metadata
