"""Deterministic process-based search partitioning with resumable checkpoints."""
from __future__ import annotations

import json
import os
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from itertools import product
from pathlib import Path
from typing import Any

from .graph import Graph
from .search import BLUE, RED, SearchResult, search_r55_candidate
from .verify import verify_graph

_CHECKPOINT_SCHEMA = "rre.parallel-checkpoint"
_CHECKPOINT_VERSION = 1


def _run_task(args: tuple[int, int | None, bool, tuple[int, ...]]) -> dict[str, Any]:
    vertices, node_limit, symmetry_breaking, prefix = args
    result: SearchResult = search_r55_candidate(
        vertices, node_limit=node_limit, symmetry_breaking=symmetry_breaking,
        _prefix_colors=prefix,
    )
    return {
        "status": result.status,
        "decision_nodes": result.decision_nodes,
        "pruned_branches": result.pruned_branches,
        "edges": result.graph.edges() if result.graph is not None else None,
    }


def _payload_digest(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256(encoded).hexdigest()


def _save_checkpoint(path: Path, payload: dict[str, Any]) -> None:
    document = {**payload, "sha256": _payload_digest(payload)}
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(document, stream, sort_keys=True, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _load_checkpoint(path: Path, expected: dict[str, Any]) -> dict[str, Any]:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("checkpoint is unreadable or invalid JSON") from exc
    if not isinstance(document, dict) or set(document) != set(expected) | {"completed", "sha256"}:
        raise ValueError("checkpoint fields do not match the schema")
    payload = {key: document[key] for key in document if key != "sha256"}
    if document["sha256"] != _payload_digest(payload):
        raise ValueError("checkpoint integrity hash mismatch")
    for key, value in expected.items():
        if type(payload.get(key)) is not type(value) or payload.get(key) != value:
            raise ValueError(f"checkpoint configuration mismatch: {key}")
    completed = payload["completed"]
    if not isinstance(completed, dict):
        raise TypeError("checkpoint completed field must be an object")
    return payload


def _prefixes(vertices: int, depth: int, symmetry_breaking: bool) -> list[tuple[int, ...]]:
    edge_count = vertices * (vertices - 1) // 2
    depth = min(depth, edge_count)
    if not symmetry_breaking:
        return list(product((RED, BLUE), repeat=depth)) or [()]
    root_length = max(0, vertices - 1)
    required_red = (root_length + 1) // 2
    extra_depth = min(depth, edge_count - root_length)
    root_rows = [
        (RED,) * red_count + (BLUE,) * (root_length - red_count)
        for red_count in range(required_red, root_length + 1)
    ]
    tails = list(product((RED, BLUE), repeat=extra_depth)) or [()]
    return [root_row + tail for root_row in root_rows for tail in tails]


def parallel_search_r55_candidate(
    vertices: int,
    *,
    workers: int | None = None,
    prefix_depth: int = 2,
    node_limit_per_task: int | None = 100_000,
    symmetry_breaking: bool = True,
    checkpoint_path: str | Path | None = None,
    resume: bool = False,
) -> dict[str, Any]:
    """Search disjoint lexicographic prefix subtrees using worker processes.

    Checkpoints are atomically replaced after each completed task. A resumed
    run validates both the configuration and checkpoint SHA-256 before reuse.
    """
    if type(vertices) is not int or vertices < 0:
        raise ValueError("vertices must be a non-negative integer")
    if type(prefix_depth) is not int or prefix_depth < 0 or prefix_depth > 16:
        raise ValueError("prefix_depth must be an integer in [0, 16]")
    if workers is not None and (type(workers) is not int or workers < 1):
        raise ValueError("workers must be a positive integer or None")
    if node_limit_per_task is not None and (
        type(node_limit_per_task) is not int or node_limit_per_task < 1
    ):
        raise ValueError("node_limit_per_task must be positive or None")
    if type(symmetry_breaking) is not bool or type(resume) is not bool:
        raise TypeError("symmetry_breaking and resume must be bool values")
    if resume and checkpoint_path is None:
        raise ValueError("resume requires checkpoint_path")

    prefixes = _prefixes(vertices, prefix_depth, symmetry_breaking)
    expected = {
        "schema": _CHECKPOINT_SCHEMA,
        "version": _CHECKPOINT_VERSION,
        "vertices": vertices,
        "prefix_depth": min(prefix_depth, vertices * (vertices - 1) // 2),
        "node_limit_per_task": node_limit_per_task,
        "symmetry_breaking": symmetry_breaking,
        "task_count": len(prefixes),
    }
    checkpoint = Path(checkpoint_path) if checkpoint_path is not None else None
    if resume:
        assert checkpoint is not None
        payload = _load_checkpoint(checkpoint, expected)
    else:
        if checkpoint is not None and checkpoint.exists():
            raise FileExistsError(
                "checkpoint already exists; use resume=True or choose a new checkpoint path"
            )
        payload = {**expected, "completed": {}}
        if checkpoint is not None:
            _save_checkpoint(checkpoint, payload)

    completed: dict[str, Any] = payload["completed"]
    for key, item in completed.items():
        if not isinstance(key, str) or not key.isdigit() or int(key) >= len(prefixes):
            raise ValueError("checkpoint contains an invalid task index")
        if not isinstance(item, dict) or item.get("status") not in {
            "found", "exhausted", "budget_exhausted"
        }:
            raise ValueError("checkpoint contains an invalid task result")
        for counter in ("decision_nodes", "pruned_branches"):
            if type(item.get(counter)) is not int or item[counter] < 0:
                raise ValueError("checkpoint contains invalid search counters")
        if item.get("status") == "found":
            edges = item.get("edges")
            if not isinstance(edges, list):
                raise ValueError("found checkpoint task is missing candidate edges")
            graph = Graph.from_edges(vertices, edges)
            if not verify_graph(graph)["valid"]:
                raise ValueError("checkpoint candidate failed independent verification")
        elif item.get("edges") is not None:
            raise ValueError("non-found checkpoint task must not contain candidate edges")

    pending = [index for index in range(len(prefixes)) if str(index) not in completed]
    task_args = {
        index: (vertices, node_limit_per_task, symmetry_breaking, prefixes[index])
        for index in pending
    }
    if task_args:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(_run_task, args): index
                       for index, args in task_args.items()}
            for future in as_completed(futures):
                index = futures[future]
                item = future.result()
                completed[str(index)] = item
                if checkpoint is not None:
                    _save_checkpoint(checkpoint, {**expected, "completed": completed})

    ordered = [completed[str(index)] for index in range(len(prefixes))]
    found_indices = [index for index, item in enumerate(ordered)
                     if item["status"] == "found"]
    if found_indices:
        status = "found"
        chosen = ordered[found_indices[0]]
        graph = Graph.from_edges(vertices, chosen["edges"])
        if not verify_graph(graph)["valid"]:
            raise RuntimeError("parallel search candidate failed independent verification")
        candidate_edges = graph.edges()
        candidate_hash = graph.digest()
    else:
        status = ("exhausted" if all(item["status"] == "exhausted" for item in ordered)
                  else "budget_exhausted")
        candidate_edges = None
        candidate_hash = None

    return {
        "status": status,
        "vertices": vertices,
        "workers": workers,
        "prefix_depth": expected["prefix_depth"],
        "task_count": len(prefixes),
        "completed_tasks": len(completed),
        "decision_nodes": sum(item["decision_nodes"] for item in ordered),
        "pruned_branches": sum(item["pruned_branches"] for item in ordered),
        "symmetry_breaking": symmetry_breaking,
        "candidate_edges": candidate_edges,
        "graph_sha256": candidate_hash,
        "checkpoint": str(checkpoint) if checkpoint is not None else None,
        "proof_note": (
            "exhausted means every partition was exhaustively searched; "
            "budget_exhausted is inconclusive; a found candidate is independently verified"
        ),
    }
