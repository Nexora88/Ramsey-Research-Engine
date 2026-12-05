"""Exact comparison of candidate 42-vertex subgraphs with McKay's known catalog."""
from __future__ import annotations

import itertools
import platform
import re
from pathlib import Path
from typing import Any

from .graph import Graph
from .graph6 import decode_graph6_catalog
from .solvers import _source_revision, sha256_file
from .verify import verify_graph

NETWORKX_VERSION = "3.4.2"
CATALOG_PATH = Path("data/mckay_r55_42some.graph6")
PROVENANCE_PATH = Path("data/mckay_r55_42some.yml")
CATALOG_ORDER = 42


def _yaml_scalar(document: str, key: str) -> str | None:
    match = re.search(rf"^\s*{re.escape(key)}:\s*(\S+)\s*$", document, re.MULTILINE)
    return match.group(1) if match else None


def _triangle_count(graph: Graph) -> int:
    count = 0
    for u, row in enumerate(graph.adjacency):
        higher = row & ~((1 << (u + 1)) - 1)
        while higher:
            bit = higher & -higher
            higher ^= bit
            v = bit.bit_length() - 1
            later = graph.adjacency[u] & graph.adjacency[v] & ~((1 << (v + 1)) - 1)
            count += later.bit_count()
    return count


def _fingerprint(graph: Graph) -> tuple[int, tuple[int, ...], int]:
    return (
        graph.edge_count,
        tuple(sorted(row.bit_count() for row in graph.adjacency)),
        _triangle_count(graph),
    )


def _to_networkx(graph: Graph, nx: Any) -> Any:
    result = nx.Graph()
    result.add_nodes_from(range(graph.n))
    result.add_edges_from((u, v) for u, v in graph.edges())
    return result


def _induced_subgraph(graph: Graph, vertices: tuple[int, ...]) -> Graph:
    edges = [
        (i, j)
        for i, u in enumerate(vertices)
        for j in range(i + 1, len(vertices))
        if graph.adjacency[u] & (1 << vertices[j])
    ]
    return Graph.from_edges(len(vertices), edges)


def _verify_isomorphism_mapping(
    candidate: Graph, catalog: Graph, mapping: dict[int, int]
) -> bool:
    if set(mapping) != set(range(candidate.n)):
        return False
    if set(mapping.values()) != set(range(catalog.n)) or candidate.n != catalog.n:
        return False
    for u in range(candidate.n):
        for v in range(u + 1, candidate.n):
            left = bool(candidate.adjacency[u] & (1 << v))
            right = bool(catalog.adjacency[mapping[u]] & (1 << mapping[v]))
            if left != right:
                return False
    return True


