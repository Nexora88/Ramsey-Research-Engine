"""Necessary degree, edge-count and neighbourhood-order constraints.

The bounds are consequences of R(4,5)=25 for a hypothetical two-colouring
with no monochromatic K5. They are necessary conditions, never sufficient
conditions for a Ramsey colouring.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from .graph import Graph


@dataclass(frozen=True, slots=True)
class OrderConstraints:
    vertices: int
    minimum_degree: int
    maximum_degree: int
    minimum_red_edges: int
    maximum_red_edges: int
    minimum_neighbourhood_order: int
    maximum_neighbourhood_order: int
    source_fact: str = "R(4,5)=25"


def order_constraints(vertices: int) -> OrderConstraints:
    """Return exact necessary degree/edge/order bounds for K_vertices."""
    if type(vertices) is not int or vertices < 1:
        raise ValueError("vertices must be a positive integer")
    minimum_degree = max(0, vertices - 25)
    maximum_degree = min(vertices - 1, 24)
    if minimum_degree > maximum_degree:
        raise ValueError("the necessary degree interval is empty")
    minimum_edges = (vertices * minimum_degree + 1) // 2
    maximum_edges = (vertices * maximum_degree) // 2
    return OrderConstraints(
        vertices=vertices,
        minimum_degree=minimum_degree,
        maximum_degree=maximum_degree,
        minimum_red_edges=minimum_edges,
        maximum_red_edges=maximum_edges,
        minimum_neighbourhood_order=minimum_degree,
        maximum_neighbourhood_order=maximum_degree,
    )


def analyze_graph_degrees(graph: Graph) -> dict[str, object]:
    """Check degree necessities and report red/blue neighbourhood sizes."""
    bounds = order_constraints(graph.n)
    degrees = [row.bit_count() for row in graph.adjacency]
    blue_degrees = [graph.n - 1 - degree for degree in degrees]
    red_bad = [v for v, degree in enumerate(degrees)
               if not bounds.minimum_degree <= degree <= bounds.maximum_degree]
    blue_bad = [v for v, degree in enumerate(blue_degrees)
                if not bounds.minimum_degree <= degree <= bounds.maximum_degree]
    red_histogram = {
        str(size): degrees.count(size)
        for size in sorted(set(degrees))
    }
    blue_histogram = {
        str(size): blue_degrees.count(size)
        for size in sorted(set(blue_degrees))
    }
    return {
        "bounds": asdict(bounds),
        "red_edge_count": graph.edge_count,
        "red_edge_count_within_bound": (
            bounds.minimum_red_edges <= graph.edge_count <= bounds.maximum_red_edges
        ),
        "red_degree_histogram": red_histogram,
        "blue_degree_histogram": blue_histogram,
        "red_degree_violations": red_bad,
        "blue_degree_violations": blue_bad,
        "all_degree_necessities_satisfied": not red_bad and not blue_bad,
        "scope": (
            "Necessary consequences of R(4,5)=25 only; satisfying these "
            "constraints does not imply absence of monochromatic K5."
        ),
    }
