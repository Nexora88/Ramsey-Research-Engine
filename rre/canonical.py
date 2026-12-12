"""Nauty/Traces-backed canonical forms and exact isomorphism deduplication."""
from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from typing import Literal

from .catalog_audit import complement_graph
from .graph import Graph
from .graph6 import decode_graph6_extended, encode_graph6_extended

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
    payload = b"".join(encode_graph6_extended(graph) + b"\n" for _, _, graph in orientations)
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
    for record_index, ((index, orientation, original), line) in enumerate(
        zip(orientations, lines, strict=True)
    ):
        try:
            canonical = decode_graph6_extended(line)
        except ValueError as exc:
            # Preserve the exact canonicalizer record so malformed/truncated output
            # can be diagnosed without guessing at graph6 framing or line handling.
            raise ValueError(
                "invalid labelg graph6 output: "
                f"record_index={record_index}, input_index={index}, "
                f"orientation={orientation}, expected_order={original.n}, "
                f"output_length={len(line)}, output_repr={line!r}, "
                f"output_hex={line.hex()}, decoder_error={exc}"
            ) from exc
        if canonical.n != original.n:
            raise RuntimeError("labelg changed graph order")
        mapping = _networkx_mapping(original, canonical)
        if mapping is None or not verify_isomorphism_mapping(original, canonical, mapping):
            raise RuntimeError("labelg canonical output is not isomorphic to its input")
        encoded = encode_graph6_extended(canonical).decode("ascii")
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
    """Canonical marked-core representation and movable edges in its labels.

    The record hashes an auxiliary marked graph: original vertices are
    structurally distinguished from marker gadgets, and movable vertices are
    marked. This removes ambiguity from automorphisms of the unmarked core.
    canonical_graph is the induced core in the marked canonical order.
    """

    record: CanonicalRecord
    canonical_graph: Graph
    canonical_movable_edges: tuple[tuple[int, int], ...]
    canonical_movable_vertices: tuple[int, ...]
    input_to_canonical: tuple[tuple[int, int], ...]


def _augment_movable_vertices(graph: Graph, movable_vertices: set[int]) -> Graph:
    """Encode the movable-vertex set without relying on ambiguous graph labels.

    Every original vertex receives three private leaves, so original vertices
    have degree at least three. A selected vertex receives an additional
    pendant path of length two. Marker-path vertices have degree two and all
    leaves have degree one. Thus nauty automorphisms preserve original and
    selected vertex classes exactly.
    """
    n = graph.n
    next_vertex = n + 3 * n
    edges: list[tuple[int, int]] = [tuple(edge) for edge in graph.edges()]
    for vertex in range(n):
        for offset in range(3):
            leaf = n + 3 * vertex + offset
            edges.append((vertex, leaf))
        if vertex in movable_vertices:
            marker, leaf = next_vertex, next_vertex + 1
            next_vertex += 2
            edges.extend(((vertex, marker), (marker, leaf)))
    return Graph.from_edges(next_vertex, edges)


