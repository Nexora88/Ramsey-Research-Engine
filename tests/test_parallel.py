from __future__ import annotations

import json

import pytest

from rre.parallel import parallel_search_r55_candidate
from rre.verify import verify_graph


def test_parallel_search_finds_independently_verified_candidate(tmp_path):
    checkpoint = tmp_path / "parallel.json"
    result = parallel_search_r55_candidate(
        6, workers=2, prefix_depth=2, node_limit_per_task=1000,
        checkpoint_path=checkpoint,
    )
    assert result["status"] == "found"
    assert result["task_count"] == 12
    assert result["completed_tasks"] == 12
    assert result["candidate_edges"] is not None
    from rre.graph import Graph

    graph = Graph.from_edges(6, result["candidate_edges"])
    assert verify_graph(graph)["valid"] is True
    assert checkpoint.exists()


def test_parallel_search_checkpoint_resumes_without_repeating_tasks(tmp_path):
    checkpoint = tmp_path / "resume.json"
    first = parallel_search_r55_candidate(
        5, workers=2, prefix_depth=2, checkpoint_path=checkpoint,
    )
    resumed = parallel_search_r55_candidate(
        5, workers=2, prefix_depth=2, checkpoint_path=checkpoint, resume=True,
    )
    assert resumed == first


def test_checkpoint_rejects_tampering_and_configuration_mismatch(tmp_path):
    checkpoint = tmp_path / "tamper.json"
    parallel_search_r55_candidate(5, workers=1, checkpoint_path=checkpoint)
    document = json.loads(checkpoint.read_text(encoding="utf-8"))
    document["completed"]["0"]["decision_nodes"] = 999
    checkpoint.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(ValueError, match="integrity hash"):
        parallel_search_r55_candidate(5, workers=1, checkpoint_path=checkpoint, resume=True)

    mismatch_checkpoint = tmp_path / "mismatch.json"
    parallel_search_r55_candidate(5, workers=1, checkpoint_path=mismatch_checkpoint)
    with pytest.raises(ValueError, match="configuration mismatch"):
        parallel_search_r55_candidate(
            5, workers=1, prefix_depth=3, checkpoint_path=mismatch_checkpoint, resume=True,
        )


def test_parallel_budget_exhaustion_is_inconclusive(tmp_path):
    result = parallel_search_r55_candidate(
        7, workers=2, prefix_depth=2, node_limit_per_task=1,
        checkpoint_path=tmp_path / "budget.json",
    )
    assert result["status"] == "budget_exhausted"
    assert result["candidate_edges"] is None
