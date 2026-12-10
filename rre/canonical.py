"""Nauty/Traces-backed canonical forms and exact isomorphism deduplication."""
from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from .catalog_audit import complement_graph, encode_graph6
from .graph import Graph
from .graph6 import decode_graph6

ColourPolicy = Literal["fixed", "swap"]


@dataclass(frozen=True, slots=True)
class CanonicalRecord:
    input_sha256: str
    canonical_graph6: str
    canonical_sha256: str
    colour_orientation: str


@dataclass(frozen=True, slots=True)
class DuplicateMatch:
    candidate_index: int
    representative_index: int
    colour_orientation: str
    mapping: tuple[tuple[int, int], ...]


def verify_isomorphism_mapping(left: Graph, right: Graph,
                               mapping: dict[int, int]) -> bool:
    """Verify a complete vertex bijection against every unordered pair."""
    if left.n != right.n or set(mapping) != set(range(left.n)):
        return False
    if set(mapping.values()) != set(range(right.n)):
        return False
    return all(
        bool(left.adjacency[u] & (1 << v))
        == bool(right.adjacency[mapping[u]] & (1 << mapping[v]))
        for u in range(left.n) for v in range(u + 1, left.n)
    )


def _networkx_mapping(left: Graph, right: Graph) -> dict[int, int] | None:
    try:
        import networkx as nx
        from networkx.algorithms.isomorphism import GraphMatcher
    except ImportError as exc:
        raise RuntimeError('Install the research extra: pip install -e ".[research]"') from exc
    if nx.__version__ != "3.4.2":
        raise RuntimeError(f"networkx version mismatch: expected 3.4.2, found {nx.__version__}")
    a, b = nx.Graph(), nx.Graph()
    a.add_nodes_from(range(left.n))
    b.add_nodes_from(range(right.n))
    a.add_edges_from(left.edges())
    b.add_edges_from(right.edges())
    return next(GraphMatcher(a, b).isomorphisms_iter(), None)


def canonicalize_graphs(
    graphs: Sequence[Graph], *, executable: str = "labelg",
    colour_policy: ColourPolicy = "fixed",
) -> list[CanonicalRecord]:
    """Canonicalize a batch with nauty labelg; optionally quotient colour swap."""
    if colour_policy not in ("fixed", "swap"):
        raise ValueError("colour_policy must be 'fixed' or 'swap'")
    if not graphs:
        return []
    if any(graph.n != graphs[0].n for graph in graphs):
        raise ValueError("all graphs in a batch must have equal order")
    resolved = shutil.which(executable)
    requested_path = Path(executable)
    if resolved is None and requested_path.is_file():
        resolved = str(requested_path.resolve())
    if resolved is None:
        raise RuntimeError(f"nauty/Traces labelg executable not found: {executable!r}")
    command = (
        [sys.executable, resolved, "-q"]
        if requested_path.suffix.lower() == ".py"
        else [resolved, "-q"]
    )

    orientations: list[tuple[int, str, Graph]] = []
    for index, graph in enumerate(graphs):
        orientations.append((index, "source", graph))
        if colour_policy == "swap":
            orientations.append((index, "complement", complement_graph(graph)))
    payload = b"".join(encode_graph6(graph) + b"\n" for _, _, graph in orientations)
    completed = subprocess.run(
        command, input=payload, capture_output=True,
        check=False, timeout=600,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"labelg failed ({completed.returncode}): "
            f"{completed.stderr.decode('utf-8', errors='replace')[-2000:]}"
        )
    lines = completed.stdout.splitlines()
    if len(lines) != len(orientations):
        raise RuntimeError(
            f"labelg output cardinality mismatch: expected {len(orientations)}, got {len(lines)}"
        )

    by_input: dict[int, list[tuple[str, str]]] = {}
    for (index, orientation, original), line in zip(orientations, lines, strict=True):
        canonical = decode_graph6(line)
        if canonical.n != original.n:
            raise RuntimeError("labelg changed graph order")
        mapping = _networkx_mapping(original, canonical)
        if mapping is None or not verify_isomorphism_mapping(original, canonical, mapping):
            raise RuntimeError("labelg canonical output is not isomorphic to its input")
        encoded = encode_graph6(canonical).decode("ascii")
        by_input.setdefault(index, []).append((orientation, encoded))

    records: list[CanonicalRecord] = []
    for index, graph in enumerate(graphs):
        orientation, canonical = min(by_input[index], key=lambda item: item[1])
        records.append(CanonicalRecord(
            input_sha256=graph.digest(),
            canonical_graph6=canonical,
            canonical_sha256=hashlib.sha256(canonical.encode("ascii")).hexdigest(),
            colour_orientation=orientation,
        ))
    return records


