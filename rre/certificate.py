"""Strict versioned JSON graph certificates; claims are recomputed, never trusted."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .graph import Graph
from .verify import verify_graph

SCHEMA_VERSION = 1
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_COLOR_CONVENTION = {"red": "edge", "blue": "non-edge"}


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def _same_json_value(left: Any, right: Any) -> bool:
    """Compare parsed JSON values without Python's bool/int equality coercion."""
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return (left.keys() == right.keys()
                and all(_same_json_value(left[key], right[key]) for key in left))
    if isinstance(left, list):
        return (len(left) == len(right)
                and all(_same_json_value(a, b) for a, b in zip(left, right, strict=True)))
    return left == right


def export_certificate(graph: Graph, path: str | Path,
                       generator: dict[str, Any] | None = None) -> None:
    if generator is not None and not isinstance(generator, dict):
        raise TypeError("generator metadata must be a JSON object")
    document = {
        "schema": "rre.graph-certificate",
        "schema_version": SCHEMA_VERSION,
        "vertices": graph.n,
        "color_convention": _COLOR_CONVENTION,
        "edges": graph.edges(),
        "graph_sha256": graph.digest(),
        "generator": generator if generator is not None else {"name": "unspecified"},
        "verification": verify_graph(graph),
    }
    Path(path).write_text(json.dumps(document, indent=2, sort_keys=True) + "\n",
                          encoding="utf-8")


def import_certificate(path: str | Path) -> Graph:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"),
                          object_pairs_hook=_unique_object)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("certificate is not valid UTF-8 JSON") from exc
    if not isinstance(data, dict):
        raise TypeError("certificate root must be a JSON object")
    required = {"schema", "schema_version", "vertices", "color_convention",
                "edges", "graph_sha256", "generator", "verification"}
    if set(data) != required:
        raise ValueError("certificate fields do not match the schema")
    if data["schema"] != "rre.graph-certificate":
        raise ValueError("unsupported certificate schema")
    if type(data["schema_version"]) is not int or data["schema_version"] != SCHEMA_VERSION:
        raise ValueError("unsupported certificate version")
    vertices = data["vertices"]
    if type(vertices) is not int or vertices < 0:
        raise ValueError("vertices must be a non-negative integer")
    if data["color_convention"] != _COLOR_CONVENTION:
        raise ValueError("unsupported color convention")
    if not isinstance(data["generator"], dict):
        raise TypeError("generator metadata must be a JSON object")
    edges = data["edges"]
    if not isinstance(edges, list):
        raise TypeError("edges must be a JSON array")
    normalized: list[tuple[int, int]] = []
    previous: tuple[int, int] | None = None
    for edge in edges:
        if not isinstance(edge, list) or len(edge) != 2:
            raise ValueError("each edge must be a two-element array")
        u, v = edge
        if type(u) is not int or type(v) is not int:
            raise TypeError("edge endpoints must be integers")
        if not (0 <= u < v < vertices):
            raise ValueError("edges must satisfy 0 <= u < v < vertices")
        pair = (u, v)
        if previous is not None and pair <= previous:
            raise ValueError("edges must be strictly sorted and unique")
        normalized.append(pair)
        previous = pair
    digest = data["graph_sha256"]
    if not isinstance(digest, str) or not _SHA256.fullmatch(digest):
        raise ValueError("graph_sha256 must be a lowercase SHA-256 hex digest")
    graph = Graph.from_edges(vertices, normalized)
    if digest != graph.digest():
        raise ValueError("graph hash mismatch")

    stored = data["verification"]
    if not isinstance(stored, dict):
        raise TypeError("verification metadata must be a JSON object")
    actual = verify_graph(graph)
    stable_fields = ("valid", "vertices", "edges", "monochromatic_k5",
                     "graph_sha256", "method")
    if any(not _same_json_value(stored.get(key), actual[key]) for key in stable_fields):
        raise ValueError("stored verification metadata does not match recomputation")
    return graph
