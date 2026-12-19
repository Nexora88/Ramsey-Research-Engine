from rre.structured_models import (
    build_three_block_k5_cnf,
    partially_relaxed_two_block_variable_map,
    three_block_variable_map,
)


def test_three_block_model_maps_every_edge_and_shares_only_intra_block_orbits():
    edge_vars, metadata = three_block_variable_map((3, 3, 3))
    assert len(edge_vars) == 36
    assert metadata["vertices"] == 9
    assert edge_vars[(0, 1)] == edge_vars[(1, 2)]
    assert edge_vars[(0, 3)] != edge_vars[(1, 4)]
    clauses, cnf_metadata = build_three_block_k5_cnf((3, 3, 3))
    assert len(clauses) == 2 * 126
    assert cnf_metadata["exact_all_five_set_constraints"] is True


def test_partially_relaxed_two_block_splits_only_selected_edges():
    edge_vars, metadata = partially_relaxed_two_block_variable_map(4, {(0, 4)})
    assert metadata["total_variables"] == metadata["base_orbit_variables"] + 1
    assert edge_vars[(0, 4)] > metadata["base_orbit_variables"]
    assert edge_vars[(1, 5)] <= metadata["base_orbit_variables"]
