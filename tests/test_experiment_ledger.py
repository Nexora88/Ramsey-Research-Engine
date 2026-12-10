from rre.experiment_ledger import ExperimentLedger, experiment_id


def identity(budget, edges=None, source="a" * 64):
    return experiment_id(
        canonical_graph_sha256="c" * 64,
        canonical_order=5,
        formula_sha256="b" * 64,
        canonical_movable_edges=edges or [[0, 4], [1, 4]],
        solver="glucose4",
        solver_version="1.8.dev24",
        budget=budget,
        source_graph_sha256=source,
    )


def test_isomorphic_source_labels_share_canonical_experiment_identity():
    assert identity({"conflicts": 1000}, source="a" * 64) == identity(
        {"conflicts": 1000}, source="d" * 64
    )


def test_canonical_movable_edges_are_part_of_experiment_identity():
    assert identity({"conflicts": 1000}) != identity(
        {"conflicts": 1000}, edges=[[2, 4], [3, 4]]
    )


def test_movable_edges_must_be_normalized_canonical_coordinates():
    try:
        identity({"conflicts": 1000}, edges=[[4, 0]])
    except ValueError as exc:
        assert "canonical endpoint pairs" in str(exc)
    else:
        raise AssertionError("noncanonical edge coordinates must be rejected")


def test_unknown_does_not_suppress_higher_budget_retry(tmp_path):
    ledger = ExperimentLedger(tmp_path / "runs.jsonl")
    first = identity({"conflicts": 1000})
    second = identity({"conflicts": 10000})
    ledger.append({"experiment_id": first, "status": "UNKNOWN"})
    assert not ledger.is_complete(first)
    assert first != second
    assert not ledger.is_complete(second)


def test_only_proof_backed_enumeration_is_terminal(tmp_path):
    ledger = ExperimentLedger(tmp_path / "runs.jsonl")
    key = identity({"conflicts": 1000})
    ledger.append({"experiment_id": key, "status": "ENUMERATION_EXHAUSTIVE_UNVERIFIED"})
    assert not ledger.is_complete(key)
    ledger.append({
        "experiment_id": key,
        "status": "MODEL_ENUMERATION_EXHAUSTIVE_PROOF_VERIFIED",
    })
    assert ledger.is_complete(key)
    assert ledger.completed_record(key)["status"] == "MODEL_ENUMERATION_EXHAUSTIVE_PROOF_VERIFIED"


def test_corrupt_ledger_is_not_silently_ignored(tmp_path):
    path = tmp_path / "runs.jsonl"
    path.write_text("{broken\n", encoding="utf-8")
    try:
        ExperimentLedger(path).records()
    except ValueError as exc:
        assert "corrupt ledger" in str(exc)
    else:
        raise AssertionError("corrupt ledger must be reported")
