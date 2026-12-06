"""Run Glucose4, CaDiCaL 1.9.5 and Kissat 4.0.4 on one identical R(5,5) CNF."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import time
from importlib import metadata
from pathlib import Path
from typing import Any

from pysat.solvers import Solver

from rre.sat import build_r55_cnf, verify_boolean_model, write_dimacs


SOLVERS = ("glucose4", "cadical195", "kissat404")


def run_benchmark(vertices: int, output_dir: Path) -> dict[str, Any]:
    if type(vertices) is not int or vertices < 5:
        raise ValueError("vertices must be an integer >= 5")
    output_dir.mkdir(parents=True, exist_ok=True)
    formula = build_r55_cnf(vertices, symmetry_breaking=False)
    clauses = list(formula.clauses)
    dimacs_path = output_dir / f"r55-k{vertices}-unrestricted.cnf"
    with dimacs_path.open("w", encoding="utf-8", newline="\n") as stream:
        write_dimacs(formula, stream)
    cnf_hash = hashlib.sha256(dimacs_path.read_bytes()).hexdigest()
    results: list[dict[str, Any]] = []

    for name in SOLVERS:
        started = time.perf_counter()
        record: dict[str, Any] = {
            "solver": name,
            "status": "not_started",
            "cnf_sha256": cnf_hash,
            "variables": formula.variable_count,
            "clauses": formula.clause_count,
        }
        try:
            with Solver(name=name, bootstrap_with=clauses) as solver:
                answer = solver.solve()
                elapsed = time.perf_counter() - started
                record["elapsed_seconds"] = elapsed
                record["status"] = "sat" if answer is True else (
                    "unsat_uncertified" if answer is False else "unknown"
                )
                try:
                    record["statistics"] = solver.accum_stats()
                except (AttributeError, NotImplementedError):
                    record["statistics"] = None
                if answer is True:
                    model = solver.get_model()
                    if model is None:
                        raise RuntimeError(f"{name} returned SAT without a model")
                    assignment = {
                        abs(literal): literal > 0
                        for literal in model
                        if abs(literal) <= formula.variable_count
                    }
                    verified = (
                        len(assignment) == formula.variable_count
                        and verify_boolean_model(formula, assignment)
                    )
                    record["model_verified"] = verified
                    if not verified:
                        raise RuntimeError(
                            f"{name} SAT model failed independent CNF verification"
                        )
                    model_path = output_dir / f"{name}.model.json"
                    model_path.write_text(
                        json.dumps(
                            {str(key): value for key, value in assignment.items()},
                            sort_keys=True,
                            indent=2,
                        ) + "\n",
                        encoding="utf-8",
                    )
                    record["model_path"] = model_path.name
                elif answer is False:
                    try:
                        proof = solver.get_proof()
                    except (AttributeError, NotImplementedError):
                        proof = None
                    if proof:
                        proof_path = output_dir / f"{name}.drup"
                        proof_path.write_text("\n".join(proof) + "\n", encoding="utf-8")
                        record["proof_path"] = proof_path.name
                        record["proof_sha256"] = hashlib.sha256(
                            proof_path.read_bytes()
                        ).hexdigest()
                    else:
                        record["proof_status"] = "not_emitted_or_unsupported"
        except (
            ImportError,
            RuntimeError,
            ValueError,
            TypeError,
            OSError,
            NotImplementedError,
            AttributeError,
        ) as exc:
            record["status"] = "backend_error"
            record["error"] = f"{type(exc).__name__}: {exc}"
            record["elapsed_seconds"] = time.perf_counter() - started
        results.append(record)

    report = {
        "schema": "rre.solver-diversity-benchmark",
        "schema_version": 1,
        "vertices": vertices,
        "symmetry_breaking": False,
        "pysat_version": metadata.version("python-sat"),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "cnf_path": dimacs_path.name,
        "cnf_sha256": cnf_hash,
        "variables": formula.variable_count,
        "clauses": formula.clause_count,
        "same_formula_for_all_solvers": len(
            {item["cnf_sha256"] for item in results}
        ) == 1,
        "all_sat_models_verified": all(
            item.get("status") != "sat" or item.get("model_verified") is True
            for item in results
        ),
        "results": results,
        "interpretation": (
            "This is a bounded solver comparison on one identical unrestricted CNF. "
            "SAT is accepted only with an independently checked model. UNSAT is "
            "uncertified unless a proof is emitted and checked separately. Runtime "
            "on this small order does not predict K43 performance."
        ),
    }
    report_path = output_dir / "benchmark-report.json"
    report_path.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2))
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--vertices", type=int, default=26)
    parser.add_argument("--output-dir", type=Path, default=Path("solver-diversity-run"))
    args = parser.parse_args()
    report = run_benchmark(args.vertices, args.output_dir)
    if not report["same_formula_for_all_solvers"] or not report["all_sat_models_verified"]:
        raise SystemExit(2)
    if any(item["status"] == "backend_error" for item in report["results"]):
        raise SystemExit(3)


if __name__ == "__main__":
    main()
