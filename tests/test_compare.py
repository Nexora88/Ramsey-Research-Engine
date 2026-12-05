from __future__ import annotations

from pathlib import Path

from rre.compare import run_comparison


def test_comparison_includes_cvc5_as_fourth_engine(tmp_path, monkeypatch):
    calls = []

    def fake_isolated(command, *, timeout_seconds, output_dir):
        calls.append(command)
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        return {
            "command": command,
            "return_code": 0,
            "timed_out": False,
            "elapsed_seconds": 0.01,
            "peak_rss_bytes_sampled": 1024,
            "reported_status": "sat",
            "normalized_status": "sat",
            "stdout": '{"status":"sat"}',
            "stderr": "",
            "parsed_result": {"status": "sat"},
        }

    monkeypatch.setattr("rre.compare._run_isolated", fake_isolated)
    monkeypatch.setattr("rre.compare.native_available", lambda: False)
    result = run_comparison(5, tmp_path / "compare")
    assert set(result["runs"]) == {"dfs", "sat", "smt", "cvc5"}
    assert len(calls) == 4


def test_comparison_adds_native_dfs_when_extension_is_available(tmp_path, monkeypatch):
    calls = []

    def fake_isolated(command, *, timeout_seconds, output_dir):
        calls.append(command)
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        return {
            "command": command, "return_code": 0, "timed_out": False,
            "elapsed_seconds": 0.01, "peak_rss_bytes_sampled": 1024,
            "reported_status": "budget_exhausted", "normalized_status": "unknown",
            "stdout": '{"status":"budget_exhausted"}', "stderr": "",
            "parsed_result": {"status": "budget_exhausted"},
        }

    monkeypatch.setattr("rre.compare._run_isolated", fake_isolated)
    monkeypatch.setattr("rre.compare.native_available", lambda: True)
    result = run_comparison(43, tmp_path / "compare", dfs_node_limit=50_000_000, native_dfs_node_limit=10_000_000_000)
    assert set(result["runs"]) == {"dfs", "dfs_native", "sat", "smt", "cvc5"}
    native_command = result["runs"]["dfs_native"]["command"]
    assert "search-native" in native_command
    assert "10000000000" in native_command
    assert len(calls) == 5
    assert result["cross_solver_consistent"] is True
