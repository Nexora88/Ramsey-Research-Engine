import json
from pathlib import Path

from rre.graph import Graph
from scripts.run_exoo_targeted_repair import enumerate_violations, make_instance


SEEDS = {
    "energy-12": "exoo-same-flips-plus-21-22.json",
    "energy-13": "exoo-same-flips-no-deletion.json",
}


def _load(label: str) -> Graph:
    path = Path("inputs/exoo-pilot") / SEEDS[label]
    data = json.loads(path.read_text(encoding="utf-8"))
    return Graph.from_edges(43, data["red_edges"])


def test_energy_12_seed_violation_union_and_cnf_scope():
    graph = _load("energy-12")
    violations, critical = enumerate_violations(graph)
    formula, clauses, free_edges, fixed = make_instance(graph)
    assert len(violations) == 12
    assert len(critical) == 19
    assert len(free_edges) == 627
    assert len(fixed) == 276
    assert len(clauses) == formula.clause_count + 276


def test_energy_13_seed_violation_union_and_cnf_scope():
    graph = _load("energy-13")
    violations, critical = enumerate_violations(graph)
    formula, clauses, free_edges, fixed = make_instance(graph)
    assert len(violations) == 13
    assert len(critical) == 18
    assert len(free_edges) == 603
    assert len(fixed) == 300
    assert len(clauses) == formula.clause_count + 300


def test_critical_set_covers_every_seed_violation_vertex():
    for label in SEEDS:
        graph = _load(label)
        violations, critical = enumerate_violations(graph)
        critical_set = set(critical)
        assert all(set(item["vertices"]) <= critical_set for item in violations)
