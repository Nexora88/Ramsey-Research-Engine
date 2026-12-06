"""Exact hitting-set-guided SAT repair for the archived K43 annealing candidate."""
from __future__ import annotations

import argparse
import itertools
import json
import time
from collections import Counter
from pathlib import Path
from typing import Any

from pysat.formula import CNF
from pysat.solvers import Glucose4

from rre.external_proof import verify_with_drat_trim
from rre.graph import Graph
from rre.verify import verify_graph


def monochromatic_k5s(graph: Graph) -> list[tuple[int, ...]]:
    red = {
        (u, v)
        for u in range(graph.n)
        for v in range(u + 1, graph.n)
        if graph.adjacency[u] & (1 << v)
    }
    violations = []
    for group in itertools.combinations(range(graph.n), 5):
        pairs = [
            (group[i], group[j])
            for i in range(5)
            for j in range(i + 1, 5)
        ]
        if all(edge in red for edge in pairs) or all(
            edge not in red for edge in pairs
        ):
            violations.append(group)
    return violations


def greedy_hitting_set(
    hyperedges: list[tuple[int, ...]],
) -> list[int]:
    """Return a deterministic greedy vertex cover of all violation hyperedges."""
    uncovered = set(range(len(hyperedges)))
    selected: list[int] = []
    while uncovered:
        counts: Counter[int] = Counter()
        for index in uncovered:
            counts.update(hyperedges[index])
        if not counts:
            raise RuntimeError("non-empty uncovered set has no incident vertices")
        vertex = min(counts, key=lambda item: (-counts[item], item))
        selected.append(vertex)
        uncovered = {
            index for index in uncovered if vertex not in hyperedges[index]
        }
    return sorted(selected)


def build_repair_cnf(
    graph: Graph,
    movable_vertices: list[int],
    violations: list[tuple[int, ...]],
    output_dir: Path,
) -> tuple[CNF, list[tuple[int, int]], dict[tuple[int, int], int]]:
    red = {
        (u, v)
        for u in range(graph.n)
        for v in range(u + 1, graph.n)
        if graph.adjacency[u] & (1 << v)
    }
    movable = set(movable_vertices)
    variable_edges = [
        (u, v)
        for u in range(graph.n)
        for v in range(u + 1, graph.n)
        if u in movable or v in movable
    ]
    frequency: Counter[tuple[int, int]] = Counter()
    for group in violations:
        for i in range(5):
            for j in range(i + 1, 5):
                frequency[(group[i], group[j])] += 1
    variable_edges.sort(key=lambda edge: (-frequency[edge], edge))
    edge_to_var = {
        edge: index for index, edge in enumerate(variable_edges, start=1)
    }

    cnf = CNF()
    for group in itertools.combinations(range(graph.n), 5):
        pairs = [
            (group[i], group[j])
            for i in range(5)
            for j in range(i + 1, 5)
        ]
        fixed = [edge for edge in pairs if edge not in edge_to_var]
        variable = [edge for edge in pairs if edge in edge_to_var]
        if not any(edge not in red for edge in fixed):
            clause = [-edge_to_var[edge] for edge in variable]
            if not clause:
                raise RuntimeError("fixed red K5 escaped the hitting-set invariant")
            cnf.append(clause)
        if not any(edge in red for edge in fixed):
            clause = [edge_to_var[edge] for edge in variable]
            if not clause:
                raise RuntimeError("fixed blue K5 escaped the hitting-set invariant")
            cnf.append(clause)

    output_dir.mkdir(parents=True, exist_ok=True)
    cnf.to_file(str(output_dir / "hitting-set-repair.cnf"))
    return cnf, variable_edges, edge_to_var


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-checkpoint", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--drat-trim", type=Path, required=True)
    parser.add_argument("--conflict-budget", type=int, default=100_000_000)
    args = parser.parse_args()

    checkpoint = json.loads(args.candidate_checkpoint.read_text(encoding="utf-8"))
    edges = [tuple(edge) for edge in checkpoint["best_red_edges"]]
    graph = Graph.from_edges(43, edges)
    violations = monochromatic_k5s(graph)
    energy = len(violations)
    if energy == 0:
        verification = verify_graph(graph)
        if not verification["valid"]:
            raise RuntimeError("zero-energy archived candidate failed independent verification")
        result = {"status": "witness_found", "red_edges": graph.edges(),
                  "graph_sha256": graph.digest(), "verification": verification}
        args.output_dir.mkdir(parents=True, exist_ok=True)
        (args.output_dir / "result.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
        return

    movable = greedy_hitting_set(violations)
    if any(not set(group).intersection(movable) for group in violations):
        raise RuntimeError("greedy hitting set failed to cover a monochromatic K5")
    fixed_vertices = set(range(43)) - set(movable)
    fixed_violations = [
        group for group in violations if set(group).issubset(fixed_vertices)
    ]
    if fixed_violations:
        raise RuntimeError("frozen induced subgraph is not K5-free")

    cnf, variable_edges, edge_to_var = build_repair_cnf(
        graph, movable, violations, args.output_dir
    )
    red = {tuple(edge) for edge in graph.edges()}
    phases = [
        edge_to_var[edge] if edge in red else -edge_to_var[edge]
        for edge in variable_edges
    ]
    started = time.monotonic()
    proof_path = args.output_dir / "hitting-set-repair.drup"
    with Glucose4(bootstrap_with=cnf.clauses, with_proof=True) as solver:
        solver.set_phases(phases)
        solver.conf_budget(args.conflict_budget)
        sat_result = solver.solve_limited(expect_interrupt=True)
        model = solver.get_model() if sat_result is True else None
        proof = solver.get_proof() if sat_result is False else None
    elapsed = time.monotonic() - started

    result: dict[str, Any] = {
        "status": "unknown" if sat_result is None else (
            "sat_candidate" if sat_result else "unsat_unverified"
        ),
        "vertices": 43,
        "initial_energy": energy,
        "violation_hyperedges": len(violations),
        "movable_vertices": movable,
        "movable_vertex_count": len(movable),
        "frozen_vertex_count": len(fixed_vertices),
        "variable_count": len(variable_edges),
        "clause_count": len(cnf.clauses),
        "conflict_budget": args.conflict_budget,
        "elapsed_seconds": elapsed,
        "cnf_sha256": __import__("hashlib").sha256(
            (args.output_dir / "hitting-set-repair.cnf").read_bytes()
        ).hexdigest(),
        "scope": "only the candidate-specific hitting-set neighbourhood; not unrestricted K43",
    }
    if model is not None:
        assignment = {abs(lit): lit > 0 for lit in model}
        repaired = {edge for edge in red if edge not in edge_to_var}
        repaired.update(
            edge for edge, variable in edge_to_var.items()
            if assignment.get(variable, False)
        )
        candidate = Graph.from_edges(43, sorted(repaired))
        verification = verify_graph(candidate)
        result.update({
            "status": "witness_found" if verification["valid"] else "invalid_sat_model",
            "red_edges": candidate.edges(),
            "graph_sha256": candidate.digest(),
            "verification": verification,
        })
        if not verification["valid"]:
            raise RuntimeError("SAT repair model failed independent graph verification")
    elif proof:
        proof_path.write_text("\n".join(proof) + "\n", encoding="utf-8")
        proof_check = verify_with_drat_trim(
            args.output_dir / "hitting-set-repair.cnf",
            proof_path,
            args.drat_trim,
            timeout_seconds=3600,
        )
        result["proof_check"] = proof_check
        result["status"] = (
            "restricted_neighbourhood_unsat_verified"
            if proof_check.get("verified") else "unsat_unverified"
        )

    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "result.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
