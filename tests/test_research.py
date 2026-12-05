from __future__ import annotations

import json
from pathlib import Path

import pytest

from rre.research import run_research_campaign


def _fake_comparison(vertices, output_dir, **kwargs):
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    manifest = directory / "comparison.manifest.json"
    manifest.write_text(json.dumps({"vertices": vertices, "parameters": kwargs}), encoding="utf-8")
    return {
        "manifest_path": str(manifest),
        "cross_solver_consistent": True,
        "runs": {
            "dfs": {"normalized_status": "sat"},
            "sat": {"normalized_status": "sat"},
            "smt": {"normalized_status": "sat"},
            "cvc5": {"normalized_status": "sat"},
        },
    }


def test_campaign_runs_each_order_and_is_resumable(tmp_path, monkeypatch):
    calls = []

    def fake(vertices, output_dir, **kwargs):
        calls.append(vertices)
        return _fake_comparison(vertices, output_dir, **kwargs)

    monkeypatch.setattr("rre.research.run_comparison", fake)
    output = tmp_path / "campaign"
    first = run_research_campaign((43, 44), output)
    assert first["status"] == "complete"
    assert calls == [43, 44]
    assert set(first["completed"]) == {"43", "44"}
    assert (output / "campaign.manifest.json").is_file()

    resumed = run_research_campaign((43, 44), output, resume=True)
    assert resumed["status"] == "complete"
    assert calls == [43, 44]


def test_campaign_rejects_tampered_completed_manifest(tmp_path, monkeypatch):
    monkeypatch.setattr("rre.research.run_comparison", _fake_comparison)
    output = tmp_path / "campaign"
    run_research_campaign((43,), output)
    record = json.loads((output / "campaign.checkpoint.json").read_text())["completed"]["43"]
    manifest = output / record["manifest_path"]
    manifest.write_text("tampered", encoding="utf-8")
    with pytest.raises(ValueError, match="manifest hash mismatch"):
        run_research_campaign((43,), output, resume=True)


def test_campaign_retries_failed_order_without_discarding_prior_success(tmp_path, monkeypatch):
    attempts = {43: 0, 44: 0}

    def flaky(vertices, output_dir, **kwargs):
        attempts[vertices] += 1
        if vertices == 43 and attempts[vertices] == 1:
            raise RuntimeError("simulated interruption")
        return _fake_comparison(vertices, output_dir, **kwargs)

    monkeypatch.setattr("rre.research.run_comparison", flaky)
    output = tmp_path / "campaign"
    first = run_research_campaign((43, 44), output)
    assert first["status"] == "partial"
    assert set(first["completed"]) == {"44"}
    assert "43" in first["errors"]

    second = run_research_campaign((43, 44), output, resume=True)
    assert second["status"] == "complete"
    assert attempts == {43: 2, 44: 1}
    assert "43" not in second["errors"]


def test_campaign_validates_orders_and_configuration(tmp_path):
    with pytest.raises(ValueError, match="selected from"):
        run_research_campaign((42,), tmp_path / "invalid")
    with pytest.raises(ValueError, match="unique"):
        run_research_campaign((43, 43), tmp_path / "duplicate")


def test_campaign_checkpoint_is_bound_to_source_revision(tmp_path, monkeypatch):
    monkeypatch.setattr("rre.research.run_comparison", _fake_comparison)
    output = tmp_path / "campaign"
    run_research_campaign((43,), output)
    monkeypatch.setattr("rre.research._source_revision", lambda: "different-revision")
    with pytest.raises(ValueError, match="rre_source_revision"):
        run_research_campaign((43,), output, resume=True)
