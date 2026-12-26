"""Tests for incremental McKay search checkpointing and duplicate rejection."""
from __future__ import annotations

from pathlib import Path

import pytest

from rre.discovery import _count_monochromatic_k5_python, run_incremental_annealing_search
from rre.graph6 import decode_graph6_catalog

pytest.importorskip("pynauty")


def test_incremental_annealing_reaches_known_core_and_rejects_duplicate(
    tmp_path, monkeypatch
) -> None:
    source = decode_graph6_catalog(
        Path("data/mckay_r55_42some.graph6").read_bytes()
    )[0]

    def fake_annealing(vertices, red_edges, **kwargs):
        witness_edges = [
            edge for edge in source.edges()
            if edge[0] < vertices and edge[1] < vertices
        ]
        return {
            "best_energy": 0,
            "initial_energy": _count_monochromatic_k5_python(vertices, red_edges),
            "iterations_run": 1,
            "best_red_edges": witness_edges,
            "witness_verified": True,
        }

    monkeypatch.setattr("rre.native.native_available", lambda: True)
    monkeypatch.setattr("rre.native.simulated_annealing_k5_native", fake_annealing)
    result = run_incremental_annealing_search(
        (source,),
        tmp_path,
        attempts=1,
        iterations_per_stage=1,
        seed=123,
        max_retries_per_stage=0,
        time_budget_seconds=60,
    )
    assert result["status"] == "attempts-completed"
    assert result["completed_attempts"][0]["status"] == "reached_order_42"
    assert result["new_isomorphism_classes"] == 0
    assert (tmp_path / "incremental.checkpoint.json").is_file()
    assert (tmp_path / "accepted_42.json").is_file()
