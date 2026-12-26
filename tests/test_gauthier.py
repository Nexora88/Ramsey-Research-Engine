import itertools

from rre.gauthier import (
    admissible_primary_blue_degrees,
    audit_abstraction_cover,
    build_transverse_gluing_cnf,
    make_abstraction_cube,
)
from rre.graph import Graph
from rre.verify import verify_graph


def _satisfies(clauses, assignment):
    return all(
        any(assignment[abs(literal) - 1] == (literal > 0) for literal in clause)
        for clause in clauses
    )


def _full_split_graph(blue_side, red_side, assignment):
    left_n = blue_side.n
    right_n = red_side.n
    split = left_n + right_n
    red_edges = [tuple(edge) for edge in blue_side.edges()]
    red_edges.extend(
        (left_n + u, left_n + v) for u, v in red_side.edges()
    )
    red_edges.extend(
        (u, left_n + v)
        for index, (u, v) in enumerate(
            ( (u, v) for u in range(left_n) for v in range(right_n) )
        )
        if assignment[index]
    )
    # The split vertex is red-adjacent to the red-neighbour side only.
    red_edges.extend((split, left_n + v) for v in range(right_n))
    return Graph.from_edges(split + 1, red_edges)


def test_primary_split_degrees_follow_parity_colour_and_r45_bounds():
    assert admissible_primary_blue_degrees(43) == (18, 20)


def test_transverse_cnf_matches_independent_full_k5_check_on_every_toy_assignment():
    # Blue-neighbour side: red K4 is allowed, blue K4 is forbidden.
    blue_side = Graph.from_edges(4, itertools.combinations(range(4), 2))
    # Red-neighbour side: blue K4 is allowed, red K4 is forbidden.
    red_side = Graph.from_edges(4, [])
    formula = build_transverse_gluing_cnf(blue_side, red_side)
    assert formula.variable_count == 16

    for assignment in itertools.product((False, True), repeat=16):
        candidate = _full_split_graph(blue_side, red_side, assignment)
        assert _satisfies(formula.clauses, assignment) == verify_graph(candidate)["valid"]


def test_abstraction_cubes_prove_exact_disjoint_cover_and_emit_blockers():
    assignment = (False, True, False)
    cubes = [
        make_abstraction_cube(assignment, (1, 2)),
        make_abstraction_cube((True, True, False), (1, 2)),
        make_abstraction_cube((False, False, False), (1, 2)),
        make_abstraction_cube((True, False, False), (1, 2)),
    ]
    report = audit_abstraction_cover(cubes, total_variables=3)
    assert report["coverage_complete"]
    assert report["covered_assignments"] == 8
    assert len({cube.blocking_clause() for cube in cubes}) == 4


def test_abstraction_cover_rejects_overlapping_cubes():
    cubes = [
        make_abstraction_cube((False, False), (1,)),
        make_abstraction_cube((False, True), (1, 2)),
    ]
    report = audit_abstraction_cover(cubes, total_variables=2)
    assert not report["coverage_complete"]
    assert not report["pairwise_disjoint"]


def test_greedy_generalization_scores_unsat_cubes_by_exact_coverage():
    from rre.gauthier import rank_one_edge_abstractions

    cube = make_abstraction_cube((True, False, True), (1, 2, 3))

    def solve(candidate):
        if 1 not in dict(candidate.fixed):
            return "UNSAT", 0.2
        return "SAT", 0.01

    result = rank_one_edge_abstractions(cube, solve)
    assert result["selected"]["forgotten_variable"] == 1
    assert result["selected"]["covered_assignments"] == 2


def test_primary_k43_split_extracts_exact_labelled_neighbourhoods():
    from rre.gauthier import split_k43_vertex

    graph = Graph.from_edges(43, [])
    split = split_k43_vertex(graph, 0)
    assert split.blue_degree == 42
    assert split.red_degree == 0
    assert split.blue_neighborhood.n == 42
    assert split.red_neighborhood.n == 0
    assert not split.valid_sides


def test_abstraction_cube_volume_tracks_each_forgotten_edge():
    from rre.gauthier import make_abstraction_cube

    assignment = (True, False, True, False)
    full = make_abstraction_cube(assignment, (1, 2, 3, 4))
    one_forgotten = make_abstraction_cube(assignment, (1, 2, 3))
    two_forgotten = make_abstraction_cube(assignment, (1, 3))
    assert full.covered_assignments == 1
    assert one_forgotten.covered_assignments == 2
    assert two_forgotten.covered_assignments == 4


def test_secondary_split_constructs_r35_and_r44_piece_types():
    from rre.gauthier import split_ramsey_type_vertex

    # Any colouring on fewer than four vertices is trivially R(4,5).
    side = Graph.from_edges(3, [])
    split = split_ramsey_type_vertex(side, 0, red_clique=4, blue_clique=5)
    assert split.valid
    assert split.red_piece_type == (3, 5)
    assert split.blue_piece_type == (4, 4)
    assert split.red_piece.n == 0
    assert split.blue_piece.n == 2
