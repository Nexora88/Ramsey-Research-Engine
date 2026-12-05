"""Versioned JSON graph certificates; verification claims are never trusted."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .graph import Graph
from .verify import verify_graph

SCHEMA_VERSION = 1


def export_certificate(graph: Graph, path: str | Path,
                       generator: dict[str, Any] | None = None) -> None:
    document = {
        "schema": "rre.graph-certificate",
        "schema_version": SCHEMA_VERSION,
        "vertices": graph.n,
        "color_convention": {"red": "edge", "blue": "non-edge"},
        "edges": graph.edges(),
        "graph_sha256": graph.digest(),
        "generator": generator or {"name": "unspecified"},
        "verification": verify_graph(graph),
    }
    Path(path).write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def import_certificate(path: str | Path) -> Graph:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("schema") != "rre.graph-certificate":
        raise ValueError("unsupported certificate schema")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported certificate version")
    graph = Graph.from_edges(int(data["vertices"]),
                              ((int(e[0]), int(e[1])) for e in data["edges"]))
    if data.get("graph_sha256") != graph.digest():
        raise ValueError("graph hash mismatch")
    return graph