def canonicalize_edge_set(
    graph: Graph,
    movable_edges: Sequence[tuple[int, int]],
    *,
    movable_vertices: Sequence[int],
    executable: str = "labelg",
    colour_policy: ColourPolicy = "swap",
    allow_appended_vertex: bool = False,
) -> CanonicalEdgeSet:
    """Canonicalize a core together with its movable-vertex neighbourhood.

    Supported neighbourhoods are (a) all core edges incident to the supplied
    movable_vertices, or (b) the incidence star from those vertices to one
    distinguished appended vertex at index graph.n. These are the repair and
    one-vertex-extension variable families used by RRE. Arbitrary edge subsets
    are rejected because an unmarked core isomorphism may map them ambiguously
    under automorphisms.
    """
    selected = tuple(sorted(set(movable_vertices)))
    if any(type(vertex) is not int or not 0 <= vertex < graph.n for vertex in selected):
        raise ValueError("movable_vertices must contain valid core vertex indices")
    if not selected:
        raise ValueError("movable_vertices must not be empty")

    normalized: list[tuple[int, int]] = []
    limit = graph.n + (1 if allow_appended_vertex else 0)
    for edge in movable_edges:
        if len(edge) != 2:
            raise ValueError("each movable edge must have two endpoints")
        u, v = edge
        if type(u) is not int or type(v) is not int:
            raise ValueError("movable edge endpoints must be integers")
        if not (0 <= u < limit and 0 <= v < limit) or u == v:
            raise ValueError("movable edge endpoint outside canonical coordinate range")
        normalized.append((min(u, v), max(u, v)))
    if len(set(normalized)) != len(normalized):
        raise ValueError("movable_edges must not contain duplicates")

    if allow_appended_vertex:
        expected = {(vertex, graph.n) for vertex in selected}
    else:
        expected = {
            (u, v)
            for u, v in combinations(range(graph.n), 2)
            if u in set(selected) or v in set(selected)
        }
    if set(normalized) != expected:
        raise ValueError(
            "movable_edges must be exactly the selected-vertex incidence neighbourhood"
        )

    orientations: list[tuple[str, Graph, Graph]] = [
        ("source", graph, _augment_movable_vertices(graph, set(selected)))
    ]
    if colour_policy == "swap":
        complement = complement_graph(graph)
        orientations.append((
            "complement", complement,
            _augment_movable_vertices(complement, set(selected)),
        ))
    elif colour_policy != "fixed":
        raise ValueError("colour_policy must be 'fixed' or 'swap'")

    augmented_records = canonicalize_graphs(
        [item[2] for item in orientations],
        executable=executable,
        colour_policy="fixed",
    )
    chosen_index = min(
        range(len(orientations)),
        key=lambda index: augmented_records[index].canonical_graph6,
    )
    orientation, oriented_core, oriented_augmented = orientations[chosen_index]
    augmented_record = augmented_records[chosen_index]
    canonical_augmented = decode_graph6_extended(augmented_record.canonical_graph6.encode("ascii"))
    mapping = _networkx_mapping(oriented_augmented, canonical_augmented)
    if mapping is None or not verify_isomorphism_mapping(
        oriented_augmented, canonical_augmented, mapping
    ):
        raise RuntimeError("marked canonical vertex mapping failed independent verification")

    original_positions = [
        vertex for vertex, row in enumerate(canonical_augmented.adjacency)
        if row.bit_count() >= 3
    ]
    if len(original_positions) != graph.n:
        raise RuntimeError("marked canonical graph lost original-vertex partition")
    canonical_position_to_index = {
        position: index for index, position in enumerate(original_positions)
    }
    source_to_canonical = {
        vertex: canonical_position_to_index[mapping[vertex]]
        for vertex in range(graph.n)
        if mapping[vertex] in canonical_position_to_index
    }
    if set(source_to_canonical) != set(range(graph.n)):
        raise RuntimeError("marked canonical mapping does not cover every core vertex")

    canonical_core = Graph.from_edges(
        graph.n,
        (
            (source_to_canonical[u], source_to_canonical[v])
            for u, v in oriented_core.edges()
        ),
    )
    canonical_selected = tuple(sorted(source_to_canonical[v] for v in selected))
    if allow_appended_vertex:
        canonical_edges = tuple(
            (vertex, graph.n) for vertex in canonical_selected
        )
    else:
        canonical_selected_set = set(canonical_selected)
        canonical_edges = tuple(
            (u, v) for u, v in combinations(range(graph.n), 2)
            if u in canonical_selected_set or v in canonical_selected_set
        )

    record = CanonicalRecord(
        input_sha256=graph.digest(),
        canonical_graph6=augmented_record.canonical_graph6,
        canonical_sha256=augmented_record.canonical_sha256,
        colour_orientation=orientation,
    )
    return CanonicalEdgeSet(
        record=record,
        canonical_graph=canonical_core,
        canonical_movable_edges=tuple(sorted(canonical_edges)),
        canonical_movable_vertices=canonical_selected,
        input_to_canonical=tuple(sorted(source_to_canonical.items())),
    )
