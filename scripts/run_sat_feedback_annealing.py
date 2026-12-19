"""Apply measured Glucose4 learned-clause edge weights to Exoo K43 annealing."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from rre.exoo import exoo_k43_seed_family
from rre.sat_guided_annealing import guided_anneal


def run(feedback_path: Path, steps: int, output_dir: Path, seed: int) -> dict[str, Any]:
    feedback_bytes = feedback_path.read_bytes()
    feedback = json.loads(feedback_bytes)
    if feedback.get("schema") != "rre.sat-learned-clause-edge-feedback":
        raise ValueError("unexpected SAT feedback schema")
    weights = [
        (tuple(item["edge"]), float(item["weight"]))
        for item in feedback["edge_weights"]
        if float(item["weight"]) > 0
    ]
    if not weights:
        raise ValueError("feedback file contains no positive edge weights")
    output_dir.mkdir(parents=True, exist_ok=True)
    records = []
    for index, (name, graph) in enumerate(exoo_k43_seed_family()):
        result = guided_anneal(
            graph,
            steps=steps,
            random_seed=seed + index,
            sat_feedback=weights,
        )
        record = {
            "seed_family": name,
            "seed_graph_sha256": graph.digest(),
            "initial_monochromatic_k5_count": len(result["trace"]) and result["trace"][0]["energy"] or len(
                __import__("rre.edge_perturbation", fromlist=["monochromatic_k5s"]).monochromatic_k5s(graph)
            ),
            "annealing": result,
            "feedback_source": {
                "file": feedback_path.name,
                "file_sha256": hashlib.sha256(feedback_bytes).hexdigest(),
                "weights_sha256": feedback["edge_weights_sha256"],
                "solver": feedback["solver"],
                "solver_conflicts": feedback["solver_conflicts"],
                "learned_clause_count": feedback["learned_clause_count"],
                "measurement": feedback["measurement"],
                "semantics": feedback["semantics"],
            },
        }
        records.append(record)
        (output_dir / f"{name}.json").write_text(
            json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    report = {
        "schema": "rre.exoo-k43-sat-feedback-annealing",
        "schema_version": 1,
        "steps_per_seed": steps,
        "base_seed": seed,
        "feedback_source_sha256": hashlib.sha256(feedback_bytes).hexdigest(),
        "feedback_edge_weights_sha256": feedback["edge_weights_sha256"],
        "solver_conflicts": feedback["solver_conflicts"],
        "seed_results": records,
        "verified_k43_witness_found": any(
            item["annealing"]["verification"]["valid"] for item in records
        ),
        "interpretation": (
            "Weights are measured Glucose4 learned-clause edge participation, "
            "not an UNSAT core. Every zero-energy candidate is independently "
            "checked by RRE. Positive energy is inconclusive."
        ),
    }
    (output_dir / "summary.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--feedback", type=Path, required=True)
    parser.add_argument("--steps", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=20261219)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    run(args.feedback, args.steps, args.output_dir, args.seed)


if __name__ == "__main__":
    main()
