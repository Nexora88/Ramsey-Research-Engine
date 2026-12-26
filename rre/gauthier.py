"""Exact finite Gauthier-style splitting and abstraction coverage primitives.

This module implements the combinatorial objects described in Gauthier,
"A Strategy for Lowering the Upper Bound of R(5,5)" (AITP 2025):
a K43 splitting vertex, its R(4,5) and R(5,4) neighbourhoods, transverse
edge variables, and abstraction cubes over one fixed gluing instance.

It deliberately does not claim that the enormous families of neighbourhood
graphs have been exhaustively generated. Completeness is always relative to
an explicitly supplied pair and its transverse-edge assignment space.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Literal

from .graph import Graph


@dataclass(frozen=True, slots=True)
class TransverseCNF:
    """CNF for all monochromatic K5 constraints crossing a fixed split."""

    blue_side_sha256: str
    red_side_sha256: str
    blue_side_order: int
    red_side_order: int
    variables: tuple[tuple[int, int], ...]
    clauses: tuple[tuple[int, ...], ...]

    @property
    def variable_count(self) -> int:
        return len(self.variables)

    @property
    def clause_count(self) -> int:
        return len(self.clauses)

    def dimacs(self) -> bytes:
        lines = [
            "c RRE Gauthier-style fixed-pair transverse gluing",
            "c true=red; false=blue",
            f"c blue_side_sha256 {self.blue_side_sha256}",
            f"c red_side_sha256 {self.red_side_sha256}",
        ]
        lines.extend(
            f"c var {i} transverse_edge {u} {v}"
            for i, (u, v) in enumerate(self.variables, 1)
        )
        lines.append(f"p cnf {self.variable_count} {self.clause_count}")
        lines.extend(" ".join(map(str, clause)) + " 0" for clause in self.clauses)
        return ("\n".join(lines) + "\n").encode("ascii")


@dataclass(frozen=True, slots=True)
class AbstractionCube:
    """A partial assignment: only fixed variables constrain the subproblem."""

    fixed: tuple[tuple[int, bool], ...]

    @property
    def covered_assignments(self) -> int:
        return 1 << (self.total_variables - len(self.fixed))

    total_variables: int = 0

    def blocking_clause(self) -> tuple[int, ...]:
        """Clause excluding exactly this cube from a later cover search."""
        return tuple(-v if value else v for v, value in self.fixed)


def admissible_primary_blue_degrees(order: int = 43) -> tuple[int, ...]:
    """Return the WLOG split degrees for a hypothetical R(5,5,43) colouring.

    For odd order at least one vertex has even blue-degree. Swap colours so
    blue-degree is no larger than red-degree, then use R(4,5)=25 to bound both
    degrees below 25. For order 43 this leaves exactly 18 and 20.
    """
    if type(order) is not int or order < 2:
        raise ValueError("order must be an integer >= 2")
    result = []
    for degree in range(order):
        red_degree = order - 1 - degree
        if degree % 2 == 0 and degree <= red_degree and degree < 25 and red_degree < 25:
            result.append(degree)
    return tuple(result)


def _has_monochromatic_clique(graph: Graph, size: int, *, blue: bool) -> bool:
    for vertices in itertools.combinations(range(graph.n), size):
        if all(
            bool(graph.adjacency[u] & (1 << v)) != blue
            for u, v in itertools.combinations(vertices, 2)
        ):
            return True
    return False


def is_ramsey_type_graph(graph: Graph, red_clique: int, blue_clique: int) -> bool:
    """Return whether a two-colouring avoids red K_s and blue K_t.

    Stored graph edges are red; absent edges are blue. This exact predicate
    is used for the secondary R(s,t) neighbourhood split.
    """
    if type(red_clique) is not int or type(blue_clique) is not int:
        raise TypeError("clique thresholds must be integers")
    if red_clique < 1 or blue_clique < 1:
        raise ValueError("clique thresholds must be positive")
    return not (
        _has_monochromatic_clique(graph, red_clique, blue=False)
        or _has_monochromatic_clique(graph, blue_clique, blue=True)
    )


def validate_split_sides(blue_neighborhood: Graph, red_neighborhood: Graph) -> None:
    """Validate the necessary R(4,5) and R(5,4) side constraints exactly."""
    if _has_monochromatic_clique(blue_neighborhood, 5, blue=False):
        raise ValueError("blue-neighbour side contains a red K5")
    if _has_monochromatic_clique(blue_neighborhood, 4, blue=True):
        raise ValueError("blue-neighbour side contains a blue K4")
    if _has_monochromatic_clique(red_neighborhood, 4, blue=False):
        raise ValueError("red-neighbour side contains a red K4")
    if _has_monochromatic_clique(red_neighborhood, 5, blue=True):
        raise ValueError("red-neighbour side contains a blue K5")


def build_transverse_gluing_cnf(
    blue_neighborhood: Graph,
    red_neighborhood: Graph,
) -> TransverseCNF:
    """Encode every cross-side colouring that could complete a K43 R(5,5) graph.

    Vertices in the blue-neighbour side are adjacent in blue to the splitting
    vertex; vertices in the red-neighbour side are adjacent in red. All
    within-side colours are fixed. Each cross edge is a Boolean variable,
    true=red. Every monochromatic K5 in the union yields its exact blocking
    clause. The splitting vertex itself cannot belong to a monochromatic K5
    because each side has already passed its corresponding R(4,5)/R(5,4)
    condition.
    """
    validate_split_sides(blue_neighborhood, red_neighborhood)
    left_n = blue_neighborhood.n
    right_n = red_neighborhood.n
    variables = tuple(
        (u, left_n + v)
        for u in range(left_n)
        for v in range(right_n)
    )
    variable_ids = {edge: i + 1 for i, edge in enumerate(variables)}
    clauses: set[tuple[int, ...]] = set()

    def fixed_red(u: int, v: int) -> bool:
        if u < left_n and v < left_n:
            return bool(blue_neighborhood.adjacency[u] & (1 << v))
        if u >= left_n and v >= left_n:
            x, y = u - left_n, v - left_n
            return bool(red_neighborhood.adjacency[x] & (1 << y))
        return False

    for vertices in itertools.combinations(range(left_n + right_n), 5):
        cross_literals = []
        red_possible = True
        blue_possible = True
        for u, v in itertools.combinations(vertices, 2):
            if (u < left_n) != (v < left_n):
                literal = variable_ids[(u, v)] if u < left_n else variable_ids[(v, u)]
                cross_literals.append(literal)
            elif fixed_red(u, v):
                blue_possible = False
            else:
                red_possible = False
        if red_possible:
            clauses.add(tuple(sorted(-literal for literal in cross_literals)))
        if blue_possible:
            clauses.add(tuple(sorted(cross_literals)))

    return TransverseCNF(
        blue_side_sha256=blue_neighborhood.digest(),
        red_side_sha256=red_neighborhood.digest(),
        blue_side_order=left_n,
        red_side_order=right_n,
        variables=variables,
        clauses=tuple(sorted(clauses, key=lambda clause: (len(clause), clause))),
    )


def make_abstraction_cube(
    assignment: Iterable[bool],
    retained_variables: Iterable[int],
) -> AbstractionCube:
    """Forget all but selected 1-based variables of one complete assignment."""
    values = tuple(assignment)
    if any(type(value) is not bool for value in values):
        raise ValueError("assignment values must be bool")
    retained = tuple(sorted(set(retained_variables)))
    if any(type(index) is not int or not 1 <= index <= len(values) for index in retained):
        raise ValueError("retained variable indices must be valid 1-based ids")
    return AbstractionCube(
        fixed=tuple((index, values[index - 1]) for index in retained),
        total_variables=len(values),
    )


def _cubes_are_disjoint(left: AbstractionCube, right: AbstractionCube) -> bool:
    if left.total_variables != right.total_variables:
        raise ValueError("all cubes must use the same variable universe")
    left_fixed = dict(left.fixed)
    right_fixed = dict(right.fixed)
    return any(
        variable in right_fixed and right_fixed[variable] != value
        for variable, value in left_fixed.items()
    )


def audit_abstraction_cover(
    cubes: Iterable[AbstractionCube],
    total_variables: int,
) -> dict[str, object]:
    """Prove exact cover of a fixed Boolean assignment space by disjoint cubes.

    Pairwise disjointness plus the exact sum of cube volumes proves coverage
    of the entire 2**total_variables space. This is a finite combinatorial
    certificate, independent of SAT solver output.
    """
    items = tuple(cubes)
    if type(total_variables) is not int or total_variables < 0:
        raise ValueError("total_variables must be a non-negative integer")
    if any(cube.total_variables != total_variables for cube in items):
        raise ValueError("cube variable universe does not match total_variables")
    malformed = [
        cube for cube in items
        if len(dict(cube.fixed)) != len(cube.fixed)
        or any(not 1 <= index <= total_variables for index, _ in cube.fixed)
    ]
    overlaps = [
        (i, j)
        for i, j in itertools.combinations(range(len(items)), 2)
        if not _cubes_are_disjoint(items[i], items[j])
    ]
    volume = sum(cube.covered_assignments for cube in items)
    universe = 1 << total_variables
    complete = not malformed and not overlaps and volume == universe
    payload = {
        "schema": "rre.gauthier-abstraction-cover/v1",
        "total_variables": total_variables,
        "universe_assignments": universe,
        "cube_count": len(items),
        "covered_assignments": volume,
        "pairwise_disjoint": not overlaps,
        "overlapping_cube_pairs": overlaps,
        "malformed_cubes": len(malformed),
        "coverage_complete": complete,
        "scope": "Exact cover of one explicitly fixed gluing assignment space only.",
    }
    payload["certificate_sha256"] = hashlib.sha256(
        json.dumps(payload, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return payload


@dataclass(frozen=True, slots=True)
class PrimaryK43Split:
    """The exact two neighbourhoods induced by one root of a K43 colouring."""

    root: int
    blue_labels: tuple[int, ...]
    red_labels: tuple[int, ...]
    blue_neighborhood: Graph
    red_neighborhood: Graph
    blue_degree: int
    red_degree: int
    valid_sides: bool


def split_k43_vertex(graph: Graph, root: int) -> PrimaryK43Split:
    """Extract the Gauthier primary split from a labelled 43-vertex colouring.

    The blue-neighbour side must be an R(4,5)-graph and the red-neighbour
    side an R(5,4)-graph under RRE's convention that stored edges are red.
    The function checks these side constraints exactly; it does not assume
    the supplied K43 itself is Ramsey-valid.
    """
    if graph.n != 43:
        raise ValueError("Gauthier primary split requires a 43-vertex graph")
    if type(root) is not int or not 0 <= root < graph.n:
        raise ValueError("root must be a valid vertex label")
    blue_labels = tuple(
        v for v in range(graph.n)
        if v != root and not graph.adjacency[root] & (1 << v)
    )
    red_labels = tuple(
        v for v in range(graph.n)
        if v != root and graph.adjacency[root] & (1 << v)
    )

    def induced(labels: tuple[int, ...]) -> Graph:
        edges = []
        for i, u in enumerate(labels):
            for j in range(i + 1, len(labels)):
                v = labels[j]
                if graph.adjacency[u] & (1 << v):
                    edges.append((i, j))
        return Graph.from_edges(len(labels), edges)

    blue_side = induced(blue_labels)
    red_side = induced(red_labels)
    valid = True
    try:
        validate_split_sides(blue_side, red_side)
    except ValueError:
        valid = False
    return PrimaryK43Split(
        root=root,
        blue_labels=blue_labels,
        red_labels=red_labels,
        blue_neighborhood=blue_side,
        red_neighborhood=red_side,
        blue_degree=len(blue_labels),
        red_degree=len(red_labels),
        valid_sides=valid,
    )


def rank_one_edge_abstractions(
    cube: AbstractionCube,
    solve: Callable[[AbstractionCube], tuple[Literal["SAT", "UNSAT", "UNKNOWN"], float]],
) -> dict[str, object]:
    """Score one-edge generalizations by solver time divided by exact cube volume.

    The solve callback returns a status and elapsed seconds for the supplied
    cube. Only UNSAT abstractions are eligible for selection; SAT and UNKNOWN
    remain recorded but are never counted as covered proofs.
    """
    candidates = []
    for variable, _ in cube.fixed:
        fixed = tuple(item for item in cube.fixed if item[0] != variable)
        abstracted = AbstractionCube(fixed, cube.total_variables)
        status, elapsed = solve(abstracted)
        if status not in {"SAT", "UNSAT", "UNKNOWN"}:
            raise ValueError("solver status must be SAT, UNSAT, or UNKNOWN")
        if type(elapsed) not in (int, float) or elapsed < 0:
            raise ValueError("elapsed_seconds must be a non-negative number")
        volume = abstracted.covered_assignments
        candidates.append({
            "forgotten_variable": variable,
            "status": status,
            "elapsed_seconds": float(elapsed),
            "covered_assignments": volume,
            "score_seconds_per_assignment": float(elapsed) / volume,
            "cube": abstracted,
        })
    eligible = [item for item in candidates if item["status"] == "UNSAT"]
    eligible.sort(key=lambda item: (
        item["score_seconds_per_assignment"], item["forgotten_variable"],
    ))
    return {
        "selected": eligible[0] if eligible else None,
        "candidates": candidates,
        "rule": "minimum solver time divided by exact Boolean cube volume",
        "proof_scope": "selected cube only; caller must retain and externally check its proof",
    }


@dataclass(frozen=True, slots=True)
class RamseyTypeSplit:
    """Secondary split of an R(s,t) side graph at a chosen vertex."""

    root: int
    red_labels: tuple[int, ...]
    blue_labels: tuple[int, ...]
    red_piece: Graph
    blue_piece: Graph
    red_piece_type: tuple[int, int]
    blue_piece_type: tuple[int, int]
    valid: bool


def split_ramsey_type_vertex(
    graph: Graph,
    root: int,
    red_clique: int,
    blue_clique: int,
) -> RamseyTypeSplit:
    """Apply the exact R(s,t) -> R(s-1,t) + R(s,t-1) neighbourhood split.

    This is the secondary split used to construct candidate R(4,5) and
    R(5,4) sides from smaller Ramsey-type pieces. The output only validates
    the two induced pieces; their transverse gluing remains a separate CNF
    problem and must be audited independently.
    """
    if not 0 <= root < graph.n:
        raise ValueError("root is outside the graph")
    if red_clique < 2 or blue_clique < 2:
        raise ValueError("clique thresholds must be at least two")
    red_labels = tuple(
        v for v in range(graph.n)
        if v != root and graph.adjacency[root] & (1 << v)
    )
    blue_labels = tuple(
        v for v in range(graph.n)
        if v != root and not graph.adjacency[root] & (1 << v)
    )

    def induced(labels: tuple[int, ...]) -> Graph:
        edges = []
        for i, u in enumerate(labels):
            for j in range(i + 1, len(labels)):
                v = labels[j]
                if graph.adjacency[u] & (1 << v):
                    edges.append((i, j))
        return Graph.from_edges(len(labels), edges)

    red_piece = induced(red_labels)
    blue_piece = induced(blue_labels)
    red_type = (red_clique - 1, blue_clique)
    blue_type = (red_clique, blue_clique - 1)
    valid = (
        is_ramsey_type_graph(red_piece, *red_type)
        and is_ramsey_type_graph(blue_piece, *blue_type)
    )
    return RamseyTypeSplit(
        root, red_labels, blue_labels, red_piece, blue_piece,
        red_type, blue_type, valid,
    )
