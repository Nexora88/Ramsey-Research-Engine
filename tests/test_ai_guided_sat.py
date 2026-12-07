from __future__ import annotations

import itertools
from pathlib import Path

import pytest

from rre.ai_guided_sat import (
    critical_edge_scores,
    enumerate_cubes,
    rank_k43_split_variables,
    run_ai_guided_k43,
)
from rre.graph import Graph


def test_cube_partition_is_exhaustive_and_disjoint():
    variables = [(0, 1), (0, 2), (1, 2)]
    cubes = enumerate_cubes(variables, 3)
    assert len(cubes) == 8
    assert len(set(cubes)) == 8
    assert set(cubes) == set(itertools.product((False, True), repeat=3))


def test_cube_depth_zero_is_one_empty_cube():
    assert enumerate_cubes([(0, 1)], 0) == [()]


def test_cube_enumerator_rejects_duplicate_split_variables():
    with pytest.raises(ValueError, match="unique"):
        enumerate_cubes([(0, 1), (0, 1)], 2)


def test_critical_edge_score_detects_single_minority_edge():
    # On K5, a colouring with nine red edges has exactly one critical blue edge.
    edges = [(u, v) for u in range(5) for v in range(u + 1, 5) if (u, v) != (0, 1)]
    scores = critical_edge_scores(Graph.from_edges(5, edges))
    assert scores == {(0, 1): 1}


def test_k43_ranker_returns_all_903_variables_with_stable_ties():
    core = Graph.from_edges(42, [])
    ranked = rank_k43_split_variables(core)
    assert len(ranked) == 903
    assert len(set(ranked)) == 903
    assert ranked == sorted(ranked)


def _install_fake_k43_runner(monkeypatch, *, solver_answer: bool, external_verified: bool = True):
    import pysat.solvers

    import rre.ai_guided_sat as campaign
    import rre.external_proof
    import rre.proof
    import rre.solvers

    class Formula:
        vertices = 43
        variable_count = 1
        variables = ((0, 1),)
        clauses = ()
        clause_count = 0

    class FakeSolver:
        def __init__(self, *, with_proof: bool = False):
            self.with_proof = with_proof

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

        def append_formula(self, clauses):
            return None

        def conf_budget(self, budget):
            return None

        def solve_limited(self, *, expect_interrupt: bool = False):
            return solver_answer

        def solve(self):
            return solver_answer

        def get_model(self):
            # The first cube fixes the sole edge variable to False.
            return [-1]

        def get_proof(self):
            return ["0"]

    def write_empty_formula(formula, stream):
        stream.write("p cnf 1 0\n")

    monkeypatch.setattr(campaign, "build_r55_cnf", lambda *args, **kwargs: Formula())
    monkeypatch.setattr(campaign, "load_mckay_cores", lambda: [Graph.from_edges(42, [])])
    monkeypatch.setattr(campaign, "rank_k43_split_variables", lambda core: [(0, 1)])
    monkeypatch.setattr(campaign, "write_dimacs", write_empty_formula)
    monkeypatch.setattr(campaign, "verify_boolean_model", lambda formula, values: True)
    monkeypatch.setattr(campaign, "verify_graph", lambda graph: {"valid": True})
    monkeypatch.setattr(campaign, "encode_graph6", lambda graph: b"graph6")
    monkeypatch.setattr(rre.solvers, "_require_distribution_version", lambda *args: None)
    monkeypatch.setattr(rre.proof, "verify_drup", lambda *args, **kwargs: (True, "mock proof accepted"))
    monkeypatch.setattr(
        rre.external_proof,
        "verify_with_drat_trim",
        lambda *args, **kwargs: {"verified": external_verified},
    )
    monkeypatch.setattr(pysat.solvers, "Glucose4", FakeSolver)


