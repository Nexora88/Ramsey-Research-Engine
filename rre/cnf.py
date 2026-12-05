"""Deterministic SAT encoding for the two-color Ramsey property R(5,5)."""
from __future__ import annotations

import hashlib
import math
from collections.abc import Iterator
from itertools import combinations
from pathlib import Path


def _validate_vertices(vertices: int) -> None:
    if type(vertices) is not int or vertices < 0:
        raise ValueError("vertices must be a non-negative integer")


def variable_for_edge(vertices: int, u: int, v: int) -> int:
    """Return the 1-based DIMACS variable for edge (u, v), in lexicographic order."""
    _validate_vertices(vertices)
    if type(u) is not int or type(v) is not int:
        raise ValueError("edge endpoints must be integers")
    if not (0 <= u < v < vertices):
        raise ValueError("edge must satisfy 0 <= u < v < vertices")
    return u * (2 * vertices - u - 1) // 2 + (v - u)


def iter_ramsey_55_clauses(vertices: int) -> Iterator[tuple[int, ...]]:
    """Yield clauses forbidding red and blue K5 in lexicographic vertex-set order.

    A positive variable means the corresponding edge is red; a negative
    variable means it is blue. For each 5-set, the red-K5 clause is emitted
    first, followed by the blue-K5 clause.
    """
    _validate_vertices(vertices)
    for subset in combinations(range(vertices), 5):
        variables = tuple(variable_for_edge(vertices, u, v)
                          for u, v in combinations(subset, 2))
        yield tuple(-variable for variable in variables)
        yield variables


def ramsey_55_clause_count(vertices: int) -> int:
    _validate_vertices(vertices)
    return 2 * math.comb(vertices, 5) if vertices >= 5 else 0


def export_ramsey_55_dimacs(vertices: int, path: str | Path) -> dict[str, int | str]:
    """Stream a deterministic DIMACS CNF file and return integrity metadata."""
    _validate_vertices(vertices)
    destination = Path(path)
    variables = math.comb(vertices, 2)
    clauses = ramsey_55_clause_count(vertices)
    digest = hashlib.sha256()
    with destination.open("w", encoding="ascii", newline="\n") as output:
        header = f"p cnf {variables} {clauses}\n"
        output.write(header)
        digest.update(header.encode("ascii"))
        for clause in iter_ramsey_55_clauses(vertices):
            line = " ".join(map(str, clause)) + " 0\n"
            output.write(line)
            digest.update(line.encode("ascii"))
    return {
        "vertices": vertices,
        "variables": variables,
        "clauses": clauses,
        "dimacs_sha256": digest.hexdigest(),
    }
