"""Persistence tests for resumable inside-out growth state."""
from __future__ import annotations

import shutil

import pytest

from rre.graph import Graph
from rre.inside_out import FrontierStore, expand_frontier_layer


def test_extension_mask_cursor_survives_store_reopen(tmp_path) -> None:
    source = Graph.from_edges(5, [(0, 1)])
    database = tmp_path / "frontier.sqlite"

    with FrontierStore(database) as store:
        assert store.next_mask(source.digest(), 6) == 0
        store.record_progress(source.digest(), 6, 0, 13, 1 << source.n)
        assert store.next_mask(source.digest(), 6) == 13
        assert not store.source_complete(source.digest(), 6)

    # A new process/store instance must resume at the exact next mask.
    with FrontierStore(database) as resumed:
        assert resumed.next_mask(source.digest(), 6) == 13
        resumed.record_progress(source.digest(), 6, 13, 1 << source.n, 1 << source.n)
        assert resumed.source_complete(source.digest(), 6)
        assert resumed.next_mask(source.digest(), 6) == 1 << source.n


def test_progress_rejects_gaps_and_overlaps(tmp_path) -> None:
    source = Graph.from_edges(5, [(0, 1)])
    with FrontierStore(tmp_path / "frontier.sqlite") as store:
        store.record_progress(source.digest(), 6, 0, 10, 1 << source.n)
        try:
            store.record_progress(source.digest(), 6, 11, 15, 1 << source.n)
        except ValueError as exc:
            assert "without gaps or overlap" in str(exc)
        else:
            raise AssertionError("a discontinuous cursor update must be rejected")



def test_expansion_is_stored_under_actual_child_order(tmp_path) -> None:
    if shutil.which("labelg") is None:
        pytest.skip("nauty labelg is not installed on this runner")
    source = Graph.from_edges(5, [(0, 1)])
    with FrontierStore(tmp_path / "frontier.sqlite") as store:
        report = expand_frontier_layer(
            store,
            [source],
            target_order=7,
            red_degree_bounds=None,
            max_total_masks=1 << source.n,
            max_masks_per_source=1 << source.n,
            canonical_batch_size=64,
            executable="labelg",
        )
        assert report["stored_frontier_size"] == store.state_count(6)
        assert store.state_count(6) > 0
        assert store.state_count(7) == 0