def deduplicate_graphs(
    graphs: Sequence[Graph], *, executable: str = "labelg",
    colour_policy: ColourPolicy = "fixed",
) -> tuple[list[int], list[DuplicateMatch]]:
    """Return representatives and independently checked duplicate mappings."""
    records = canonicalize_graphs(graphs, executable=executable, colour_policy=colour_policy)
    buckets: dict[str, list[int]] = {}
    representatives: list[int] = []
    matches: list[DuplicateMatch] = []
    for index, record in enumerate(records):
        prior = buckets.setdefault(record.canonical_graph6, [])
        candidate = graphs[index]
        if colour_policy == "swap" and record.colour_orientation == "complement":
            candidate = complement_graph(candidate)
        duplicate_of: int | None = None
        duplicate_mapping: dict[int, int] | None = None
        for representative_index in prior:
            representative = graphs[representative_index]
            if colour_policy == "swap" and records[representative_index].colour_orientation == "complement":
                representative = complement_graph(representative)
            mapping = _networkx_mapping(candidate, representative)
            if mapping is not None:
                if not verify_isomorphism_mapping(candidate, representative, mapping):
                    raise RuntimeError("isomorphism mapping failed independent edge-by-edge check")
                duplicate_of, duplicate_mapping = representative_index, mapping
                break
        if duplicate_of is None:
            representatives.append(index)
            prior.append(index)
        else:
            assert duplicate_mapping is not None
            matches.append(DuplicateMatch(
                candidate_index=index,
                representative_index=duplicate_of,
                colour_orientation=record.colour_orientation,
                mapping=tuple(sorted(duplicate_mapping.items())),
            ))
    return representatives, matches


@dataclass(frozen=True, slots=True)
class CanonicalEdgeSet:
    """Canonical graph and a movable-edge set expressed in its vertex labels."""

    record: CanonicalRecord
    canonical_graph: Graph
    canonical_movable_edges: tuple[tuple[int, int], ...]
    input_to_canonical: tuple[tuple[int, int], ...]


def canonicalize_edge_set(
    graph: Graph,
    movable_edges: Sequence[tuple[int, int]],
    *,
    executable: str = "labelg",
    colour_policy: ColourPolicy = "swap",
    allow_appended_vertex: bool = False,
) -> CanonicalEdgeSet:
    """Map movable edges into the exact nauty canonical labelling.

    When allow_appended_vertex is true, the distinguished new vertex is fixed
    at index graph.n and is not permuted with the source core. This is the
    coordinate convention used by one-vertex extension experiments.
    """
    normalized: list[tuple[int, int]] = []
    for edge in movable_edges:
        if len(edge) != 2:
            raise ValueError("each movable edge must have two endpoints")
        u, v = edge
        limit = graph.n + (1 if allow_appended_vertex else 0)
        if type(u) is not int or type(v) is not int:
            raise ValueError("movable edge endpoints must be integers")
        if not (0 <= u < limit and 0 <= v < limit) or u == v:
            raise ValueError("movable edge endpoint outside canonical coordinate range")
        normalized.append((min(u, v), max(u, v)))
    if len(set(normalized)) != len(normalized):
        raise ValueError("movable_edges must not contain duplicates")

    record = canonicalize_graphs(
        [graph], executable=executable, colour_policy=colour_policy
    )[0]
    oriented = complement_graph(graph) if record.colour_orientation == "complement" else graph
    canonical_graph = decode_graph6(record.canonical_graph6.encode("ascii"))
    mapping = _networkx_mapping(oriented, canonical_graph)
    if mapping is None or not verify_isomorphism_mapping(oriented, canonical_graph, mapping):
        raise RuntimeError("canonical vertex mapping failed independent verification")

    mapped: list[tuple[int, int]] = []
    for u, v in normalized:
        cu = graph.n if allow_appended_vertex and u == graph.n else mapping[u]
        cv = graph.n if allow_appended_vertex and v == graph.n else mapping[v]
        mapped.append((min(cu, cv), max(cu, cv)))
    return CanonicalEdgeSet(
        record=record,
        canonical_graph=canonical_graph,
        canonical_movable_edges=tuple(sorted(mapped)),
        input_to_canonical=tuple(sorted(mapping.items())),
    )
