"""Deterministic one-vertex Seidel-switch discovery over McKay's 42-core corpus."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path
from typing import Any

from .canonical import _networkx_mapping, canonicalize_graphs, verify_isomorphism_mapping
from .catalog_audit import encode_graph6
from .extension import load_mckay_cores
from .graph import Graph
from .verify import verify_graph


def switch_cut(graph: Graph, vertices: set[int]) -> Graph:
    """Toggle precisely the edges crossing the selected vertex cut."""
    if any(type(vertex) is not int or not 0 <= vertex < graph.n for vertex in vertices):
        raise ValueError("switch set contains an invalid vertex")
    edges = []
    for u in range(graph.n):
        for v in range(u + 1, graph.n):
            present = bool(graph.adjacency[u] & (1 << v))
            if present ^ ((u in vertices) != (v in vertices)):
                edges.append((u, v))
    return Graph.from_edges(graph.n, edges)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_vertex_switch_discovery(
    output_dir: str | Path,
    *,
    catalog_path: str | Path = "data/mckay_r55_42some.graph6",
    provenance_path: str | Path = "data/mckay_r55_42some.yml",
    labelg: str = "labelg",
) -> dict[str, Any]:
    """Search all one-vertex cuts of the 328 supplied representatives.

    Every candidate is checked by the exact RRE verifier. Canonicalization
    quotients graph isomorphism and global colour complementation. This is a
    deliberately narrow transformation family, not an exhaustive graph search.
    """
    executable = shutil.which(labelg)
    if executable is None:
        raise RuntimeError(f"nauty/Traces labelg executable not found: {labelg!r}")
    cores = load_mckay_cores(catalog_path, provenance_path)
    candidates: list[Graph] = []
    provenance: list[dict[str, Any]] = []
    rejected = 0
    for core_index, core in enumerate(cores, start=1):
        for vertex in range(core.n):
            candidate = switch_cut(core, {vertex})
            check = verify_graph(candidate)
            if check["valid"]:
                candidates.append(candidate)
                provenance.append({
                    "source_record": core_index,
                    "operation": "single_vertex_cut_switch",
                    "vertex": vertex,
                    "graph_sha256": candidate.digest(),
                })
            else:
                rejected += 1

    combined = [*cores, *candidates]
    canonical = canonicalize_graphs(combined, executable=executable, colour_policy="swap")
    buckets: dict[str, list[int]] = {}
    representative_indices: list[int] = []
    duplicate_samples: list[dict[str, Any]] = []
    duplicate_count = 0
    for index, record in enumerate(canonical):
        prior = buckets.setdefault(record.canonical_graph6, [])
        oriented = combined[index]
        if record.colour_orientation == "complement":
            from .catalog_audit import complement_graph
            oriented = complement_graph(oriented)
        duplicate_of = None
        duplicate_mapping = None
        for representative_index in prior:
            representative = combined[representative_index]
            if canonical[representative_index].colour_orientation == "complement":
                from .catalog_audit import complement_graph
                representative = complement_graph(representative)
            mapping = _networkx_mapping(oriented, representative)
            if mapping is not None:
                if not verify_isomorphism_mapping(oriented, representative, mapping):
                    raise RuntimeError("duplicate mapping failed RRE edge-by-edge verification")
                duplicate_of, duplicate_mapping = representative_index, mapping
                break
        if duplicate_of is None:
            prior.append(index)
            representative_indices.append(index)
        else:
            duplicate_count += 1
            if len(duplicate_samples) < 200:
                duplicate_samples.append({
                    "candidate_index": index - len(cores),
                    "representative_index": duplicate_of,
                    "representative_is_catalog": duplicate_of < len(cores),
                    "mapping": [[u, v] for u, v in sorted(duplicate_mapping.items())],
                    "mapping_verified": True,
                })

    novel_indices = [
        index for index in representative_indices if index >= len(cores)
    ]
    novel_graphs = [combined[index] for index in novel_indices]
    novel_provenance = [provenance[index - len(cores)] for index in novel_indices]
    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    candidates_path = root / "valid_switch_candidates.graph6"
    novel_path = root / "new_representatives.graph6"
    provenance_path_out = root / "new_representatives.json"
    candidates_path.write_bytes(b"".join(encode_graph6(g) + b"\n" for g in candidates))
    novel_path.write_bytes(b"".join(encode_graph6(g) + b"\n" for g in novel_graphs))
    provenance_path_out.write_text(
        json.dumps(novel_provenance, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    manifest = {
        "schema": "rre.mckay42.single-vertex-cut-discovery",
        "schema_version": 1,
        "source_catalog_sha256": _sha256(Path(catalog_path)),
        "source_record_count": len(cores),
        "transformation": "toggle all edges crossing cut {v}, for every source record and vertex",
        "candidate_attempts": len(cores) * 42,
        "valid_candidates": len(candidates),
        "rejected_by_exact_k5_verifier": rejected,
        "canonicalization": "nauty/Traces labelg; colour-swap equivalence",
        "labelg_binary_sha256": _sha256(Path(executable)),
        "known_catalog_representatives": len(cores),
        "duplicate_candidates": duplicate_count,
        "new_representatives": len(novel_graphs),
        "valid_candidates_sha256": _sha256(candidates_path),
        "new_representatives_sha256": _sha256(novel_path),
        "new_representatives_provenance_sha256": _sha256(provenance_path_out),
        "duplicate_mapping_samples": duplicate_samples,
        "interpretation": (
            "A new representative is not isomorphic to any supplied McKay record "
            "or its colour complement, nor to earlier accepted candidates, under "
            "this canonicalizer. No result from this restricted switch family "
            "establishes catalogue completeness or global novelty."
        ),
    }
    manifest_path = root / "discovery.manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    manifest["manifest_sha256"] = _sha256(manifest_path)
    return manifest
