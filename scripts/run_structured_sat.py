"""Run actual Glucose4 SAT/DRAT experiments for structured K43/K44 models."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import time
from itertools import combinations
from pathlib import Path
from typing import Any

from rre.graph import Graph
from rre.structured_models import (
    partially_relaxed_two_block_variable_map,
    three_block_variable_map,
)
from rre.verify import verify_graph


def model_definition(name: str):
    if name == "three-block-k43":
        return 43, three_block_variable_map((15, 14, 14)), {
            "family": "three-block cyclic intra-block",
            "block_sizes": [15, 14, 14],
        }
    if name == "three-block-k44":
        return 44, three_block_variable_map((15, 15, 14)), {
            "family": "three-block cyclic intra-block",
            "block_sizes": [15, 15, 14],
        }
    if name == "relaxed-two-block-k44":
        relaxed = {
            (u, 22 + ((u + offset) % 22))
            for u in range(22)
            for offset in (0, 1)
        }
        return 44, partially_relaxed_two_block_variable_map(22, relaxed), {
            "family": "two-block circulant with two released cross-block offset orbits",
            "block_size": 22,
            "relaxed_edge_count": len(relaxed),
            "relaxed_edges": [list(edge) for edge in sorted(relaxed)],
            "scope": "all other edge variables retain the two-block orbit map",
        }
    raise ValueError(f"unknown model: {name}")


def run(name: str, output_dir: Path, conflict_budget: int, timeout_seconds: int,
        drat_trim: Path) -> dict[str, Any]:
    from pysat.solvers import Solver

    n, (edge_vars, metadata), definition = model_definition(name)
    variables = max(edge_vars.values())
    five_sets = n * (n - 1) * (n - 2) * (n - 3) * (n - 4) // 120
    clause_count = 2 * five_sets + 1  # colour-complement representative
    output_dir.mkdir(parents=True, exist_ok=True)
    cnf_path = output_dir / f"{name}.cnf"
    digest = hashlib.sha256()
    solver = Solver(name="g4", with_proof=True)
    started = time.perf_counter()
    try:
        with cnf_path.open("w", encoding="ascii", newline="\n") as stream:
            header = f"p cnf {variables} {clause_count}\n"
            stream.write(header)
            digest.update(header.encode("ascii"))
            for five in combinations(range(n), 5):
                vars_for_five = [
                    edge_vars[edge] for edge in combinations(five, 2)
                ]
                clauses = (
                    list(dict.fromkeys(-v for v in vars_for_five)),
                    list(dict.fromkeys(vars_for_five)),
                )
                for clause in clauses:
                    line = " ".join(map(str, clause)) + " 0\n"
                    stream.write(line)
                    digest.update(line.encode("ascii"))
                    solver.add_clause(clause)
            stream.write("-1 0\n")
            digest.update(b"-1 0\n")
            solver.add_clause([-1])

        build_seconds = time.perf_counter() - started
        solver.conf_budget(conflict_budget)
        solve_started = time.perf_counter()
        try:
            answer = solver.solve_limited()
            solve_seconds = time.perf_counter() - solve_started
            if answer is True:
                status = "SAT"
            elif answer is False:
                status = "UNSAT"
            else:
                status = "UNKNOWN"
        except KeyboardInterrupt:
            answer = None
            solve_seconds = time.perf_counter() - solve_started
            status = "UNKNOWN"

        stats = solver.accum_stats()
        record: dict[str, Any] = {
            "schema": "rre.structured-sat-experiment",
            "schema_version": 1,
            "model": name,
            "definition": definition,
            "model_metadata": metadata,
            "vertices": n,
            "variables": variables,
            "five_sets": five_sets,
            "clauses": clause_count,
            "cnf_sha256": digest.hexdigest(),
            "build_seconds": build_seconds,
            "solver": "Glucose4",
            "solver_status": status,
            "solve_seconds": solve_seconds,
            "conflict_budget": conflict_budget,
            "solver_stats": stats,
            "proof": None,
            "witness": None,
            "scope": "restricted structured family only; no global Ramsey conclusion",
        }
        if status == "SAT":
            model = solver.get_model() or []
            true_vars = {lit for lit in model if lit > 0}
            red_edges = [
                [u, v] for (u, v), var in edge_vars.items() if var in true_vars
            ]
            graph = Graph.from_edges(n, red_edges)
            verification = verify_graph(graph)
            record["witness"] = {
                "graph_sha256": graph.digest(),
                "red_edges": red_edges,
                "verification": verification,
                "witness_verified": bool(verification["valid"]),
            }
            (output_dir / "witness.json").write_text(
                json.dumps(record["witness"], indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            if not verification["valid"]:
                record["solver_status"] = "INVALID_MODEL"
        elif status == "UNSAT":
            proof_lines = solver.get_proof()
            proof_path = output_dir / f"{name}.drup"
            if proof_lines:
                proof_path.write_text("\n".join(proof_lines) + "\n", encoding="ascii")
                proof_started = time.perf_counter()
                check = subprocess.run(
                    [str(drat_trim), str(cnf_path), str(proof_path)],
                    capture_output=True,
                    text=True,
                    timeout=timeout_seconds,
                    check=False,
                )
                proof_status = "VERIFIED" if check.returncode == 0 and "s VERIFIED" in check.stdout else "FAILED"
                record["proof"] = {
                    "status": proof_status,
                    "sha256": hashlib.sha256(proof_path.read_bytes()).hexdigest(),
                    "bytes": proof_path.stat().st_size,
                    "checker": "DRAT-trim",
                    "checker_stdout": check.stdout,
                    "checker_stderr": check.stderr,
                    "elapsed_seconds": time.perf_counter() - proof_started,
                }
            else:
                record["proof"] = {"status": "NOT_EXPORTED", "reason": "solver returned no DRUP proof"}
        return record
    finally:
        solver.delete()
        record_path = output_dir / "summary.json"
        if "record" in locals():
            record["elapsed_total_seconds"] = time.perf_counter() - started
            record["artifact_hashes"] = {
                p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                for p in sorted(output_dir.iterdir()) if p.is_file() and p.name != "summary.json"
            }
            record_path.write_text(
                json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8"
            )
            print(json.dumps(record, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True,
                        choices=["three-block-k43", "three-block-k44", "relaxed-two-block-k44"])
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--conflict-budget", type=int, default=1_000_000)
    parser.add_argument("--timeout-seconds", type=int, default=21600)
    parser.add_argument("--drat-trim", type=Path, required=True)
    args = parser.parse_args()
    run(args.model, args.output_dir, args.conflict_budget, args.timeout_seconds, args.drat_trim)


if __name__ == "__main__":
    main()