def compare_candidate_to_catalog(
    candidate: Graph,
    *,
    catalog_path: str | Path = CATALOG_PATH,
    provenance_path: str | Path = PROVENANCE_PATH,
    match_sample_limit: int = 100,
) -> dict[str, Any]:
    """Compare every induced 42-subgraph against stored catalog graphs and complements.

    Degree sequence, edge count and triangle count are safe rejection filters.
    Positive matches use NetworkX VF2 and are retained with a full vertex
    mapping that RRE independently checks edge-by-edge.
    """
    try:
        import networkx as nx
        from networkx.algorithms.isomorphism import GraphMatcher
    except ImportError as exc:
        raise RuntimeError(
            'Install the pinned research extra: pip install -e ".[research]"'
        ) from exc
    if nx.__version__ != NETWORKX_VERSION:
        raise RuntimeError(
            f"networkx version mismatch: expected {NETWORKX_VERSION}, found {nx.__version__}"
        )
    if type(match_sample_limit) is not int or match_sample_limit < 0:
        raise ValueError("match_sample_limit must be a non-negative integer")
    verification = verify_graph(candidate)
    if not verification["valid"]:
        raise ValueError("candidate graph is not a valid K5-avoiding two-coloring")
    if candidate.n < CATALOG_ORDER:
        return {
            "status": "not_applicable",
            "candidate_vertices": candidate.n,
            "candidate_graph_sha256": candidate.digest(),
            "reason": "candidate has fewer than 42 vertices",
        }

    catalog_file = Path(catalog_path)
    provenance_file = Path(provenance_path)
    catalog_bytes = catalog_file.read_bytes()
    provenance_text = provenance_file.read_text(encoding="utf-8")
    catalog_hash = sha256_file(catalog_file)
    catalog_graphs = decode_graph6_catalog(catalog_bytes)
    if any(graph.n != CATALOG_ORDER for graph in catalog_graphs):
        raise ValueError("catalog contains a graph whose order is not 42")
    if f"sha256: {catalog_hash}" not in provenance_text:
        raise ValueError("catalog data hash does not match its provenance manifest")
    if f"records: {len(catalog_graphs)}" not in provenance_text:
        raise ValueError("catalog record count does not match its provenance manifest")
    if "vertices_per_record: 42" not in provenance_text:
        raise ValueError("catalog provenance does not declare order 42")
    invalid_records = [
        index for index, graph in enumerate(catalog_graphs, start=1)
        if not verify_graph(graph)["valid"]
    ]
    if invalid_records:
        raise ValueError(f"catalog contains invalid Ramsey witnesses: {invalid_records[:10]}")

    all_edges = set(itertools.combinations(range(CATALOG_ORDER), 2))
    index: dict[tuple[int, tuple[int, ...], int], list[tuple[int, bool, Graph, Any]]] = {}
    for record_index, graph in enumerate(catalog_graphs, start=1):
        complement = Graph.from_edges(
            CATALOG_ORDER, all_edges - {tuple(edge) for edge in graph.edges()}
        )
        for is_complement, oriented in ((False, graph), (True, complement)):
            index.setdefault(_fingerprint(oriented), []).append(
                (record_index, is_complement, oriented, _to_networkx(oriented, nx))
            )

    subsets_checked = 0
    invariant_candidate_pairs = 0
    exact_isomorphism_tests = 0
    total_matches = 0
    matches: list[dict[str, Any]] = []
    matched_records: set[int] = set()
    for vertices in itertools.combinations(range(candidate.n), CATALOG_ORDER):
        subsets_checked += 1
        subgraph = _induced_subgraph(candidate, vertices)
        possible = index.get(_fingerprint(subgraph), ())
        if not possible:
            continue
        candidate_nx = _to_networkx(subgraph, nx)
        for record_index, is_complement, catalog_graph, catalog_nx in possible:
            invariant_candidate_pairs += 1
            exact_isomorphism_tests += 1
            mapping = next(
                GraphMatcher(candidate_nx, catalog_nx).isomorphisms_iter(), None
            )
            if mapping is None:
                continue
            if not _verify_isomorphism_mapping(subgraph, catalog_graph, mapping):
                raise RuntimeError("NetworkX isomorphism mapping failed RRE edge-by-edge check")
            total_matches += 1
            matched_records.add(record_index)
            if len(matches) < match_sample_limit:
                matches.append({
                    "candidate_subset": list(vertices),
                    "candidate_subgraph_sha256": subgraph.digest(),
                    "catalog_record": record_index,
                    "catalog_orientation": "complement" if is_complement else "stored",
                    "isomorphism_mapping": [
                        [vertex, mapping[vertex]] for vertex in range(CATALOG_ORDER)
                    ],
                    "mapping_independently_verified": True,
                })

    return {
        "status": "matched_known_catalog" if total_matches else "no_match_in_supplied_catalog",
        "candidate_vertices": candidate.n,
        "candidate_edges": candidate.edge_count,
        "candidate_graph_sha256": candidate.digest(),
        "catalog_records": len(catalog_graphs),
        "catalog_complement_closure": 2 * len(catalog_graphs),
        "catalog_file_sha256": catalog_hash,
        "catalog_provenance_sha256": sha256_file(provenance_file),
        "catalog_source_page": _yaml_scalar(provenance_text, "source_page"),
        "catalog_direct_file_url": _yaml_scalar(provenance_text, "direct_file_url"),
        "catalog_transport_commit": _yaml_scalar(provenance_text, "pinned_commit"),
        "networkx_version": nx.__version__,
        "subsets_checked": subsets_checked,
        "invariant_candidate_pairs": invariant_candidate_pairs,
        "exact_isomorphism_tests": exact_isomorphism_tests,
        "total_isomorphism_matches": total_matches,
        "matched_catalog_records": sorted(matched_records),
        "match_sample": matches,
        "match_sample_limit": match_sample_limit,
        "rre_source_revision": _source_revision(),
        "platform": platform.platform(),
        "interpretation": (
            "A positive result includes an RRE-checked vertex bijection proving "
            "isomorphism to a supplied catalog record or its complement. No match "
            "means only that none of the checked 42-subgraphs matched this supplied "
            "catalog; it does not prove novelty or catalog completeness."
        ),
    }
