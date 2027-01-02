"""Exact SAT formulation for coverage by overlapping fixed-edge repair regions.

A region fixes every edge whose endpoints are both outside its movable vertex set
to the colour in one source graph. Its other edges are unrestricted. The coverage
query asks whether a K5-free 2-colouring exists outside every supplied region.
"""
from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import combinations

from pysat.formula import CNF

from .graph import Graph


@dataclass(frozen=True, slots=True)
class RepairRegion:
    """One exact subcube of edge-colourings defined by a source graph and movable set."""

    graph: Graph
    movable_vertices: tuple[int, ...]

    def __post_init__(self) -> None:
        movable = tuple(sorted(set(self.movable_vertices)))
        if any(type(v) is not int or not 0 <= v < self.graph.n for v in movable):
            raise ValueError("movable vertices must be valid indices in the source graph")
        object.__setattr__(self, "movable_vertices", movable)

    @property
    def fixed_edges(self) -> tuple[tuple[int, int], ...]:
        movable = set(self.movable_vertices)
        return tuple(
            (u, v)
            for u in range(self.graph.n)
            for v in range(u + 1, self.graph.n)
            if u not in movable and v not in movable
        )

    def contains(self, graph: Graph) -> bool:
        if graph.n != self.graph.n:
            return False
        return all(
            bool(graph.adjacency[u] & (1 << v))
            == bool(self.graph.adjacency[u] & (1 << v))
            for u, v in self.fixed_edges
        )


def edge_variable_map(n: int) -> dict[tuple[int, int], int]:
    if type(n) is not int or n < 5:
        raise ValueError("coverage CNF requires graph order n >= 5")
    return {
        edge: index
        for index, edge in enumerate(combinations(range(n), 2), start=1)
    }


def k5_free_cnf(n: int) -> CNF:
    """Encode absence of both red and blue K5 in a complete edge 2-colouring."""
    edge_to_var = edge_variable_map(n)
    cnf = CNF()
    for five in combinations(range(n), 5):
        variables = [edge_to_var[edge] for edge in combinations(five, 2)]
        cnf.append([-variable for variable in variables])
        cnf.append(variables)
    return cnf


def region_exclusion_clause(region: RepairRegion, edge_to_var: dict[tuple[int, int], int]) -> list[int]:
    """Clause true exactly when at least one frozen edge differs from the region."""
    red = {
        (u, v)
        for u in range(region.graph.n)
        for v in range(u + 1, region.graph.n)
        if region.graph.adjacency[u] & (1 << v)
    }
    return [
        -edge_to_var[edge] if edge in red else edge_to_var[edge]
        for edge in region.fixed_edges
    ]


def build_uncovered_k5_free_cnf(n: int, regions: Sequence[RepairRegion]) -> CNF:
    """Encode K5-freeness and exclusion from the union of all supplied regions.

    UNSAT means every K5-free colouring is contained in at least one region.
    SAT yields a K5-free colouring outside every region (an explicit coverage gap).
    """
    if any(region.graph.n != n for region in regions):
        raise ValueError("all repair regions must have the requested graph order")
    edge_to_var = edge_variable_map(n)
    cnf = k5_free_cnf(n)
    for region in regions:
        cnf.append(region_exclusion_clause(region, edge_to_var))
    return cnf


def graph_from_model(n: int, model: Iterable[int]) -> Graph:
    edge_to_var = edge_variable_map(n)
    true_variables = {literal for literal in model if literal > 0}
    return Graph.from_edges(
        n,
        (edge for edge, variable in edge_to_var.items() if variable in true_variables),
    )


def is_k5_free(graph: Graph) -> bool:
    for five in combinations(range(graph.n), 5):
        pairs = tuple(combinations(five, 2))
        red = all(graph.adjacency[u] & (1 << v) for u, v in pairs)
        blue = all(not graph.adjacency[u] & (1 << v) for u, v in pairs)
        if red or blue:
            return False
    return True
