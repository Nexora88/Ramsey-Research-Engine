"""Exact structured SAT encodings for three-block and partially relaxed models.

Within each block, cyclic-distance orbits are shared. Cross-block edges are
independent by default, so this is a conservative symmetry reduction: it does
not impose a cyclic relation between distinct blocks. The generated CNF still
contains every five-set constraint.
"""
from __future__ import annotations

from itertools import combinations
from typing import Any


def three_block_variable_map(block_sizes: tuple[int, int, int]) -> tuple[dict[tuple[int, int], int], dict[str, Any]]:
    if len(block_sizes) != 3 or any(type(size) is not int or size < 3 for size in block_sizes):
        raise ValueError("three block sizes must be integers >= 3")
    offsets = [0, block_sizes[0], block_sizes[0] + block_sizes[1]]
    n = sum(block_sizes)
    edge_to_var: dict[tuple[int, int], int] = {}
    orbit_keys: dict[tuple[int, int, int], int] = {}
    next_var = 1
    for u in range(n):
        for v in range(u + 1, n):
            bu = max(i for i, start in enumerate(offsets) if start <= u)
            bv = max(i for i, start in enumerate(offsets) if start <= v)
            if bu == bv:
                size = block_sizes[bu]
                iu, iv = u - offsets[bu], v - offsets[bv]
                distance = min((iv - iu) % size, (iu - iv) % size)
                key = (bu, bu, distance)
            else:
                key = (bu, bv, u * n + v)
            if key not in orbit_keys:
                orbit_keys[key] = next_var
                next_var += 1
            edge_to_var[(u, v)] = orbit_keys[key]
    return edge_to_var, {
        "schema": "rre.three-block-cyclic-intra-block-model",
        "schema_version": 1,
        "block_sizes": list(block_sizes),
        "vertices": n,
        "edge_variables": len(orbit_keys),
        "cross_block_edges_independent": True,
        "within_block_cyclic_distance_orbits": True,
        "scope": "three specified blocks with cyclic symmetry only inside each block",
    }


def build_three_block_k5_cnf(block_sizes: tuple[int, int, int]) -> tuple[list[list[int]], dict[str, Any]]:
    edge_vars, metadata = three_block_variable_map(block_sizes)
    n = sum(block_sizes)
    clauses: list[list[int]] = []
    for group in combinations(range(n), 5):
        variables = [edge_vars[edge] for edge in combinations(group, 2)]
        clauses.append(list(dict.fromkeys(-v for v in variables)))
        clauses.append(list(dict.fromkeys(variables)))
    metadata = {**metadata, "five_sets": n * (n - 1) * (n - 2) * (n - 3) * (n - 4) // 120,
                "clauses": len(clauses), "exact_all_five_set_constraints": True}
    return clauses, metadata


def partially_relaxed_two_block_variable_map(
    m: int, relaxed_edges: set[tuple[int, int]],
) -> tuple[dict[tuple[int, int], int], dict[str, Any]]:
    """Start from the 2m two-block orbit map and split selected edges into free vars."""
    from rre.two_block_circulant import two_block_orbit_variable

    if type(m) is not int or m < 3:
        raise ValueError("m must be an integer >= 3")
    n = 2 * m
    normalized = set()
    for edge in relaxed_edges:
        if len(edge) != 2:
            raise ValueError("relaxed edges must be endpoint pairs")
        u, v = sorted(edge)
        if u == v or not (0 <= u < n and 0 <= v < n):
            raise ValueError("relaxed edge outside graph")
        normalized.add((u, v))
    orbit_count = m + m // 2
    edge_vars: dict[tuple[int, int], int] = {}
    relaxed_ids: dict[tuple[int, int], int] = {}
    for u in range(n):
        for v in range(u + 1, n):
            edge = (u, v)
            if edge in normalized:
                if edge not in relaxed_ids:
                    relaxed_ids[edge] = orbit_count + len(relaxed_ids) + 1
                edge_vars[edge] = relaxed_ids[edge]
            else:
                edge_vars[edge] = two_block_orbit_variable(m, u, v)
    return edge_vars, {
        "schema": "rre.partially-relaxed-two-block-circulant",
        "schema_version": 1,
        "block_size": m,
        "vertices": n,
        "base_orbit_variables": orbit_count,
        "relaxed_edges": [list(edge) for edge in sorted(normalized)],
        "total_variables": orbit_count + len(relaxed_ids),
        "scope": "two-block cyclic family with only explicitly selected edges released",
    }
