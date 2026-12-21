from scripts.run_ge_example62_perturbation import conflict_feedback_payload


def test_conflict_feedback_counts_only_added_drup_edge_literals():
    payload = conflict_feedback_payload(
        ["1 -2 0", "d 1 -2 0", "-1 2 0", "0", "c comment"],
        [(0, 1), (0, 2)],
        "a" * 64,
        {"conflicts": 17, "decisions": 23, "propagations": 31},
    )

    assert payload["solver_conflicts"] == 17
    assert payload["learned_clause_count"] == 3
    assert payload["learned_clauses_with_edge_variables"] == 2
    assert [item["weight"] for item in payload["edge_weights"]] == [2, 2]
    assert payload["measurement"].startswith("literal occurrence frequency")
    assert "not an UNSAT core" in payload["semantics"]
