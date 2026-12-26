"""Independent small-instance checks for Ramsey extension encodings."""
from itertools import combinations, product

from rre.graph import Graph
from rre.sat_expansion import build_extension_cnf
from rre.verify import verify_graph


def _cnf_value(clauses: tuple[tuple[int, ...], ...], values: tuple[bool, ...]) -> bool:
    return all(
        any(values[abs(literal) - 1] == (literal > 0) for literal in clause)
        for clause in clauses
    )


def test_extension_cnf_matches_independent_exhaustive_oracle_through_order_four():
    """Exhaust every labelled core and every new-vertex neighbourhood at n<=4."""
    checked_cores = 0
    checked_extensions = 0
    for order in range(1, 5):
        pairs = tuple(combinations(range(order), 2))
        for edge_mask in range(1 << len(pairs)):
            edges = [edge for index, edge in enumerate(pairs) if edge_mask & (1 << index)]
            core = Graph.from_edges(order, edges)
            if not verify_graph(core)["valid"]:
                continue
            formula = build_extension_cnf(core)
            assert formula.variable_count == order
            for assignment in product((False, True), repeat=order):
                red_edges = list(edges)
                red_edges.extend(
                    (vertex, order)
                    for vertex, is_red in enumerate(assignment)
                    if is_red
                )
                extended = Graph.from_edges(order + 1, red_edges)
                oracle_valid = bool(verify_graph(extended)["valid"])
                encoded_valid = _cnf_value(formula.clauses, assignment)
                assert encoded_valid == oracle_valid, {
                    "order": order,
                    "core_edges": edges,
                    "new_vertex_assignment": assignment,
                    "formula": formula.clauses,
                }
                checked_extensions += 1
            checked_cores += 1
    assert checked_cores == 75
    assert checked_extensions == 1098


def test_degree_bounds_are_necessary_on_all_small_valid_two_colourings():
    """Cross-check the degree interval against exact K5 validation on small orders."""
    from rre.structural import order_constraints

    for order in range(1, 5):
        bounds = order_constraints(order)
        pairs = tuple(combinations(range(order), 2))
        for edge_mask in range(1 << len(pairs)):
            edges = [edge for index, edge in enumerate(pairs) if edge_mask & (1 << index)]
            graph = Graph.from_edges(order, edges)
            if not verify_graph(graph)["valid"]:
                continue
            for degree in (row.bit_count() for row in graph.adjacency):
                assert bounds.minimum_degree <= degree <= bounds.maximum_degree
                blue_degree = order - 1 - degree
                assert bounds.minimum_degree <= blue_degree <= bounds.maximum_degree
