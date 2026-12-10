"""Run bounded, reproducible restricted-family candidate searches."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from rre.correlations import analyze_neighborhood_correlations
from rre.graph import Graph
from rre.pair_structure import analyze_pair_common_neighborhoods
from rre.pointed import summarize_pointed_classes
from rre.structural import analyze_graph_degrees
from rre.structured import (
    random_regular_graph,
    sample_bicirculant_22_22,
    sample_circulant_graphs,
)
from rre.verify import verify_graph


def record(family: str, graph: Graph, parameters: dict[str, object]) -> dict[str, object]:
    result = verify_graph(graph)
    correlations = analyze_neighborhood_correlations(graph)
    pair_variables = correlations.pop("pair_variables")
    correlations["pair_variable_inventory_sha256"] = hashlib.sha256(
        json.dumps(pair_variables, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    pointed = summarize_pointed_classes(graph)
    pointed.pop("records")
    pair_audit = analyze_pair_common_neighborhoods(graph)
    pair_summary = {
        "pairs_checked": pair_audit["pairs_checked"],
        "maximum_same_color_common_neighbors":
            pair_audit["maximum_same_color_common_neighbors"],
        "all_pair_constraints_satisfied":
            pair_audit["all_pair_constraints_satisfied"],
        "violations": pair_audit["violations"],
    }
    return {
        "family": family,
        "parameters": parameters,
        "vertices": graph.n,
        "red_edges": graph.edge_count,
        "red_degrees": [row.bit_count() for row in graph.adjacency],
        "graph_sha256": graph.digest(),
        "verification": result,
        "structural_necessities": analyze_graph_degrees(graph),
        "neighborhood_correlations": correlations,
        "pair_common_neighborhood_audit": pair_summary,
        "pointed_neighborhood_classes": pointed,
        "edges": graph.edges() if result["valid"] else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=100)
    parser.add_argument("--seed", type=int, default=20261205)
    parser.add_argument("--output", type=Path, default=Path("structured-results.json"))
    args = parser.parse_args()
    if args.trials < 1:
        parser.error("--trials must be positive")

    records: list[dict[str, object]] = []
    for index, (distances, graph) in enumerate(
        sample_circulant_graphs(43, trials=args.trials, seed=args.seed)
    ):
        records.append(record("43-circulant", graph, {
            "trial": index, "distances": list(distances), "seed": args.seed,
        }))
    for index in range(args.trials):
        graph = random_regular_graph(44, 21, seed=args.seed + index)
        records.append(record("44-21-regular", graph, {
            "trial": index, "degree": 21, "seed": args.seed + index,
        }))
    for index, graph in enumerate(
        sample_bicirculant_22_22(trials=args.trials, seed=args.seed ^ 0x22)
    ):
        records.append(record("44-bicirculant-22+22", graph, {
            "trial": index, "seed": args.seed ^ 0x22,
        }))

    summary = {
        "schema_version": 2,
        "seed": args.seed,
        "trials_per_family": args.trials,
        "candidate_count": len(records),
        "verified_witnesses": sum(
            bool(item["verification"]["valid"]) for item in records
        ),
        "interpretation": (
            "A verified candidate is a valid global lower-bound witness. "
            "Structural necessities are only applied as Ramsey bounds when "
            "the whole graph passes exact K5 verification. Pair correlations "
            "and labelled pointed-neighbourhood classes are diagnostics. "
            "No witness found in these restricted samples is inconclusive."
        ),
        "candidates": records,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "candidates"}, indent=2))


if __name__ == "__main__":
    main()
