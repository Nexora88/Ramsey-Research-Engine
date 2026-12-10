"""Compact exact CNF for fixed-edge neighbourhood repair problems."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from collections.abc import Sequence

from .graph import Graph


@dataclass(frozen=True, slots=True)
class CompactRepairFormula:
    """A reduced CNF whose variables are only the movable graph edges."""

    vertices: int
    variables: tuple[tuple[int, int], ...]
    clauses: tuple[tuple[int, ...], ...]
    movable_vertices: tuple[int, ...]
    fixed_red_edges: tuple[tuple[int, int], ...]
    fixed_blue_edges: tuple[tuple[int, int], ...]
    source_graph_sha256: str

    @property
    def variable_count(self) -> int:
        return len(self.variables)

    @property
    def clause_count(self) -> int:
        return len(self.clauses)

    @property
    def fixed_edge_count(self) -> int:
        return len(self.fixed_red_edges) + len(self.fixed_blue_edges)


def build_compact_repair_formula(
    graph: Graph,
    movable_vertices: Sequence[int],
    *,
    priority_groups: Sequence[Sequence[int]] = (),
) -> CompactRepairFormula:
    """Build the exact K5-avoidance CNF after substituting all fixed edge colours.

    A variable is created only for an edge incident to a movable vertex.
    Every other edge is substituted with its source-graph colour. For each
    five-set, a red-avoidance clause is emitted exactly when all fixed edges
    in that five-set are red; a blue-avoidance clause is emitted exactly when
    all fixed edges are blue. Five-sets already blocked by both fixed colours
    need no clause.

    The movable vertex set must hit every monochromatic K5 in the source graph.
    Otherwise the fixed subgraph already contains an unavoidable K5 and the
    restricted repair formula is rejected.
    """
    movable = tuple(sorted(set(movable_vertices)))
    if any(type(vertex) is not int or not 0 <= vertex < graph.n for vertex in movable):
        raise ValueError("movable_vertices must contain valid graph vertex indices")

    all_edges = tuple(combinations(range(graph.n), 2))
    movable_set = set(movable)
    variable_edges = [
        edge for edge in all_edges if edge[0] in movable_set or edge[1] in movable_set
    ]
    frequency: Counter[tuple[int, int]] = Counter()
    for group in priority_groups:
        for edge in combinations(sorted(set(group)), 2):
            frequency[edge] += 1
    variable_edges.sort(key=lambda edge: (-frequency[edge], edge))
    edge_to_var = {edge: index for index, edge in enumerate(variable_edges, start=1)}

    red_edges = {tuple(edge) for edge in graph.edges()}
    fixed_edges = [edge for edge in all_edges if edge not in edge_to_var]
    fixed_red_edges = tuple(edge for edge in fixed_edges if edge in red_edges)
    fixed_blue_edges = tuple(edge for edge in fixed_edges if edge not in red_edges)

    clauses: list[tuple[int, ...]] = []
    seen_clauses: set[tuple[int, ...]] = set()
    for five in combinations(range(graph.n), 5):
        pairs = tuple(combinations(five, 2))
        fixed = [edge for edge in pairs if edge not in edge_to_var]
        variable = [edge for edge in pairs if edge in edge_to_var]

        if all(edge in red_edges for edge in fixed):
            if not variable:
                raise ValueError("movable_vertices do not hit a fixed red K5")
            clause = tuple(-edge_to_var[edge] for edge in variable)
            if clause not in seen_clauses:
                seen_clauses.add(clause)
                clauses.append(clause)

        if all(edge not in red_edges for edge in fixed):
            if not variable:
                raise ValueError("movable_vertices do not hit a fixed blue K5")
            clause = tuple(edge_to_var[edge] for edge in variable)
            if clause not in seen_clauses:
                seen_clauses.add(clause)
                clauses.append(clause)

    return CompactRepairFormula(
        vertices=graph.n,
        variables=tuple(variable_edges),
        clauses=tuple(clauses),
        movable_vertices=movable,
        fixed_red_edges=fixed_red_edges,
        fixed_blue_edges=fixed_blue_edges,
        source_graph_sha256=graph.digest(),
    )
