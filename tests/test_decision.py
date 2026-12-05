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
