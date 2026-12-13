"""Necessary degree, edge-count and neighbourhood constraints.

Bounds derive from R(4,5)=25 and published edge intervals for R(4,5,n).
They are necessary conditions under the no-monochromatic-K5 hypothesis,
never sufficient conditions for a Ramsey colouring.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

from .graph import Graph
from .verify import verify_graph

# Angeltveit–McKay (2026), Table 1: minimum and maximum edge counts
# in R(4,5,n). Every red/blue neighbourhood in a K5-free colouring
# is itself an (R(4,5,n))-graph in the corresponding colour orientation.
R45_MIN_NEIGHBORHOOD_EDGES = {
    18: 50, 19: 57, 20: 68, 21: 77, 22: 88, 23: 101, 24: 116,
}
R45_MAX_NEIGHBORHOOD_EDGES = {
    18: 85, 19: 92, 20: 100, 21: 107, 22: 114, 23: 122, 24: 132,
}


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


def neighborhood_edge_interval(order: int) -> tuple[int, int] | None:
    """Return the published inclusive edge interval for an R(4,5)-free order."""
    if type(order) is not int or order < 0:
        raise ValueError("neighborhood order must be a non-negative integer")
    minimum = R45_MIN_NEIGHBORHOOD_EDGES.get(order)
    maximum = R45_MAX_NEIGHBORHOOD_EDGES.get(order)
    if minimum is None or maximum is None:
        return None
    return minimum, maximum


def _induced_edge_count(graph: Graph, vertices: list[int], *, blue: bool = False) -> int:
    mask = sum(1 << vertex for vertex in vertices)
    if blue:
        return sum(
            (mask & ~graph.adjacency[vertex] & ~(1 << vertex)).bit_count()
            for vertex in vertices
        ) // 2
    return sum((graph.adjacency[vertex] & mask).bit_count()
               for vertex in vertices) // 2


def analyze_graph_degrees(graph: Graph) -> dict[str, object]:
    """Report degree/edge bounds and conditional local edge-interval checks."""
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
    premise_verified = bool(verify_graph(graph)["valid"])
    local_rows = []
    local_violations = []
    for vertex in range(graph.n):
        red_neighborhood = [
            other for other in range(graph.n)
            if other != vertex and graph.adjacency[vertex] & (1 << other)
        ]
        blue_neighborhood = [
            other for other in range(graph.n)
            if other != vertex and not graph.adjacency[vertex] & (1 << other)
        ]
        red_edges = _induced_edge_count(graph, red_neighborhood)
        blue_edges = _induced_edge_count(graph, blue_neighborhood, blue=True)
        red_interval = neighborhood_edge_interval(len(red_neighborhood))
        blue_interval = neighborhood_edge_interval(len(blue_neighborhood))
        red_min, red_max = red_interval if red_interval is not None else (None, None)
        blue_min, blue_max = blue_interval if blue_interval is not None else (None, None)
        row = {
            "vertex": vertex,
            "red_neighborhood_order": len(red_neighborhood),
            "red_neighborhood_red_edges": red_edges,
            "red_neighborhood_known_min_edges": red_min,
            "red_neighborhood_known_max_edges": red_max,
            "blue_neighborhood_order": len(blue_neighborhood),
            "blue_neighborhood_blue_edges": blue_edges,
            "blue_neighborhood_known_min_edges": blue_min,
            "blue_neighborhood_known_max_edges": blue_max,
        }
        local_rows.append(row)
        if premise_verified:
            for colour, order, edges, interval in (
                ("red", len(red_neighborhood), red_edges, red_interval),
                ("blue", len(blue_neighborhood), blue_edges, blue_interval),
            ):
                if interval is None:
                    continue
                minimum, maximum = interval
                if edges < minimum:
                    local_violations.append({
                        "vertex": vertex, "colour": colour, "order": order,
                        "edges": edges, "minimum": minimum, "bound": "lower",
                    })
                elif edges > maximum:
                    local_violations.append({
                        "vertex": vertex, "colour": colour, "order": order,
                        "edges": edges, "maximum": maximum, "bound": "upper",
                    })
    return {
        "bounds": asdict(bounds),
        "known_R45_neighborhood_edge_minima": {
            str(order): minimum
            for order, minimum in R45_MIN_NEIGHBORHOOD_EDGES.items()
        },
        "known_R45_neighborhood_edge_maxima": {
            str(order): maximum
            for order, maximum in R45_MAX_NEIGHBORHOOD_EDGES.items()
        },
        "red_edge_count": graph.edge_count,
        "red_edge_count_within_bound": (
            bounds.minimum_red_edges <= graph.edge_count <= bounds.maximum_red_edges
        ),
        "red_degree_histogram": red_histogram,
        "blue_degree_histogram": blue_histogram,
        "red_degree_violations": red_bad,
        "blue_degree_violations": blue_bad,
        "all_degree_necessities_satisfied": not red_bad and not blue_bad,
        "neighborhood_edge_analysis": local_rows,
        "neighborhood_edge_constraints_applicable": premise_verified,
        "neighborhood_edge_violations": local_violations if premise_verified else None,
        "scope": (
            "Degree/edge ranges are necessary consequences of R(4,5)=25. "
            "Local neighbourhood edge intervals apply only after the whole graph "
            "passes exact monochromatic-K5 verification. None of these "
            "conditions is sufficient to prove a Ramsey colouring; satisfying "
            "them does not imply a Ramsey colouring."
        ),
    }
