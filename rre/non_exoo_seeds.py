"""Compare LP rounding and C++20 annealing on non-Exoo K43 seed families.

Seeds are deterministic random regular graphs with admissible red degrees 18, 20,
22 and 24. They are search starting points only, never presumed Ramsey witnesses.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any

import networkx as nx

from rre.continuous_relaxation import round_lp_solution, solve_k5_relaxation
from rre.graph import Graph
from rre.native import (
    count_monochromatic_k5_native,
    native_available,
    simulated_annealing_k5_native,
)
from rre.verify import verify_graph


def degree_regular_k43_seeds(base_seed: int = 20261220) -> tuple[tuple[str, Graph], ...]:
    """Generate reproducible 43-vertex d-regular red graphs for d=18,20,22,24."""
    if type(base_seed) is not int or base_seed < 0:
        raise ValueError("base_seed must be a non-negative integer")
    seeds = []
    for index, degree in enumerate((18, 20, 22, 24)):
        graph = nx.random_regular_graph(degree, 43, seed=base_seed + index)
        edges = sorted((min(u, v), max(u, v)) for u, v in graph.edges())
        candidate = Graph.from_edges(43, edges)
        actual = [candidate.adjacency[v].bit_count() for v in range(43)]
        if any(value != degree for value in actual):
            raise RuntimeError("networkx regular graph failed independent degree audit")
        seeds.append((f"random-regular-d{degree}", candidate))
    return tuple(seeds)


def run(iterations: int, output_dir: Path, base_seed: int, run_lp: bool) -> dict[str, Any]:
    if type(iterations) is not int or iterations < 1:
        raise ValueError("iterations must be positive")
    if not native_available():
        raise RuntimeError("RRE C++20 extension is required")
    output_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    started = time.perf_counter()
    for index, (name, seed_graph) in enumerate(degree_regular_k43_seeds(base_seed)):
        red_edges = [tuple(edge) for edge in seed_graph.edges()]
        degrees = [seed_graph.adjacency[v].bit_count() for v in range(43)]
        initial_energy = count_monochromatic_k5_native(43, red_edges)

        lp_record: dict[str, Any] = {"status": "SKIPPED", "verified_witness_found": False}
        if run_lp:
            lp_started = time.perf_counter()
            relaxation = solve_k5_relaxation(
                43, degree_lower=18, degree_upper=24, reference_red_edges=red_edges
            )
            lp_seconds = time.perf_counter() - lp_started
            if relaxation.get("status") == "LP_FEASIBLE":
                rounded = round_lp_solution(relaxation)
                lp_record = {
                    "status": "LP_FEASIBLE",
                    "elapsed_seconds": lp_seconds,
                    "objective": relaxation.get("objective"),
                    "max_constraint_violation": relaxation.get("max_constraint_violation"),
                    "is_integral_witness": relaxation.get("is_integral_witness"),
                    "rounding": rounded,
                    "verified_witness_found": bool(rounded.get("verified_witness_found")),
                }
            else:
                lp_record = {
                    "status": relaxation.get("status", "UNKNOWN"),
                    "solver_message": relaxation.get("solver_message"),
                    "elapsed_seconds": lp_seconds,
                    "verified_witness_found": False,
                }

        anneal_started = time.perf_counter()
        anneal = simulated_annealing_k5_native(
            43, red_edges, iterations=iterations, seed=base_seed + 1000 + index,
            initial_temperature=4.0, cooling_rate=0.9999998,
        )
        anneal_seconds = time.perf_counter() - anneal_started
        best_graph = Graph.from_edges(43, anneal["best_red_edges"])
        verification = verify_graph(best_graph)
        if anneal["best_energy"] == 0 and not verification["valid"]:
            raise RuntimeError("zero-energy annealing result failed independent RRE verification")

        record = {
            "seed_family": name,
            "seed_graph_sha256": seed_graph.digest(),
            "red_degree": degrees[0],
            "degree_range": [min(degrees), max(degrees)],
            "initial_monochromatic_k5_count": initial_energy,
            "lp": lp_record,
            "annealing": {
                "engine": "RRE C++20 native simulated annealing",
                "iterations_requested": iterations,
                "iterations_run": anneal["iterations_run"],
                "random_seed": base_seed + 1000 + index,
                "elapsed_seconds": anneal_seconds,
                "best_energy": anneal["best_energy"],
                "graph_sha256": best_graph.digest(),
                "red_edges": best_graph.edges(),
                "verification": verification,
                "witness_verified": bool(verification["valid"]),
            },
        }
        records.append(record)
        (output_dir / f"{name}.json").write_text(
            json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )

    report = {
        "schema": "rre.non-exoo-k43-multifamily-lp-annealing",
        "schema_version": 1,
        "vertices": 43,
        "base_seed": base_seed,
        "iterations_per_seed": iterations,
        "lp_enabled": run_lp,
        "seed_family_size": len(records),
        "elapsed_seconds": time.perf_counter() - started,
        "seed_results": records,
        "verified_k43_witness_found": any(
            item["lp"].get("verified_witness_found", False)
            or item["annealing"]["witness_verified"] for item in records
        ),
        "scope": "Four deterministic 43-vertex regular-graph starts only; no global conclusion.",
        "interpretation": (
            "Regularity and degree admissibility do not imply K5-freeness. Only an "
            "independently RRE-verified zero-energy graph is a K43 witness. Failure "
            "of bounded LP rounding or annealing is inconclusive."
        ),
    }
    (output_dir / "summary.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    hashes = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(output_dir.iterdir()) if path.is_file()
    }
    (output_dir / "sha256-manifest.json").write_text(
        json.dumps(hashes, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--iterations", type=int, default=2_000_000)
    parser.add_argument("--seed", type=int, default=20261220)
    parser.add_argument("--output-dir", type=Path, default=Path("non-exoo-k43-search"))
    parser.add_argument("--skip-lp", action="store_true")
    args = parser.parse_args()
    run(args.iterations, args.output_dir, args.seed, not args.skip_lp)


if __name__ == "__main__":
    main()
