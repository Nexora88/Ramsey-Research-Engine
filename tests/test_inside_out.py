from __future__ import annotations

import hashlib

from rre.canonical import CanonicalRecord
from rre.catalog_audit import encode_graph6
from rre.graph import Graph
from rre.inside_out import (
    FrontierStore,
    expand_frontier_layer,
    run_inside_out_layers,
    induced_subgraph,
    sample_induced_seeds,
)
from rre.verify import find_monochromatic_k5


def _canonical_record(graph: Graph, canonical_graph: Graph | None = None) -> CanonicalRecord:
    representative = graph if canonical_graph is None else canonical_graph
    encoded = encode_graph6(representative).decode("ascii")
    return CanonicalRecord(
        input_sha256=graph.digest(),
        canonical_graph6=encoded,
        canonical_sha256=hashlib.sha256(encoded.encode("ascii")).hexdigest(),
        colour_orientation="source",
    )


def test_induced_subgraph_preserves_the_selected_red_edges():
    source = Graph.from_edges(7, [(i, (i + 1) % 7) for i in range(7)])
    result = induced_subgraph(source, (0, 1, 2, 3, 4))

    assert result.n == 5
    assert result.edges() == [(0, 1), (1, 2), (2, 3), (3, 4)]


def test_induced_seed_sampling_is_reproducible_and_k5_free():
    source = Graph.from_edges(7, [(i, (i + 1) % 7) for i in range(7)])
    first = sample_induced_seeds(
        [source], seed_order=5, samples_per_source=4, random_seed=12345
    )
    second = sample_induced_seeds(
        [source], seed_order=5, samples_per_source=4, random_seed=12345
    )

    assert [record.manifest() for record in first] == [
        record.manifest() for record in second
    ]
    assert first
    assert all(record.graph.n == 5 for record in first)
    assert all(find_monochromatic_k5(record.graph) is None for record in first)


def test_frontier_store_deduplicates_verified_canonical_keys(tmp_path):
    left = Graph.from_edges(5, [(0, 1), (1, 2)])
    right = Graph.from_edges(5, [(2, 3), (3, 4)])
    canonical = _canonical_record(left)
    second = CanonicalRecord(
        input_sha256=right.digest(),
        canonical_graph6=canonical.canonical_graph6,
        canonical_sha256=canonical.canonical_sha256,
        colour_orientation="source",
    )

    with FrontierStore(tmp_path / "frontier.sqlite3") as store:
        result = store.add_canonical_batch(
            [left, right],
            [canonical, second],
            layer=5,
            source_graph_sha256=["a" * 64, "b" * 64],
        )
        assert result == {"new_unique": 1, "duplicates": 1}
        assert store.state_count(5) == 1
        assert len(store.get_frontier(5)) == 1


def test_frontier_store_rejects_progress_gaps_and_overlaps(tmp_path):
    with FrontierStore(tmp_path / "frontier.sqlite3") as store:
        source_sha = "a" * 64
        store.record_progress(source_sha, 5, 0, 4, 16)
        assert store.next_mask(source_sha, 5) == 4

        try:
            store.record_progress(source_sha, 5, 5, 8, 16)
        except ValueError as exc:
            assert "without gaps or overlap" in str(exc)
        else:
            raise AssertionError("a gapped mask interval must be rejected")

        store.record_progress(source_sha, 5, 4, 16, 16)
        assert store.source_complete(source_sha, 5)


def test_inside_out_expansion_resumes_without_repeating_masks(tmp_path, monkeypatch):
    import rre.inside_out as inside_out

    def fake_canonicalize(graphs, *, executable="labelg", colour_policy="fixed"):
        return [_canonical_record(graph) for graph in graphs]

    monkeypatch.setattr(inside_out, "canonicalize_graphs", fake_canonicalize)
    core = Graph.from_edges(4, [])

    with FrontierStore(tmp_path / "frontier.sqlite3") as store:
        first = expand_frontier_layer(
            store,
            [core],
            target_order=5,
            red_degree_bounds=None,
            max_total_masks=8,
            max_masks_per_source=4,
            canonical_batch_size=2,
        )
        assert first["status"] == "budget_exhausted"
        assert first["masks_examined"] == 8
        assert store.next_mask(core.digest(), 5) == 8

        second = expand_frontier_layer(
            store,
            [core],
            target_order=5,
            red_degree_bounds=None,
            max_total_masks=8,
            max_masks_per_source=4,
            canonical_batch_size=2,
        )
        assert second["status"] == "layer_exhaustive_for_supplied_sources"
        assert second["masks_examined"] == 8
        assert second["completed_source_count"] == 1
        assert store.next_mask(core.digest(), 5) == 16
        assert store.state_count(5) == 15



def test_witness_archive_rejects_non_k43_graphs(tmp_path):
    graph = Graph.from_edges(5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)])
    with FrontierStore(tmp_path / "frontier.sqlite3") as store:
        try:
            store.record_witness(graph, "a" * 64, {"valid": True})
        except ValueError as exc:
            assert "verified K43" in str(exc)
        else:
            raise AssertionError("a non-K43 graph must not be archived as a witness")



def test_beam_mode_advances_with_a_bounded_partial_layer(tmp_path, monkeypatch):
    import rre.inside_out as inside_out

    def fake_canonicalize(graphs, *, executable="labelg", colour_policy="fixed"):
        return [_canonical_record(graph) for graph in graphs]

    monkeypatch.setattr(inside_out, "canonicalize_graphs", fake_canonicalize)
    seed = Graph.from_edges(5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)])

    with FrontierStore(tmp_path / "frontier.sqlite3") as store:
        store.add_canonical_batch(
            [seed], [_canonical_record(seed)], layer=5
        )
        report = run_inside_out_layers(
            store,
            seed_order=5,
            target_order=6,
            red_degree_bounds=None,
            max_total_masks_per_layer=1,
            max_masks_per_source=1,
            canonical_batch_size=1,
            beam_width=1,
        )

        assert report["status"] == "heuristic_beam_search_completed"
        assert report["coverage_complete"] is False
        assert report["completed_layers"][0]["status"] == "budget_exhausted"
        assert store.state_count(6) == 1
