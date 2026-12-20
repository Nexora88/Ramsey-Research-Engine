"""Controlled LP-rounding versus C++20 annealing on the same Exoo K43 seed family."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

from rre.continuous_relaxation import round_lp_solution, solve_k5_relaxation
from rre.exoo import exoo_k43_seed_family
from rre.graph import Graph
from rre.native import (
    count_monochromatic_k5_native,
    native_available,
    simulated_annealing_k5_native,
)
from rre.verify import verify_graph


def run(iterations: int, output_dir: Path, base_seed: int) -> dict[str, Any]:
    if type(iterations) is not int or iterations < 1:
        raise ValueError("iterations must be positive")
    if not native_available():
        raise RuntimeError("RRE C++20 extension is required")
    output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    started = time.perf_counter()
    for index, (name, seed_graph) in enumerate(exoo_k43_seed_family()):
        seed_edges = [tuple(edge) for edge in seed_graph.edges()]
        initial_energy = count_monochromatic_k5_native(43, seed_edges)

        lp_started = time.perf_counter()
        relaxation = solve_k5_relaxation(
            43, degree_lower=18, degree_upper=24, reference_red_edges=seed_edges
        )
        lp_seconds = time.perf_counter() - lp_started
        if relaxation.get("status") != "LP_FEASIBLE":
            lp_record: dict[str, Any] = {
                "status": relaxation.get("status", "UNKNOWN"),
                "solver_message": relaxation.get("solver_message"),
                "elapsed_seconds": lp_seconds,
                "verified_witness_found": False,
            }
        else:
            rounded = round_lp_solution(relaxation)
            lp_record = {
                "status": "LP_FEASIBLE",
                "elapsed_seconds": lp_seconds,
                "reference_graph_sha256": relaxation["reference_graph_sha256"],
                "objective": relaxation["objective"],
                "max_constraint_violation": relaxation["max_constraint_violation"],
                "is_integral_witness": relaxation["is_integral_witness"],
                "rounding": rounded,
                "verified_witness_found": rounded["verified_witness_found"],
            }

        anneal_started = time.perf_counter()
        anneal = simulated_annealing_k5_native(
            43, seed_edges, iterations=iterations, seed=base_seed + index,
            initial_temperature=4.0, cooling_rate=0.9999998,
        )
        anneal_seconds = time.perf_counter() - anneal_started
        anneal_graph = Graph.from_edges(43, anneal["best_red_edges"])
        anneal_verification = verify_graph(anneal_graph)
        if anneal["best_energy"] == 0 and not anneal_verification["valid"]:
            raise RuntimeError("zero-energy annealing output failed independent RRE verification")

        record = {
            "seed_family": name,
            "seed_graph_sha256": seed_graph.digest(),
            "seed_red_edges": len(seed_edges),
            "initial_monochromatic_k5_count": initial_energy,
            "lp": lp_record,
            "annealing": {
                "engine": "RRE C++20 native simulated annealing",
                "iterations_requested": iterations,
                "iterations_run": anneal["iterations_run"],
                "random_seed": base_seed + index,
                "elapsed_seconds": anneal_seconds,
                "best_energy": anneal["best_energy"],
                "graph_sha256": anneal_graph.digest(),
                "red_edges": anneal_graph.edges(),
                "verification": anneal_verification,
                "witness_verified": bool(anneal_verification["valid"]),
            },
        }
        records.append(record)
        (output_dir / f"{name}.json").write_text(
            json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )

    report = {
        "schema": "rre.exoo-k43-lp-vs-annealing",
        "schema_version": 1,
        "vertices": 43,
        "base_seed": base_seed,
        "iterations_per_seed": iterations,
        "seed_family_size": len(records),
        "elapsed_seconds": time.perf_counter() - started,
        "seed_results": records,
        "verified_k43_witness_found": any(
            item["lp"].get("verified_witness_found", False)
            or item["annealing"]["witness_verified"] for item in records
        ),
        "interpretation": (
            "Both methods start from the same three Exoo-derived K43 near-witnesses. "
            "LP feasibility and fractional points are not witnesses; only RRE-verified "
            "zero-energy rounded or annealed graphs qualify. Positive energy is inconclusive."
        ),
    }
    (output_dir / "summary.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--iterations", type=int, default=1_000_000)
    parser.add_argument("--seed", type=int, default=20261219)
    parser.add_argument("--output-dir", type=Path, default=Path("exoo-k43-lp-vs-anneal"))
    args = parser.parse_args()
    run(args.iterations, args.output_dir, args.seed)


if __name__ == "__main__":
    main()
