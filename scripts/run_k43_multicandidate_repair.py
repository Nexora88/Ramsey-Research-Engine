"""Multi-candidate K43 search with bounded hitting-set SAT repairs.

Every repair is candidate-local. SAT witnesses are independently checked;
UNSAT proofs are accepted only after external DRAT-trim verification.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
import time
from collections import Counter
from pathlib import Path
from typing import Any

from pysat.formula import CNF
from pysat.solvers import Glucose4

from rre.external_proof import verify_with_drat_trim
from rre.graph import Graph
from rre.native import native_available, simulated_annealing_k5_native
from rre.verify import verify_graph


def monochromatic_k5s(graph: Graph) -> list[tuple[int, ...]]:
    red = {
        (u, v)
        for u in range(graph.n)
        for v in range(u + 1, graph.n)
        if graph.adjacency[u] & (1 << v)
    }
    violations: list[tuple[int, ...]] = []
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
    hyperedges: list[tuple[int, ...]], *, seed: int
) -> list[int]:
    """Seeded greedy hitting set; every returned set covers every hyperedge."""
    if not hyperedges:
        return []
    rng = random.Random(seed)
    uncovered = set(range(len(hyperedges)))
    selected: set[int] = set()
    while uncovered:
        counts: Counter[int] = Counter()
        for index in uncovered:
            counts.update(hyperedges[index])
        maximum = max(counts.values())
        tied = sorted(
            vertex for vertex, count in counts.items() if count == maximum
        )
        vertex = rng.choice(tied)
        selected.add(vertex)
        uncovered = {
            index for index in uncovered if vertex not in hyperedges[index]
        }
    result = sorted(selected)
    if any(not set(edge).intersection(result) for edge in hyperedges):
        raise RuntimeError("hitting-set construction failed its coverage invariant")
    return result


def movable_edge_count(n: int, movable_vertices: list[int]) -> int:
    movable = set(movable_vertices)
    return sum(
        1
        for u in range(n)
        for v in range(u + 1, n)
        if u in movable or v in movable
    )


def circulant_seed(seed: int) -> Graph:
    rng = random.Random(seed)
    distances = sorted(rng.sample(range(1, 22), rng.randint(7, 13)))
    edges: set[tuple[int, int]] = set()
    for distance in distances:
        for u in range(43):
            v = (u + distance) % 43
            edges.add((min(u, v), max(u, v)))
    return Graph.from_edges(43, sorted(edges))


def best_hitting_set(
    violations: list[tuple[int, ...]], *, trials: int, seed: int,
    min_vertices: int, max_vertices: int,
) -> list[int] | None:
    if not violations:
        return []
    candidates = [
        greedy_hitting_set(violations, seed=seed + offset)
        for offset in range(trials)
    ]
    valid = [
        item for item in candidates
        if min_vertices <= len(item) <= max_vertices
        and all(set(edge).intersection(item) for edge in violations)
    ]
    return min(valid, key=lambda item: (len(item), item)) if valid else None


def build_repair_cnf(
    graph: Graph, movable_vertices: list[int], violations: list[tuple[int, ...]],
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
    edge_to_var = {edge: index for index, edge in enumerate(variable_edges, 1)}

    # The fixed induced subgraph must contain no monochromatic K5.
    fixed_vertices = set(range(graph.n)) - movable
    if any(set(group).issubset(fixed_vertices) for group in violations):
        raise ValueError("movable set is not a valid hitting set")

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
                raise RuntimeError("fixed red K5 escaped hitting-set validation")
            cnf.append(clause)
        if not any(edge in red for edge in fixed):
            clause = [edge_to_var[edge] for edge in variable]
            if not clause:
                raise RuntimeError("fixed blue K5 escaped hitting-set validation")
            cnf.append(clause)

    output_dir.mkdir(parents=True, exist_ok=True)
    cnf.to_file(str(output_dir / "repair.cnf"))
    return cnf, variable_edges, edge_to_var


def load_parent_candidate(path: Path) -> Graph:
    checkpoint = json.loads(path.read_text(encoding="utf-8"))
    edges = checkpoint.get("best_red_edges")
    if not isinstance(edges, list):
        raise TypeError("parent checkpoint best_red_edges must be a list")
    graph = Graph.from_edges(43, [tuple(edge) for edge in edges])
    return graph


def generate_candidates(
    parent: Graph, *, count: int, iterations: int, seed: int
) -> list[tuple[str, Graph, dict[str, Any]]]:
    if not native_available():
        raise RuntimeError("C++20 native extension is required")
    candidates: list[tuple[str, Graph, dict[str, Any]]] = [
        ("archived-best", parent, {"origin": "archived_best"})
    ]
    seen = {parent.digest()}
    for index in range(1, count):
        trial_seed = seed + index - 1
        initial = circulant_seed(trial_seed)
        result = simulated_annealing_k5_native(
            43,
            [tuple(edge) for edge in initial.edges()],
            iterations=iterations,
            seed=trial_seed,
            initial_temperature=4.0,
            cooling_rate=0.9999998,
        )
        graph = Graph.from_edges(
        43, [tuple(edge) for edge in result["best_red_edges"]]
    )
        digest = graph.digest()
        if digest in seen:
            continue
        seen.add(digest)
        candidates.append((
            f"circulant-sa-{index:02d}",
            graph,
            {
                "origin": "circulant_simulated_annealing",
                "seed": trial_seed,
                "iterations_requested": iterations,
                "iterations_run": result.get("iterations_run"),
                "initial_energy": result.get("initial_energy"),
                "native_best_energy": result.get("best_energy"),
            },
        ))
    return candidates


def run_repair(
    graph: Graph, violations: list[tuple[int, ...]], movable: list[int],
    output_dir: Path, checker: Path, conflict_budget: int,
) -> dict[str, Any]:
    cnf, variable_edges, edge_to_var = build_repair_cnf(
        graph, movable, violations, output_dir
    )
    red = {
        (u, v)
        for u in range(graph.n)
        for v in range(u + 1, graph.n)
        if graph.adjacency[u] & (1 << v)
    }
    phases = [
        edge_to_var[edge] if edge in red else -edge_to_var[edge]
        for edge in variable_edges
    ]
    cnf_path = output_dir / "repair.cnf"
    proof_path = output_dir / "repair.drup"
    started = time.monotonic()
    with Glucose4(bootstrap_with=cnf.clauses, with_proof=True) as solver:
        solver.set_phases(phases)
        solver.conf_budget(conflict_budget)
        sat_result = solver.solve_limited(expect_interrupt=True)
        model = solver.get_model() if sat_result is True else None
        proof = solver.get_proof() if sat_result is False else None
    elapsed = time.monotonic() - started

    result: dict[str, Any] = {
        "status": "unknown" if sat_result is None else (
            "sat_candidate" if sat_result else "unsat_unverified"
        ),
        "movable_vertices": movable,
        "movable_vertex_count": len(movable),
        "frozen_vertex_count": graph.n - len(movable),
        "variable_count": len(variable_edges),
        "clause_count": len(cnf.clauses),
        "conflict_budget": conflict_budget,
        "elapsed_seconds": elapsed,
        "cnf_sha256": hashlib.sha256(cnf_path.read_bytes()).hexdigest(),
        "scope": "candidate-specific hitting-set neighbourhood only; not unrestricted K43",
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
        if not verification["valid"]:
            raise RuntimeError("SAT model failed independent RRE graph verification")
        result.update({
            "status": "witness_found",
            "red_edges": candidate.edges(),
            "graph_sha256": candidate.digest(),
            "verification": verification,
        })
    elif proof:
        proof_path.write_text("\n".join(proof) + "\n", encoding="utf-8")
        check = verify_with_drat_trim(
            cnf_path, proof_path, checker, timeout_seconds=3600
        )
        result["proof_check"] = check
        result["status"] = (
            "restricted_neighbourhood_unsat_verified"
            if check.get("verified") else "unsat_unverified"
        )
    return result


def save_checkpoint(path: Path, payload: dict[str, Any]) -> None:
    payload.pop("checkpoint_sha256", None)
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    payload["checkpoint_sha256"] = hashlib.sha256(raw).hexdigest()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    temporary.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--parent-checkpoint", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--drat-trim", type=Path, required=True)
    parser.add_argument("--candidates", type=int, default=12)
    parser.add_argument("--iterations-per-candidate", type=int, default=5_000_000)
    parser.add_argument("--hitting-set-trials", type=int, default=64)
    parser.add_argument("--min-movable-vertices", type=int, default=8)
    parser.add_argument("--max-movable-vertices", type=int, default=18)
    parser.add_argument("--conflict-budget", type=int, default=5_000_000)
    parser.add_argument("--max-repair-attempts", type=int, default=8)
    parser.add_argument("--seed", type=int, default=20261206)
    args = parser.parse_args()
    if (
        args.candidates < 1
        or args.iterations_per_candidate < 1
        or args.hitting_set_trials < 1
        or args.max_repair_attempts < 1
        or args.conflict_budget < 1
    ):
        parser.error("candidate and iteration counts must be positive")
    if not 1 <= args.min_movable_vertices <= args.max_movable_vertices <= 43:
        parser.error("movable-vertex bounds must satisfy 1 <= min <= max <= 43")

    parent = load_parent_candidate(args.parent_checkpoint)
    candidates = generate_candidates(
        parent,
        count=args.candidates,
        iterations=args.iterations_per_candidate,
        seed=args.seed,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    summary: dict[str, Any] = {
        "schema": "rre.k43.multicandidate-hitting-set-repair",
        "schema_version": 1,
        "status": "running",
        "candidate_count_requested": args.candidates,
        "candidate_count_unique": len(candidates),
        "iterations_per_generated_candidate": args.iterations_per_candidate,
        "parent_checkpoint_sha256": hashlib.sha256(
            args.parent_checkpoint.read_bytes()
        ).hexdigest(),
        "conflict_budget_per_repair": args.conflict_budget,
        "max_repair_attempts": args.max_repair_attempts,
        "repair_attempts": 0,
        "hitting_set_trials_per_candidate": args.hitting_set_trials,
        "movable_vertex_range": [
            args.min_movable_vertices, args.max_movable_vertices
        ],
        "candidates": [],
        "interpretation": (
            "Only an independently verified K43 graph is a witness. A verified "
            "UNSAT proof excludes only its candidate-specific hitting-set neighbourhood. "
            "UNKNOWN and budget exhaustion are inconclusive."
        ),
    }
    ranked_candidates = []
    for name, graph, provenance in candidates:
        violations = monochromatic_k5s(graph)
        ranked_candidates.append((len(violations), name, graph, provenance, violations))
    ranked_candidates.sort(
        key=lambda item: (item[0] > 30, item[0], item[1])
    )
    for index, (energy, name, graph, provenance, violations) in enumerate(
        ranked_candidates, start=1
    ):
        item: dict[str, Any] = {
            "candidate": name,
            "graph_sha256": graph.digest(),
            "red_edges": graph.edges(),
            "energy": energy,
            "provenance": provenance,
            "priority_band": "priority" if energy <= 30 else "exploratory",
        }
        if energy == 0:
            verification = verify_graph(graph)
            if not verification["valid"]:
                raise RuntimeError("zero-energy candidate failed independent verification")
            item.update({
                "status": "witness_found",
                "verification": verification,
                "red_edges": graph.edges(),
            })
            summary["candidates"].append(item)
            summary["status"] = "witness_found"
            save_checkpoint(args.checkpoint, summary)
            break

        movable = best_hitting_set(
            violations,
            trials=args.hitting_set_trials,
            seed=args.seed + index * 1000,
            min_vertices=args.min_movable_vertices,
            max_vertices=args.max_movable_vertices,
        )
        if movable is None:
            item.update({
                "status": "no_valid_hitting_set_in_requested_size_range",
                "violation_hyperedges": len(violations),
                "repair_skipped": True,
            })
        elif summary["repair_attempts"] >= args.max_repair_attempts:
            item.update({
                "status": "repair_attempt_cap_reached",
                "violation_hyperedges": len(violations),
                "repair_skipped": True,
            })
        else:
            item["violation_hyperedges"] = len(violations)
            item["movable_vertex_count"] = len(movable)
            item["movable_vertices"] = movable
            item["expected_variable_count"] = movable_edge_count(43, movable)
            repair_dir = args.output_dir / f"candidate-{index:02d}"
            repair = run_repair(
                graph,
                violations,
                movable,
                repair_dir,
                args.drat_trim,
                args.conflict_budget,
            )
            summary["repair_attempts"] += 1
            item["repair"] = repair
            item["status"] = repair["status"]
            if repair["status"] == "witness_found":
                summary["status"] = "witness_found"
        summary["candidates"].append(item)
        save_checkpoint(args.checkpoint, summary)
        if summary["status"] == "witness_found":
            break

    if summary["status"] == "running":
        summary["status"] = "completed_inconclusive"
    save_checkpoint(args.checkpoint, summary)
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
