from rre.experiment_ledger import ExperimentLedger, experiment_id


def identity(budget):
    return experiment_id(
        source_graph_sha256="a" * 64,
        canonical_graph_sha256="c" * 64,
        formula_sha256="b" * 64,
        movable_edges=[[0, 4], [1, 4]],
        solver="glucose4",
        solver_version="1.0",
        budget=budget,
    )


def test_unknown_does_not_suppress_higher_budget_retry(tmp_path):
    ledger = ExperimentLedger(tmp_path / "runs.jsonl")
    first = identity({"conflicts": 1000})
    second = identity({"conflicts": 10000})
    ledger.append({"experiment_id": first, "status": "UNKNOWN"})
    assert not ledger.is_complete(first)
    assert first != second
    assert not ledger.is_complete(second)


def test_verified_terminal_results_are_skipped(tmp_path):
    ledger = ExperimentLedger(tmp_path / "runs.jsonl")
    key = identity({"conflicts": 1000})
    ledger.append({"experiment_id": key, "status": "UNSAT_PROOF_VERIFIED"})
    assert ledger.is_complete(key)


def test_corrupt_ledger_is_not_silently_ignored(tmp_path):
    path = tmp_path / "runs.jsonl"
    path.write_text("{broken\n", encoding="utf-8")
    try:
        ExperimentLedger(path).records()
    except ValueError as exc:
        assert "corrupt ledger" in str(exc)
    else:
        raise AssertionError("corrupt ledger must be reported")
