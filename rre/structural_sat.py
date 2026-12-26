"""K43 one-vertex structural SAT constraints and lazy neighbourhood cuts.

Degree bounds are encoded with sequential-counter cardinality constraints.
Published R(4,5,n) neighbourhood edge intervals are separated lazily: a
candidate assignment violating a checked interval receives a blocking clause.
The interval tables are necessary filters, not sufficient Ramsey conditions.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from .graph import Graph
from .sat_expansion import ExtensionCNF, build_extension_cnf
from .structural import neighborhood_edge_interval, order_constraints


@dataclass(frozen=True, slots=True)
class StructuralExtensionCNF:
    source_formula: ExtensionCNF
    variable_count: int
    clauses: tuple[tuple[int, ...], ...]
    minimum_new_vertex_degree: int
    maximum_new_vertex_degree: int

    @property
    def clause_count(self) -> int:
        return len(self.clauses)

    def dimacs(self) -> bytes:
        lines = [
            "c RRE K43 structural extension; true=red; false=blue",
            f"c source_graph_sha256 {self.source_formula.source_graph_sha256}",
            f"c base_edge_variables {self.source_formula.variable_count}",
            f"c minimum_new_vertex_degree {self.minimum_new_vertex_degree}",
            f"c maximum_new_vertex_degree {self.maximum_new_vertex_degree}",
            f"p cnf {self.variable_count} {self.clause_count}",
        ]
        lines.extend(" ".join(map(str, clause)) + " 0" for clause in self.clauses)
        return ("\n".join(lines) + "\n").encode("ascii")


def encode_cardinality_interval(
    literals: tuple[int, ...] | list[int],
    minimum: int,
    maximum: int,
    *,
    top_id: int | None = None,
) -> tuple[tuple[tuple[int, ...], ...], int]:
    """Encode minimum <= sum(literals) <= maximum with sequential counters."""
    if not literals or len(set(literals)) != len(literals) or any(
        type(literal) is not int or literal == 0 for literal in literals
    ):
        raise ValueError("literals must be a non-empty sequence of distinct non-zero integers")
    if (
        type(minimum) is not int or type(maximum) is not int
        or minimum < 0 or maximum < minimum or maximum > len(literals)
    ):
        raise ValueError("invalid cardinality interval")
    initial_top = max(max(abs(literal) for literal in literals), top_id or 0)
    try:
        from pysat.card import CardEnc, EncType
    except ImportError as exc:
        raise RuntimeError("install the solvers extra for structural cardinality encoding") from exc

    clauses: list[tuple[int, ...]] = []
    current_top = initial_top
    if minimum > 0:
        lower = CardEnc.atleast(
            lits=list(literals), bound=minimum,
            top_id=current_top, encoding=EncType.seqcounter,
        )
        clauses.extend(tuple(clause) for clause in lower.clauses)
        current_top = lower.nv
    if maximum < len(literals):
        upper = CardEnc.atmost(
            lits=list(literals), bound=maximum,
            top_id=current_top, encoding=EncType.seqcounter,
        )
        clauses.extend(tuple(clause) for clause in upper.clauses)
        current_top = upper.nv
    return tuple(clauses), current_top


def build_k43_structural_extension_cnf(core: Graph) -> StructuralExtensionCNF:
    """Add exact K43 degree necessities to a fixed K42 extension formula."""
    if core.n != 42:
        raise ValueError("K43 structural extension requires a 42-vertex core")
    base = build_extension_cnf(core)
    bounds = order_constraints(43)
    clauses = list(base.clauses)

    # Existing vertices gain exactly one red edge iff the new incident edge is red.
    for vertex, row in enumerate(core.adjacency):
        degree = row.bit_count()
        variable = vertex + 1
        if degree == bounds.minimum_degree - 1:
            clauses.append((variable,))
        elif degree == bounds.maximum_degree:
            clauses.append((-variable,))
        elif not bounds.minimum_degree <= degree < bounds.maximum_degree:
            clauses.append(())

    incident = tuple(range(1, 43))
    degree_clauses, current_top = encode_cardinality_interval(
        incident,
        bounds.minimum_degree,
        bounds.maximum_degree,
        top_id=base.variable_count,
    )
    clauses.extend(degree_clauses)

    return StructuralExtensionCNF(
        source_formula=base,
        variable_count=current_top,
        clauses=tuple(clauses),
        minimum_new_vertex_degree=bounds.minimum_degree,
        maximum_new_vertex_degree=bounds.maximum_degree,
    )


def neighbourhood_interval_cut(
    core: Graph, assignment: dict[int, bool],
) -> tuple[int, ...] | None:
    """Return a lazy clause blocking an assignment with a known interval violation.

    The assignment describes the new vertex's red neighbourhood. Only published
    interval orders (currently 18..24) are checked. None means no checked
    neighbourhood interval is violated; it does not imply global sufficiency.
    """
    if core.n != 42:
        raise ValueError("neighbourhood cuts for K43 require a 42-vertex core")
    if set(assignment) != set(range(1, 43)) or any(
        type(value) is not bool for value in assignment.values()
    ):
        raise ValueError("assignment must define all 42 extension variables")
    red_vertices = tuple(vertex for vertex in range(42) if assignment[vertex + 1])
    blue_vertices = tuple(vertex for vertex in range(42) if not assignment[vertex + 1])

    def induced_red_edge_count(vertices: tuple[int, ...]) -> int:
        return sum(
            bool(core.adjacency[u] & (1 << v))
            for u, v in combinations(vertices, 2)
        )

    def induced_blue_edge_count(vertices: tuple[int, ...]) -> int:
        return sum(
            not bool(core.adjacency[u] & (1 << v))
            for u, v in combinations(vertices, 2)
        )

    red_interval = neighborhood_edge_interval(len(red_vertices))
    blue_interval = neighborhood_edge_interval(len(blue_vertices))
    red_edges = induced_red_edge_count(red_vertices)
    blue_edges = induced_blue_edge_count(blue_vertices)
    violates = (
        red_interval is not None
        and not red_interval[0] <= red_edges <= red_interval[1]
    ) or (
        blue_interval is not None
        and not blue_interval[0] <= blue_edges <= blue_interval[1]
    )
    if not violates:
        return None
    # Negate the exact assignment so the same neighbourhood cannot recur.
    return tuple(
        -variable if assignment[variable] else variable
        for variable in range(1, 43)
    )
