"""Solve every cube in a verified March_cu partition with two independent SAT solvers."""
from __future__ import annotations

import argparse
import json
import subprocess
import time
import tempfile
from pathlib import Path
from typing import Any

from rre.cube_and_conquer import (
    parse_march_cu_cubes,
    read_dimacs_header,
    sha256_file,
    verify_cube_partition,
    write_child_cnf,
)


def run_solver(binary: Path, cnf: Path, timeout: float, log_path: Path) -> dict[str, Any]:
    started = time.monotonic()
    try:
        completed = subprocess.run(
            [str(binary), str(cnf)], check=False, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout,
        )
        stdout, stderr = completed.stdout or "", completed.stderr or ""
        code: int | None = completed.returncode
        timed_out = False
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        code = None
        timed_out = True
    log_path.write_text(
        "COMMAND: " + str(binary) + " " + str(cnf) + "\n"
        + "EXIT_CODE: " + str(code) + "\n"
        + "STDOUT:\n" + stdout + "\nSTDERR:\n" + stderr,
        encoding="utf-8",
    )
    # Both pinned solvers use the standard SAT competition exit codes.
    status = "SAT" if code == 10 else "UNSAT" if code == 20 else "UNKNOWN"
    if timed_out:
        status = "UNKNOWN"
    return {
        "status": status, "return_code": code, "timed_out": timed_out,
        "elapsed_seconds": round(time.monotonic() - started, 3),
        "log": log_path.name, "log_sha256": sha256_file(log_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-cnf", type=Path, required=True)
    parser.add_argument("--partition", type=Path, required=True)
    parser.add_argument("--cadical", type=Path, required=True)
    parser.add_argument("--kissat", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=float, default=1800)
    parser.add_argument("--max-cubes", type=int, default=0, help="0 means all cubes; nonzero is diagnostic only")
    args = parser.parse_args()
    if args.timeout_seconds <= 0 or args.max_cubes < 0:
        parser.error("timeout must be positive and max-cubes non-negative")
    for binary in (args.cadical, args.kissat):
        if not binary.is_file():
            raise FileNotFoundError(binary)
    variables, clauses = read_dimacs_header(args.parent_cnf)
    cubes = parse_march_cu_cubes(args.partition, variable_count=variables)
    coverage = verify_cube_partition(cubes, variable_count=variables)
    selected = cubes if args.max_cubes == 0 else cubes[:args.max_cubes]
    output = args.output_dir
    logs_dir = output / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, Any]] = []
    for index, assumptions in enumerate(selected):
        with tempfile.TemporaryDirectory(prefix=f"rre-k43-cube-{index:08d}-", dir=output) as temporary:
            child = Path(temporary) / "child.cnf"
            child_hash = write_child_cnf(args.parent_cnf, assumptions, child)
            cadical = run_solver(args.cadical, child, args.timeout_seconds, logs_dir / f"cube-{index:08d}.cadical.log")
            kissat = run_solver(args.kissat, child, args.timeout_seconds, logs_dir / f"cube-{index:08d}.kissat.log")
        same = cadical["status"] == kissat["status"] and cadical["status"] in {"SAT", "UNSAT"}
        results.append({
            "cube_index": index, "assumptions": list(assumptions),
            "child_cnf": "reproducible temporary: exact parent CNF plus listed assumptions",
            "child_cnf_sha256": child_hash,
            "cadical": cadical, "kissat": kissat,
            "independent_agreement": same,
            "status": cadical["status"] if same else "UNKNOWN",
        })
        print(json.dumps(results[-1], sort_keys=True), flush=True)

    all_done = len(results) == len(cubes)
    all_unsat = all_done and all(item["status"] == "UNSAT" for item in results)
    all_sat = all_done and all(item["status"] == "SAT" for item in results)
    summary = {
        "schema": "rre.k43-dual-cube-solve/v1",
        "parent_cnf_sha256": sha256_file(args.parent_cnf),
        "parent_variables": variables, "parent_clauses": clauses,
        "partition_sha256": sha256_file(args.partition),
        "coverage": coverage,
        "expected_cubes": len(cubes), "attempted_cubes": len(results),
        "completed_partition": all_done,
        "cadical_binary_sha256": sha256_file(args.cadical),
        "kissat_binary_sha256": sha256_file(args.kissat),
        "timeout_seconds_per_solver_per_cube": args.timeout_seconds,
        "status": "all_unsat" if all_unsat else "sat_witness_found" if all_sat else "inconclusive",
        "unknown_cubes": sum(item["status"] == "UNKNOWN" for item in results),
        "solver_disagreements": sum(not item["independent_agreement"] for item in results),
        "unsat_cubes": sum(item["status"] == "UNSAT" for item in results),
        "sat_cubes": sum(item["status"] == "SAT" for item in results),
        "cubes": results,
        "interpretation": (
            "Every cube in the exhaustive partition was independently UNSAT in both solvers. "
            "This is solver evidence only; proof logging and DRAT/LRAT/CakeLPR verification remain required."
            if all_unsat else
            "The campaign is incomplete, has UNKNOWN/disagreement, or found SAT. No global UNSAT conclusion is permitted."
        ),
    }
    output.mkdir(parents=True, exist_ok=True)
    summary_path = output / "dual-solver-summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "cubes"}, indent=2, sort_keys=True))
    if not (all_unsat or all_sat):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
