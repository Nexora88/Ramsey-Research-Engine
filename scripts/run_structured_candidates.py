"""Run bounded, reproducible restricted-family candidate searches."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from rre.graph import Graph
from rre.structured import (
    random_regular_graph,
    sample_bicirculant_22_22,
    sample_circulant_graphs,
)
from rre.verify import verify_graph


def record(family: str, graph: Graph, parameters: dict[str, object]) -> dict[str, object]:
    result = verify_graph(graph)
    return {
        "family": family,
        "parameters": parameters,
        "vertices": graph.n,
        "red_edges": graph.edge_count,
        "red_degrees": [row.bit_count() for row in graph.adjacency],
        "graph_sha256": graph.digest(),
        "verification": result,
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
        "schema_version": 1,
        "seed": args.seed,
        "trials_per_family": args.trials,
        "candidate_count": len(records),
        "verified_witnesses": sum(
            bool(item["verification"]["valid"]) for item in records
        ),
        "interpretation": (
            "A verified candidate is a valid global lower-bound witness. "
            "No witness found in these restricted samples is inconclusive and "
            "does not eliminate unrestricted colourings."
        ),
        "candidates": records,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "candidates"}, indent=2))


if __name__ == "__main__":
    main()
