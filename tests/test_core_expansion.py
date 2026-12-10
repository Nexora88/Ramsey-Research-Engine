from rre.core_expansion import expand_one_vertex
from rre.graph import Graph
from rre.verify import verify_graph


def test_empty_k4_one_vertex_extension_checks_every_mask_exactly():
    core = Graph.from_edges(4, [])
    batch = expand_one_vertex(core, target_order=5, max_masks=None)

    assert batch.complete
    assert batch.status == "exhaustive"
    assert batch.masks_total == 16
    assert batch.masks_examined == 16
    assert batch.rejected_k5 == 1
    assert len(batch.accepted_graphs) == 15
    assert all(verify_graph(graph)["valid"] for graph in batch.accepted_graphs)


def test_mask_intervals_resume_without_gaps_or_duplicates():
    core = Graph.from_edges(4, [])
    first = expand_one_vertex(core, target_order=5, max_masks=5)
    second = expand_one_vertex(
        core, target_order=5, start_mask=first.next_mask, max_masks=11
    )
    full = expand_one_vertex(core, target_order=5, max_masks=None)

    assert not first.complete
    assert not second.complete
    assert second.reaches_end
    assert second.status == "continuation_reaches_end"
    assert first.next_mask == second.start_mask
    combined = first.accepted_graphs + second.accepted_graphs
    assert [graph.digest() for graph in combined] == [
        graph.digest() for graph in full.accepted_graphs
    ]


def test_final_degree_bounds_are_used_only_as_necessary_feasibility_checks():
    core = Graph.from_edges(4, [])
    batch = expand_one_vertex(
        core, target_order=6, red_degree_bounds=(1, 3), max_masks=None
    )

    assert batch.complete
    assert batch.rejected_degree == 1
    # The all-blue incidence mask would complete an all-blue K5.
    assert batch.rejected_k5 == 1
    # One future vertex remains, so current degree zero is still feasible
    # for the lower bound L=1; only the current upper bound U=3 is binding.
    assert all(
        row.bit_count() <= 3
        for graph in batch.accepted_graphs
        for row in graph.adjacency
    )
    assert all(verify_graph(graph)["valid"] for graph in batch.accepted_graphs)


def test_rejects_invalid_core_and_bad_mask_arguments():
    invalid_core = Graph.from_edges(5, [(u, v) for u in range(5) for v in range(u + 1, 5)])
    try:
        expand_one_vertex(invalid_core, target_order=6)
    except ValueError as exc:
        assert "already contains" in str(exc)
    else:
        raise AssertionError("a monochromatic-K5 core must be rejected")

    core = Graph.from_edges(4, [])
    for kwargs in (
        {"target_order": 4},
        {"target_order": 5, "start_mask": 17},
        {"target_order": 5, "start_mask": 16},
        {"target_order": 5, "max_masks": 0},
        {"target_order": 5, "red_degree_bounds": (0, 5)},
    ):
        try:
            expand_one_vertex(core, **kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid arguments were accepted: {kwargs}")


def test_manifest_marks_bounded_batch_as_non_exhaustive():
    batch = expand_one_vertex(Graph.from_edges(4, []), target_order=43, max_masks=7)
    manifest = batch.manifest()

    assert manifest["status"] == "budget_exhausted"
    assert manifest["complete_for_fixed_labelled_source"] is False
    assert manifest["masks_examined"] == 7


def test_degree_feasibility_includes_the_new_edge_at_each_old_vertex():
    core = Graph.from_edges(4, [(0, 1), (0, 2), (0, 3)])
    batch = expand_one_vertex(
        core, target_order=5, red_degree_bounds=(0, 3), max_masks=None
    )

    # Any mask adding a red edge to the degree-three centre would exceed U=3.
    assert batch.complete
    assert batch.rejected_degree == 8
    assert all(graph.adjacency[0].bit_count() == 3 for graph in batch.accepted_graphs)
