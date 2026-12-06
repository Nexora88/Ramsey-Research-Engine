from itertools import combinations

from rre.graph import Graph
from rre.sat import build_r55_cnf
from scripts.run_exoo_targeted_repair import enumerate_violations


def test_small_complete_red_k5_is_reported_exactly():
    graph = Graph.from_edges(5, combinations(range(5), 2))
    violations, critical = enumerate_violations(graph)
    assert violations == [{"color": "red", "vertices": [0, 1, 2, 3, 4]}]
    assert critical == [0, 1, 2, 3, 4]


def test_unrestricted_k43_encoding_has_903_edge_variables():
    formula = build_r55_cnf(43, symmetry_breaking=False)
    assert formula.variable_count == 903
    assert formula.clause_count == 2 * 962598
    assert formula.symmetry_breaking is False


def test_checkpoint_is_written_atomically(tmp_path):
    import json

    from scripts.run_exoo_targeted_repair import _write_checkpoint

    path = tmp_path / "campaign.checkpoint.json"
    payload = {"schema": "rre.exoo-targeted-repair-checkpoint.v1",
               "status": "running", "completed": {"energy-12:glucose4": {"status": "unknown"}}}
    _write_checkpoint(path, payload)

    assert json.loads(path.read_text(encoding="utf-8")) == payload
    assert not path.with_suffix(".tmp").exists()


def test_resume_rejects_a_different_solver_budget(tmp_path):
    import json

    import pytest

    from scripts.run_exoo_targeted_repair import (
        SOLVER_VERSIONS,
        SOLVERS,
        run_campaign,
    )

    checkpoint = {
        "schema": "rre.exoo-targeted-repair-checkpoint.v1",
        "config": {
            "conflict_limit_per_solver": 5_000_000,
            "timeout_seconds_per_solver": 3_600,
            "solver_order": list(SOLVERS),
            "solver_versions": SOLVER_VERSIONS,
            "seed": None,
        },
        "status": "running", "cnf_sha256": {}, "completed": {},
    }
    (tmp_path / "campaign.checkpoint.json").write_text(
        json.dumps(checkpoint), encoding="utf-8"
    )

    with pytest.raises(ValueError, match="configuration differs"):
        run_campaign(tmp_path / "missing-input", tmp_path, 100_000, 900,
                     None, "kissat", resume=True)
