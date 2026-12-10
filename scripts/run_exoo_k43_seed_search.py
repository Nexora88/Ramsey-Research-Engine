"""Run a bounded C++20 local-search pilot from the Exoo K43 seed family."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any

from rre.correlations import analyze_neighborhood_correlations
from rre.exoo import exoo_k43_seed_family
from rre.graph import Graph
from rre.native import (
    count_monochromatic_k5_native,
    native_available,
    simulated_annealing_k5_native,
)
from rre.pair_structure import analyze_pair_common_neighborhoods
from rre.pointed import summarize_pointed_classes
from rre.structural import analyze_graph_degrees
from rre.verify import verify_graph


def run_pilot(iterations: int, output_dir: Path, seed: int) -> dict[str, Any]:
    if type(iterations) is not int or iterations < 1:
        raise ValueError("iterations must be a positive integer")
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if not native_available():
        raise RuntimeError("the RRE C++20 extension is required")
    output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    started = time.perf_counter()
    for index, (name, graph) in enumerate(exoo_k43_seed_family()):
        red_edges = [tuple(edge) for edge in graph.edges()]
        exact_initial_energy = count_monochromatic_k5_native(43, red_edges)
        search = simulated_annealing_k5_native(
            43, red_edges, iterations=iterations, seed=seed + index,
            initial_temperature=4.0, cooling_rate=0.9999998,
        )
        best = Graph.from_edges(43, search["best_red_edges"])
        verification = verify_graph(best)
        if int(search["best_energy"]) == 0 and not verification["valid"]:
            raise RuntimeError("zero-energy seed search result failed exact RRE verification")
        correlations = analyze_neighborhood_correlations(best)
        pair_variables = correlations.pop("pair_variables")
        correlations["pair_variable_inventory_sha256"] = hashlib.sha256(
            json.dumps(pair_variables, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        pointed = summarize_pointed_classes(best)
        pointed.pop("records")
        pair_audit = analyze_pair_common_neighborhoods(best)
        record = {
            "seed_family": name,
            "seed": seed + index,
            "iterations_requested": iterations,
            "iterations_run": search["iterations_run"],
            "initial_energy_native": exact_initial_energy,
            "initial_energy_reported": search["initial_energy"],
            "best_energy": search["best_energy"],
            "graph_sha256": best.digest(),
            "witness_verified": bool(verification["valid"]) if search["best_energy"] == 0 else False,
            "verification": verification,
            "structural_necessities": analyze_graph_degrees(best),
            "neighborhood_correlations": correlations,
            "pair_common_neighborhood_audit": {
                "pairs_checked": pair_audit["pairs_checked"],
                "maximum_same_color_common_neighbors":
                    pair_audit["maximum_same_color_common_neighbors"],
                "all_pair_constraints_satisfied":
                    pair_audit["all_pair_constraints_satisfied"],
                "violations": pair_audit["violations"],
            },
            "pointed_neighborhood_classes": pointed,
            "red_edges": best.edges(),
        }
        if exact_initial_energy != search["initial_energy"]:
            raise RuntimeError("native initial energy disagrees with exact recount")
        records.append(record)
        (output_dir / f"{name}.json").write_text(
            json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    report = {
        "schema": "rre.exoo-k43-seed-pilot",
        "schema_version": 2,
        "vertices": 43,
        "iterations_per_seed": iterations,
        "base_seed": seed,
        "elapsed_seconds": time.perf_counter() - started,
        "seed_results": records,
        "verified_k43_witness_found": any(item["witness_verified"] for item in records),
        "interpretation": (
            "Only an independently verified zero-energy graph is a K43 witness. "
            "A positive best energy is inconclusive. Pair correlations and "
            "pointed-neighbourhood classes are recorded as diagnostics; "
            "structural necessities are not applied as filters to invalid seeds."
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
    parser.add_argument("--seed", type=int, default=20261206)
    parser.add_argument("--output-dir", type=Path, default=Path("exoo-k43-seed-run"))
    args = parser.parse_args()
    run_pilot(args.iterations, args.output_dir, args.seed)


if __name__ == "__main__":
    main()
