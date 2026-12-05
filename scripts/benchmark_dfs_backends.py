"""Benchmark Python DFS against the C++20 bitboard port with parity checks."""
from __future__ import annotations

import argparse
import json
import platform
import time
from pathlib import Path
from typing import Any

from rre.graph import Graph
from rre.native import native_available, search_r55_candidate_native
from rre.search import search_r55_candidate
from rre.verify import verify_graph


def run_one(vertices: int, node_limit: int, symmetry: bool) -> dict[str, Any]:
    started = time.perf_counter()
    python_result = search_r55_candidate(
        vertices, node_limit=node_limit, symmetry_breaking=symmetry,
    )
    python_seconds = time.perf_counter() - started

    started = time.perf_counter()
    native_result = search_r55_candidate_native(
        vertices, node_limit=node_limit, symmetry_breaking=symmetry,
    )
    native_seconds = time.perf_counter() - started

    if native_result["status"] != python_result.status:
        raise RuntimeError(f"status mismatch at n={vertices}, symmetry={symmetry}")
    if native_result["decision_nodes"] != python_result.decision_nodes:
        raise RuntimeError(f"decision-node mismatch at n={vertices}, symmetry={symmetry}")
    if native_result["pruned_branches"] != python_result.pruned_branches:
        raise RuntimeError(f"pruning mismatch at n={vertices}, symmetry={symmetry}")

    witness: dict[str, Any] | None = None
    if python_result.graph is not None:
        native_graph = Graph.from_edges(vertices, native_result["red_edges"])
        if native_graph.digest() != python_result.graph.digest():
            raise RuntimeError(f"witness mismatch at n={vertices}, symmetry={symmetry}")
        verification = verify_graph(native_graph)
        if not verification["valid"]:
            raise RuntimeError(f"native witness failed independent verification at n={vertices}")
        witness = {
            "graph_sha256": native_graph.digest(),
            "verification": verification,
        }
    elif native_result["red_edges"]:
        raise RuntimeError("native backend returned edges without a witness")

    nodes = int(python_result.decision_nodes)
    return {
        "vertices": vertices,
        "symmetry_breaking": symmetry,
        "status": python_result.status,
        "decision_nodes": nodes,
        "pruned_branches": python_result.pruned_branches,
        "python_seconds": python_seconds,
        "native_seconds": native_seconds,
        "python_nodes_per_second": nodes / python_seconds if python_seconds else None,
        "native_nodes_per_second": nodes / native_seconds if native_seconds else None,
        "native_speedup": python_seconds / native_seconds if native_seconds else None,
        "witness": witness,
        "parity": "exact",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--orders", nargs="+", type=int, default=[43, 44, 45, 46])
    parser.add_argument("--node-limit", type=int, default=1_000_000)
    parser.add_argument("--output", type=Path, default=Path("dfs-native-benchmark.json"))
    args = parser.parse_args()
    if args.node_limit < 1 or any(n < 0 or n > 64 for n in args.orders):
        parser.error("node limit must be positive and orders must be in 0..64")
    if not native_available():
        raise RuntimeError("C++ extension is unavailable; benchmark requires a native build")

    results = [
        run_one(vertices, args.node_limit, symmetry)
        for vertices in args.orders
        for symmetry in (False, True)
    ]
    payload = {
        "schema": "rre.dfs-backend-benchmark",
        "schema_version": 1,
        "environment": {"platform": platform.platform(), "python": platform.python_version()},
        "configuration": {
            "orders": args.orders,
            "node_limit_per_backend": args.node_limit,
            "symmetry_modes": [False, True],
        },
        "results": results,
        "interpretation": (
            "C++ and Python must match status, decision count, pruning count, and any witness. "
            "Budget exhaustion is inconclusive, not UNSAT. Timing is a bounded microbenchmark, "
            "not evidence that a full order-43..46 search has completed."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
