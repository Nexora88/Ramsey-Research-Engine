"""Restartable K43 local-search plus exact partial-SAT repair campaign."""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
import time
from pathlib import Path
from typing import Any

from pysat.formula import CNF
from pysat.solvers import Glucose4

from rre.external_proof import verify_with_drat_trim
from rre.graph import Graph
from rre.native import native_available, simulated_annealing_k5_native
from rre.verify import verify_graph


def digest(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def save_checkpoint(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = {**payload, "sha256": digest(payload)}
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(body, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def load_parent_checkpoint(directory: Path) -> str:
    checkpoint_path = directory / "campaign.checkpoint.json"
    manifest_path = directory / "campaign.manifest.json"
    if not checkpoint_path.is_file() or not manifest_path.is_file():
        raise FileNotFoundError("the archived K43 campaign checkpoint and manifest are required")
    checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
    supplied = checkpoint.pop("sha256", None)
    if supplied != digest(checkpoint):
        raise ValueError("parent campaign checkpoint SHA-256 mismatch")
    completed = checkpoint.get("completed", {})
    record = completed.get("43")
    if not isinstance(record, dict):
        raise TypeError("parent checkpoint completed order-43 record must be a mapping")
    statuses = record.get("engine_statuses", {})
    checks = record.get("proof_checks", {})
    has_verified_proof = any(
        isinstance(item, dict) and item.get("verified") is True
        for item in checks.values()
    )
    if any(value == "sat" for value in statuses.values()) or has_verified_proof:
        raise ValueError("parent K43 campaign is not an inconclusive-only checkpoint")
    relative = Path(record["manifest_path"])
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("parent comparison manifest path is unsafe")
    comparison = directory / relative
    if not comparison.is_file():
        raise FileNotFoundError("parent comparison manifest is missing")
    actual = hashlib.sha256(comparison.read_bytes()).hexdigest()
    if actual != record["manifest_sha256"]:
        raise ValueError("parent comparison manifest hash mismatch")
    return supplied


def circulant_seed(seed: int) -> Graph:
    rng = random.Random(seed)
    distances = sorted(rng.sample(range(1, 22), rng.randint(7, 13)))
    edges: set[tuple[int, int]] = set()
    for distance in distances:
        for u in range(43):
            v = (u + distance) % 43
            edges.add((min(u, v), max(u, v)))
    return Graph.from_edges(43, sorted(edges))


def violation_union(graph: Graph) -> tuple[set[int], dict[tuple[int, int], int]]:
    red = {(u, v) for u in range(43) for v in range(u + 1, 43)
           if graph.adjacency[u] & (1 << v)}
    vertices: set[int] = set()
    edge_frequency: dict[tuple[int, int], int] = {}
    for group in itertools.combinations(range(43), 5):
        pairs = [(group[i], group[j]) for i in range(5) for j in range(i + 1, 5)]
        red_k5 = all(edge in red for edge in pairs)
        blue_k5 = all(edge not in red for edge in pairs)
        if red_k5 or blue_k5:
            vertices.update(group)
            for edge in pairs:
                edge_frequency[edge] = edge_frequency.get(edge, 0) + 1
    return vertices, edge_frequency


def partial_repair(
    graph: Graph,
    violating_vertices: set[int],
    edge_frequency: dict[tuple[int, int], int],
    output: Path,
    checker: Path,
    conflict_budget: int,
) -> dict[str, Any]:
    red = {(u, v) for u in range(43) for v in range(u + 1, 43)
           if graph.adjacency[u] & (1 << v)}
    variable_edges = [
        (u, v) for u in range(43) for v in range(u + 1, 43)
        if u in violating_vertices or v in violating_vertices
    ]
    variable_edges.sort(key=lambda edge: (-edge_frequency.get(edge, 0), edge))
    edge_to_var = {edge: index for index, edge in enumerate(variable_edges, start=1)}
    cnf = CNF()
    for group in itertools.combinations(range(43), 5):
        pairs = [(group[i], group[j]) for i in range(5) for j in range(i + 1, 5)]
        fixed = [edge for edge in pairs if edge not in edge_to_var]
        if not any(edge not in red for edge in fixed):
            clause = [-edge_to_var[edge] for edge in pairs if edge in edge_to_var]
            if not clause:
                raise RuntimeError("fixed red K5 contradicts the violation-union invariant")
            cnf.append(clause)
        if not any(edge in red for edge in fixed):
            clause = [edge_to_var[edge] for edge in pairs if edge in edge_to_var]
            if not clause:
                raise RuntimeError("fixed blue K5 contradicts the violation-union invariant")
            cnf.append(clause)

    output.mkdir(parents=True, exist_ok=True)
    cnf_path = output / "partial-repair.cnf"
    proof_path = output / "partial-repair.drup"
    cnf.to_file(str(cnf_path))
    phases = [
        edge_to_var[edge] if edge in red else -edge_to_var[edge]
        for edge in variable_edges
    ]
    started = time.monotonic()
    with Glucose4(bootstrap_with=cnf.clauses, with_proof=True) as solver:
        solver.set_phases(phases)
        solver.conf_budget(conflict_budget)
        result = solver.solve_limited(expect_interrupt=True)
        model = solver.get_model() if result is True else None
        proof = solver.get_proof() if result is False else None
    elapsed = time.monotonic() - started
    base = {
        "status": "unknown" if result is None else ("sat" if result else "unsat"),
        "variables": len(variable_edges),
        "clauses": len(cnf.clauses),
        "violating_vertices": sorted(violating_vertices),
        "variable_order": "descending violation-edge frequency, then lexicographic",
        "phase_selection": "initial candidate assignment",
        "conflict_budget": conflict_budget,
        "elapsed_seconds": elapsed,
        "cnf_sha256": hashlib.sha256(cnf_path.read_bytes()).hexdigest(),
        "scope": "only this candidate's violation-union neighborhood; not unrestricted K43",
    }
    if model is not None:
        assignment = {abs(lit): lit > 0 for lit in model}
        repaired = {edge for edge in red if edge not in edge_to_var}
        repaired.update(edge for edge, variable in edge_to_var.items()
                        if assignment.get(variable, False))
        candidate = Graph.from_edges(43, sorted(repaired))
        verification = verify_graph(candidate)
        if not verification["valid"]:
            raise RuntimeError("SAT repair model failed independent graph verification")
        record = {
            **base,
            "status": "witness_found",
            "witness_verified": True,
            "graph_sha256": candidate.digest(),
            "red_edges": candidate.edges(),
            "verification": verification,
        }
        (output / "repair-result.json").write_text(
            json.dumps(record, indent=2) + "\n", encoding="utf-8"
        )
        return record
    if proof:
        proof_path.write_text("\n".join(proof) + "\n", encoding="utf-8")
        check = verify_with_drat_trim(cnf_path, proof_path, checker, timeout_seconds=3600)
        base["proof_check"] = check
        base["proof_verified"] = bool(check["verified"])
        if check["verified"]:
            base["status"] = "restricted_neighborhood_unsat_verified"
    return base


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--parent-campaign-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--drat-trim", type=Path, required=True)
    parser.add_argument("--attempts", type=int, default=100)
    parser.add_argument("--iterations", type=int, default=5_000_000)
    parser.add_argument("--sat-conflict-budget", type=int, default=100_000_000)
    parser.add_argument("--max-repair-vertices", type=int, default=18)
    parser.add_argument("--max-repair-attempts", type=int, default=8)
    parser.add_argument("--time-budget-seconds", type=int, default=19_800)
    parser.add_argument("--seed", type=int, default=20261205)
    args = parser.parse_args()
    if not native_available():
        raise RuntimeError("C++20 native extension is required for this campaign")
    if args.attempts < 1 or args.iterations < 1 or args.time_budget_seconds < 1:
        parser.error("attempts, iterations and time budget must be positive")

    parent_hash = load_parent_checkpoint(args.parent_campaign_dir)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    state = {
        "schema": "rre.k43-intensive-local-sat",
        "schema_version": 1,
        "parent_campaign_checkpoint_sha256": parent_hash,
        "source_revision": __import__("os").environ.get("GITHUB_SHA"),
        "attempts_completed": 0,
        "repair_attempts": 0,
        "best_energy": None,
        "best_red_edges": None,
        "history": [],
        "status": "running",
    }
    if args.checkpoint.is_file():
        old = json.loads(args.checkpoint.read_text(encoding="utf-8"))
        supplied = old.pop("sha256", None)
        if supplied != digest(old):
            raise ValueError("intensive checkpoint SHA-256 mismatch")
        if old.get("parent_campaign_checkpoint_sha256") != parent_hash:
            raise ValueError("intensive checkpoint belongs to a different parent campaign")
        state = old

    started = time.monotonic()
    while state["attempts_completed"] < args.attempts:
        if time.monotonic() - started >= args.time_budget_seconds:
            state["status"] = "budget_exhausted"
            break
        attempt = state["attempts_completed"] + 1
        if state["best_red_edges"] is None:
            initial = circulant_seed(args.seed + attempt - 1)
        else:
            initial = Graph.from_edges(43, state["best_red_edges"])
        result = simulated_annealing_k5_native(
            43, [tuple(edge) for edge in initial.edges()],
            iterations=args.iterations, seed=args.seed + attempt - 1,
            initial_temperature=4.0, cooling_rate=0.9999998,
        )
        best_edges = [list(edge) for edge in result["best_red_edges"]]
        energy = int(result["best_energy"])
        if state["best_energy"] is None or energy < state["best_energy"]:
            state["best_energy"] = energy
            state["best_red_edges"] = best_edges
        item: dict[str, Any] = {
            "attempt": attempt,
            "seed": args.seed + attempt - 1,
            "iterations": result["iterations_run"],
            "initial_energy": result["initial_energy"],
            "best_energy": energy,
            "graph_sha256": Graph.from_edges(43, best_edges).digest(),
            "witness_verified": result.get("witness_verified"),
        }
        if energy == 0:
            item["verification"] = result.get("verification")
            state["history"].append(item)
            state["attempts_completed"] = attempt
            state["status"] = "witness_found"
            save_checkpoint(args.checkpoint, state)
            (args.output_dir / "witness.json").write_text(
                json.dumps({"red_edges": best_edges, "verification": result["verification"],
                            "graph_sha256": item["graph_sha256"]}, indent=2) + "\n",
                encoding="utf-8",
            )
            break

        if energy <= 500 and state["repair_attempts"] < args.max_repair_attempts:
            candidate = Graph.from_edges(43, best_edges)
            violation_vertices, frequencies = violation_union(candidate)
            item["violation_union_size"] = len(violation_vertices)
            if 0 < len(violation_vertices) <= args.max_repair_vertices:
                repair_dir = args.output_dir / f"repair-{state['repair_attempts'] + 1:02d}"
                repair = partial_repair(
                    candidate, violation_vertices, frequencies, repair_dir,
                    args.drat_trim, args.sat_conflict_budget,
                )
                item["partial_sat_repair"] = repair
                state["repair_attempts"] += 1
                if repair["status"] == "witness_found":
                    state["best_energy"] = 0
                    state["best_red_edges"] = repair.get("red_edges", best_edges)
                    state["history"].append(item)
                    state["attempts_completed"] = attempt
                    state["status"] = "witness_found"
                    save_checkpoint(args.checkpoint, state)
                    break
        state["history"].append(item)
        state["attempts_completed"] = attempt
        state["status"] = "running"
        save_checkpoint(args.checkpoint, state)

    if state["status"] == "running":
        state["status"] = (
            "attempt_budget_exhausted"
            if state["attempts_completed"] >= args.attempts else "budget_exhausted"
        )
    save_checkpoint(args.checkpoint, state)
    summary = {
        "status": state["status"],
        "attempts_completed": state["attempts_completed"],
        "repair_attempts": state["repair_attempts"],
        "best_energy": state["best_energy"],
        "parent_campaign_checkpoint_sha256": parent_hash,
        "interpretation": (
            "Only a separately verified zero-energy graph is a witness. "
            "A verified UNSAT repair proof excludes only the fixed candidate's "
            "violation-union neighborhood. Time/budget exhaustion and UNKNOWN "
            "are inconclusive and do not alter Ramsey bounds."
        ),
    }
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
