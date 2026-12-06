"""Independent audit and complement closure for the McKay 42-vertex corpus."""
from __future__ import annotations

import csv
import hashlib
import io
import json
from collections import Counter
from itertools import combinations
from pathlib import Path
from typing import Any

from .graph import Graph
from .graph6 import decode_graph6_catalog
from .verify import verify_graph

SOURCE_PAGE = "https://users.cecs.anu.edu.au/~bdm/data/ramsey.html"
SOURCE_FILE = "https://users.cecs.anu.edu.au/~bdm/data/r55_42some.g6"
EXPECTED_SOURCE_RECORDS = 328
EXPECTED_SOURCE_BYTES = 47888
EXPECTED_SOURCE_SHA256 = "067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb"
EXPECTED_ORDER = 42
INVENTORY_FIELDS = (
    "source_record_id", "complement_pair_id", "orientation", "graph6",
    "vertices", "edges", "degree_sequence", "degree_histogram",
    "labelled_graph_sha256", "independent_verifier", "rre_verifier",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def complement_graph(graph: Graph) -> Graph:
    """Return the colour complement, preserving the vertex labels."""
    return Graph.from_edges(
        graph.n,
        ((u, v) for u in range(graph.n) for v in range(u + 1, graph.n)
         if not (graph.adjacency[u] & (1 << v))),
    )


def encode_graph6(graph: Graph) -> bytes:
    """Encode a simple graph using the graph6 small-order format."""
    if graph.n > 62:
        raise ValueError("graph6 small-order encoder supports at most 62 vertices")
    bits = [
        1 if graph.adjacency[u] & (1 << v) else 0
        for v in range(1, graph.n) for u in range(v)
    ]
    while len(bits) % 6:
        bits.append(0)
    payload = bytearray([graph.n + 63])
    for offset in range(0, len(bits), 6):
        value = 0
        for bit in bits[offset:offset + 6]:
            value = (value << 1) | bit
        payload.append(value + 63)
    return bytes(payload)


def _independent_has_k5(adjacency: tuple[int, ...]) -> bool:
    """Independent recursive clique checker; does not call RRE's verifier."""
    target = 5

    def visit(candidates: int, chosen: int) -> bool:
        if chosen == target:
            return True
        if candidates.bit_count() < target - chosen:
            return False
        while candidates:
            bit = candidates & -candidates
            candidates ^= bit
            vertex = bit.bit_length() - 1
            if visit(candidates & adjacency[vertex], chosen + 1):
                return True
        return False

    return visit((1 << len(adjacency)) - 1, 0)


def independent_verify(graph: Graph) -> dict[str, Any]:
    """Check red and blue K5s with this module's separate implementation."""
    full = (1 << graph.n) - 1
    red = graph.adjacency
    blue = tuple(full & ~(1 << v) & ~row for v, row in enumerate(red))
    red_k5 = _independent_has_k5(red)
    blue_k5 = _independent_has_k5(blue)
    return {
        "valid": not red_k5 and not blue_k5,
        "red_k5": red_k5,
        "blue_k5": blue_k5,
    }


def audit_graphs(graphs: tuple[Graph, ...], *, expected_order: int = EXPECTED_ORDER
                 ) -> tuple[list[dict[str, Any]], bytes]:
    """Verify source records and complements, returning 2N inventory rows."""
    if not graphs:
        raise ValueError("catalog is empty")
    if len(set(encode_graph6(graph) for graph in graphs)) != len(graphs):
        raise ValueError("catalog contains duplicate graph6 records")
    rows: list[dict[str, Any]] = []
    oriented_records: list[bytes] = []
    for index, source_graph in enumerate(graphs, start=1):
        if source_graph.n != expected_order:
            raise ValueError(
                f"record {index} has order {source_graph.n}, expected {expected_order}"
            )
        for orientation, graph in (
            ("source", source_graph),
            ("complement", complement_graph(source_graph)),
        ):
            independent = independent_verify(graph)
            rre = verify_graph(graph)
            if not independent["valid"] or not rre["valid"]:
                raise ValueError(
                    f"record {index} ({orientation}) contains a monochromatic K5"
                )
            if independent["valid"] != rre["valid"]:
                raise RuntimeError("independent verifier disagrees with RRE verifier")
            encoded = encode_graph6(graph)
            # Round-trip through the strict production decoder.
            from .graph6 import decode_graph6
            if decode_graph6(encoded) != graph:
                raise RuntimeError("graph6 encoder round-trip mismatch")
            degrees = sorted(row.bit_count() for row in graph.adjacency)
            histogram = dict(sorted(Counter(degrees).items()))
            rows.append({
                "source_record_id": index,
                "complement_pair_id": f"mckay-{index:03d}",
                "orientation": orientation,
                "graph6": encoded.decode("ascii"),
                "vertices": graph.n,
                "edges": graph.edge_count,
                "degree_sequence": json.dumps(degrees, separators=(",", ":")),
                "degree_histogram": json.dumps(histogram, sort_keys=True, separators=(",", ":")),
                "labelled_graph_sha256": graph.digest(),
                "independent_verifier": "PASS",
                "rre_verifier": "PASS",
            })
            oriented_records.append(encoded)
        if complement_graph(complement_graph(source_graph)) != source_graph:
            raise RuntimeError(f"complement involution failed for source record {index}")
    return rows, b"".join(record + b"\n" for record in oriented_records)


def render_inventory(rows: list[dict[str, Any]]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=INVENTORY_FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def audit_catalog_bytes(raw: bytes, *, expected_records: int | None = EXPECTED_SOURCE_RECORDS
                        ) -> dict[str, Any]:
    graphs = decode_graph6_catalog(raw)
    if expected_records is not None and len(graphs) != expected_records:
        raise ValueError(f"expected {expected_records} records, found {len(graphs)}")
    rows, oriented_graph6 = audit_graphs(graphs)
    if len(rows) != 2 * len(graphs):
        raise RuntimeError("oriented inventory cardinality mismatch")
    inventory = render_inventory(rows)
    return {
        "source_record_count": len(graphs),
        "oriented_record_count": len(rows),
        "source_sha256": sha256_bytes(raw),
        "inventory_bytes": inventory,
        "oriented_graph6_bytes": oriented_graph6,
        "inventory_sha256": sha256_bytes(inventory),
        "oriented_graph6_sha256": sha256_bytes(oriented_graph6),
        "rows": rows,
    }


def write_audit(source_path: str | Path, output_dir: str | Path, *,
                expected_records: int | None = EXPECTED_SOURCE_RECORDS) -> dict[str, Any]:
    source = Path(source_path)
    output = Path(output_dir)
    raw = source.read_bytes()
    if expected_records == EXPECTED_SOURCE_RECORDS:
        if len(raw) != EXPECTED_SOURCE_BYTES:
            raise ValueError(f"pinned source byte count mismatch: {len(raw)}")
        if sha256_bytes(raw) != EXPECTED_SOURCE_SHA256:
            raise ValueError("pinned McKay source SHA-256 mismatch")
    result = audit_catalog_bytes(raw, expected_records=expected_records)
    output.mkdir(parents=True, exist_ok=True)
    inventory_path = output / "mckay_656_inventory.csv"
    graph6_path = output / "mckay_656_oriented.graph6"
    inventory_path.write_bytes(result["inventory_bytes"])
    graph6_path.write_bytes(result["oriented_graph6_bytes"])
    manifest = {
        "schema": "rre.mckay-42-oriented-inventory",
        "schema_version": 1,
        "source_page": SOURCE_PAGE,
        "source_file": SOURCE_FILE,
        "source_filename": source.name,
        "source_bytes": len(raw),
        "source_records": result["source_record_count"],
        "oriented_records": result["oriented_record_count"],
        "vertices_per_record": EXPECTED_ORDER,
        "source_sha256": result["source_sha256"],
        "pinned_source_sha256": EXPECTED_SOURCE_SHA256,
        "inventory_file": inventory_path.name,
        "inventory_sha256": result["inventory_sha256"],
        "oriented_graph6_file": graph6_path.name,
        "oriented_graph6_sha256": result["oriented_graph6_sha256"],
        "verification": {
            "independent_verifier": "PASS for every source and complement record",
            "rre_verifier": "PASS for every source and complement record",
            "complement_involution": "PASS for every source record",
            "graph6_round_trip": "PASS for every oriented record",
        },
        "interpretation": (
            "Validates this supplied 328-record corpus and its 328 colour "
            "complements; it does not establish catalogue completeness."
        ),
    }
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    (output / "mckay_656_manifest.json").write_bytes(manifest_bytes)
    return {**manifest, "manifest_sha256": sha256_bytes(manifest_bytes)}