def test_k43_runner_accepts_sat_only_after_full_witness_verification(tmp_path, monkeypatch):
    _install_fake_k43_runner(monkeypatch, solver_answer=True)
    result = run_ai_guided_k43(
        tmp_path,
        cube_depth=1,
        conflict_budget_per_cube=10,
        drat_trim_checker="fake-drat-trim",
    )
    assert result["status"] == "sat"
    assert result["cube_count"] == 2
    assert result["completed_cubes"] == 1
    assert result["sat_witness"]["verification"]["valid"] is True
    assert Path(result["sat_witness"]["graph6_path"]).exists()


def test_k43_runner_requires_external_proof_for_every_unsat_cube(tmp_path, monkeypatch):
    _install_fake_k43_runner(monkeypatch, solver_answer=False, external_verified=True)
    result = run_ai_guided_k43(
        tmp_path,
        cube_depth=1,
        conflict_budget_per_cube=10,
        drat_trim_checker="fake-drat-trim",
    )
    assert result["status"] == "unsat"
    assert result["cube_count"] == 2
    assert result["completed_cubes"] == 2
    assert result["all_unsat_proofs_externally_verified"] is True


def test_k43_runner_keeps_global_status_unknown_when_external_proof_fails(tmp_path, monkeypatch):
    _install_fake_k43_runner(monkeypatch, solver_answer=False, external_verified=False)
    result = run_ai_guided_k43(
        tmp_path,
        cube_depth=1,
        conflict_budget_per_cube=10,
        drat_trim_checker="fake-drat-trim",
    )
    assert result["status"] == "unknown"
    assert result["cube_count"] == 2
    assert result["all_unsat_proofs_externally_verified"] is False



def test_k43_runner_can_execute_one_cube_and_writes_full_manifest(tmp_path, monkeypatch):
    import json

    _install_fake_k43_runner(monkeypatch, solver_answer=True)
    result = run_ai_guided_k43(
        tmp_path,
        cube_depth=1,
        conflict_budget_per_cube=10,
        drat_trim_checker="fake-drat-trim",
        cube_indices=[1],
    )
    checkpoint = json.loads((tmp_path / "checkpoint.json").read_text())
    manifest = json.loads((tmp_path / "cube_manifest.json").read_text())

    assert result["selected_cube_indices"] == [1]
    assert list(checkpoint["cubes"]) == ["cube-0001"]
    assert manifest["cube_count"] == 2
    assert [cube["cube_id"] for cube in manifest["cubes"]] == ["cube-0000", "cube-0001"]
    assert Path(tmp_path / "cube-0001" / "witness.graph6").exists()


def test_k43_runner_rejects_cube_index_outside_partition(tmp_path, monkeypatch):
    _install_fake_k43_runner(monkeypatch, solver_answer=True)
    with pytest.raises(ValueError, match="outside"):
        run_ai_guided_k43(
            tmp_path,
            cube_depth=1,
            conflict_budget_per_cube=10,
            drat_trim_checker="fake-drat-trim",
            cube_indices=[2],
        )


def test_k43_checkpoint_records_running_cube_before_solver_call(tmp_path, monkeypatch):
    import json

    import pysat.solvers

    _install_fake_k43_runner(monkeypatch, solver_answer=True)

    class InterruptingSolver:
        def __init__(self, *, with_proof=False):
            pass

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

        def append_formula(self, clauses):
            return None

        def conf_budget(self, budget):
            return None

        def solve_limited(self, *, expect_interrupt=False):
            raise RuntimeError("simulated worker interruption")

    monkeypatch.setattr(pysat.solvers, "Glucose4", InterruptingSolver)
    with pytest.raises(RuntimeError, match="simulated worker interruption"):
        run_ai_guided_k43(
            tmp_path,
            cube_depth=1,
            conflict_budget_per_cube=10,
            drat_trim_checker="fake-drat-trim",
            cube_indices=[0],
        )

    checkpoint = json.loads((tmp_path / "checkpoint.json").read_text())
    record = checkpoint["cubes"]["cube-0000"]
    assert record["status"] == "running"
    assert record["terminal"] is False
    assert record["attempt"] == 1
