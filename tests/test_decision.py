from __future__ import annotations

import pytest

from rre.decision import build_decision_report


def test_verified_k42_witness_excludes_42():
    report = build_decision_report([
        {"order": 42, "status": "sat", "certificate_verified": True},
    ])
    assert report["verified_bounds"] == {"lower_bound": 43, "upper_bound": 46}
    assert report["exact_value"] is None
    assert report["results"][0]["implication"] == "R(5,5) >= 43"


def test_verified_k43_unsat_with_baseline_proves_43():
    report = build_decision_report([
        {"order": 43, "status": "unsat", "proof_verified": True},
    ])
    assert report["verified_bounds"] == {"lower_bound": 43, "upper_bound": 43}
    assert report["exact_value"] == 43


def test_verified_k43_sat_and_k44_unsat_prove_44():
    report = build_decision_report([
        {"order": 43, "status": "sat", "certificate_verified": True},
        {"order": 44, "status": "unsat", "proof_verified": True},
    ])
    assert report["verified_bounds"] == {"lower_bound": 44, "upper_bound": 44}
    assert report["exact_value"] == 44


def test_unverified_results_and_timeouts_do_not_change_bounds():
    report = build_decision_report([
        {"order": 43, "status": "sat", "certificate_verified": False},
        {"order": 44, "status": "unsat", "proof_verified": False},
        {"order": 45, "status": "timeout"},
    ])
    assert report["verified_bounds"] == {"lower_bound": 43, "upper_bound": 46}
    assert report["exact_value"] is None


def test_verified_contradiction_is_rejected():
    with pytest.raises(ValueError, match="contradictory verified evidence"):
        build_decision_report([
            {"order": 43, "status": "unsat", "proof_verified": True},
            {"order": 43, "status": "sat", "certificate_verified": True},
        ])


def test_decision_report_cli_with_real_json_files(tmp_path):
    import json
    import subprocess
    import sys

    scenarios = [
        (
            "k42-baseline",
            [{"order": 42, "status": "sat", "certificate_verified": True,
              "certificate_sha256": "a" * 64, "run_id": "verified-k42-witness"}],
            {"lower_bound": 43, "upper_bound": 46},
            None,
        ),
        (
            "k43-inconclusive",
            [{"order": 43, "status": "unknown", "run_id": "order-43-research",
              "formula_sha256": "b" * 64}],
            {"lower_bound": 43, "upper_bound": 46},
            None,
        ),
        (
            "exact-43-evidence-path",
            [{"order": 43, "status": "unsat", "proof_verified": True,
              "proof_sha256": "c" * 64, "formula_sha256": "d" * 64,
              "run_id": "hypothetical-verified-k43-proof"}],
            {"lower_bound": 43, "upper_bound": 43},
            43,
        ),
        (
            "exact-44-evidence-path",
            [
                {"order": 43, "status": "sat", "certificate_verified": True,
                 "certificate_sha256": "e" * 64,
                 "run_id": "hypothetical-verified-k43-witness"},
                {"order": 44, "status": "unsat", "proof_verified": True,
                 "proof_sha256": "f" * 64, "formula_sha256": "1" * 64,
                 "run_id": "hypothetical-verified-k44-proof"},
            ],
            {"lower_bound": 44, "upper_bound": 44},
            44,
        ),
    ]

    for name, results, expected_bounds, expected_exact in scenarios:
        input_path = tmp_path / f"{name}.json"
        input_path.write_text(json.dumps({"results": results}), encoding="utf-8")
        completed = subprocess.run(
            [sys.executable, "-m", "rre.cli", "decision-report",
             "--results", str(input_path), "--json"],
            check=True, capture_output=True, text=True,
        )
        report = json.loads(completed.stdout)
        assert report["verified_bounds"] == expected_bounds
        assert report["exact_value"] == expected_exact
        assert len(report["results"]) == len(results)
        for source, output in zip(results, report["results"], strict=True):
            assert output["run_id"] == source.get("run_id")
            assert output["formula_sha256"] == source.get("formula_sha256")
            assert output["certificate_sha256"] == source.get("certificate_sha256")
            assert output["proof_sha256"] == source.get("proof_sha256")
