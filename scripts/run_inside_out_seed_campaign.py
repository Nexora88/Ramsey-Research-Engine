"""Reproducible induced-seed campaign over the pinned McKay 42-core catalogue."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import networkx as nx

from rre.canonical import canonicalize_graphs
from rre.graph6 import decode_graph6_catalog, encode_graph6_extended
from rre.inside_out import sample_induced_seeds
from rre.verify import find_monochromatic_k5

EXPECTED_CATALOG_SHA256 = "067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb"
EXPECTED_RECORDS = 328


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", default="data/mckay_r55_42some.graph6")
    parser.add_argument("--order", type=int, choices=(22, 24, 26), required=True)
    parser.add_argument("--samples-per-source", type=int, default=2)
    parser.add_argument("--random-seed", type=int, default=55_2026)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--labelg", default="labelg")
    args = parser.parse_args()

    catalog_path = Path(args.catalog)
    catalog_bytes = catalog_path.read_bytes()
    catalog_hash = sha256(catalog_bytes)
    if catalog_hash != EXPECTED_CATALOG_SHA256:
        raise SystemExit(f"catalog SHA-256 mismatch: {catalog_hash}")
    sources = decode_graph6_catalog(catalog_bytes)
    if len(sources) != EXPECTED_RECORDS:
        raise SystemExit(f"expected {EXPECTED_RECORDS} graph6 records, got {len(sources)}")
    if any(graph.n != 42 for graph in sources):
        raise SystemExit("catalog contains a graph whose order is not 42")

    # Revalidate every source before extracting any induced seed.
    invalid = [
        {"index": i, "sha256": graph.digest(), "witness": find_monochromatic_k5(graph)}
        for i, graph in enumerate(sources)
        if find_monochromatic_k5(graph) is not None
    ]
    if invalid:
        raise SystemExit(json.dumps({"invalid_sources": invalid[:10]}, indent=2))

    seeds = sample_induced_seeds(
        sources,
        seed_order=args.order,
        samples_per_source=args.samples_per_source,
        random_seed=args.random_seed,
    )
    if not seeds:
        raise SystemExit("seed extraction unexpectedly returned no records")
    if any(seed.graph.n != args.order or find_monochromatic_k5(seed.graph) is not None
           for seed in seeds):
        raise SystemExit("independent seed validation failed")

    # canonicalize_graphs verifies every labelg output with a NetworkX isomorphism map.
    canonical = canonicalize_graphs(
        [seed.graph for seed in seeds],
        executable=args.labelg,
        colour_policy="swap",
    )
    rows: list[dict[str, Any]] = []
    unique: dict[str, str] = {}
    for seed, record in zip(seeds, canonical, strict=True):
        unique.setdefault(record.canonical_graph6, record.canonical_sha256)
        rows.append({
            **seed.manifest(),
            "canonical_graph6": record.canonical_graph6,
            "canonical_sha256": record.canonical_sha256,
            "colour_orientation": record.colour_orientation,
            "independent_k5_validation": "passed",
            "canonicalizer_isomorphism_validation": "passed",
        })

    labelg_path = shutil.which(args.labelg)
    if labelg_path is None:
        raise SystemExit(f"labelg executable not found: {args.labelg}")
    labelg_version = subprocess.run(
        [labelg_path, "-help"], capture_output=True, text=True, check=False
    )
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    raw_lines = b"".join(
        encode_graph6_extended(seed.graph) + b"\n" for seed in seeds
    )
    canonical_lines = b"".join(
        value.encode("ascii") + b"\n" for value in sorted(unique)
    )
    (output / f"seeds-{args.order}.graph6").write_bytes(raw_lines)
    (output / f"canonical-{args.order}.graph6").write_bytes(canonical_lines)
    records_bytes = (json.dumps(rows, sort_keys=True, indent=2) + "\n").encode()
    (output / f"records-{args.order}.json").write_bytes(records_bytes)

    manifest: dict[str, Any] = {
        "schema_version": 1,
        "experiment": "mckay-induced-seed-extraction",
        "order": args.order,
        "catalog_path": str(catalog_path),
        "catalog_sha256": catalog_hash,
        "source_records": len(sources),
        "source_k5_validation": "328/328 passed",
        "samples_per_source": args.samples_per_source,
        "random_seed": args.random_seed,
        "strategies": ["degree-low", "degree-high", "random"],
        "random_samples_requested_per_source": args.samples_per_source,
        "raw_seed_records": len(rows),
        "canonical_isomorphism_classes_colour_swap": len(unique),
        "duplicate_records": len(rows) - len(unique),
        "seed_k5_validation": "all passed",
        "canonicalizer": {
            "requested": args.labelg,
            "resolved_path": labelg_path,
            "binary_sha256": sha256(Path(labelg_path).read_bytes()),
            "help_exit_code": labelg_version.returncode,
            "help_output": (labelg_version.stdout + labelg_version.stderr)[:2000],
            "networkx_version": nx.__version__,
            "policy": "colour-swap quotient",
            "isomorphism_mapping_independently_verified": True,
        },
        "runtime": {
            "python": sys.version,
            "platform": platform.platform(),
        },
        "outputs": {
            f"seeds-{args.order}.graph6": sha256(raw_lines),
            f"canonical-{args.order}.graph6": sha256(canonical_lines),
            f"records-{args.order}.json": sha256(records_bytes),
        },
        "scope": (
            "Only the recorded induced subsets of the 328 supplied McKay cores. "
            "Not a complete R(4,5,n) catalogue, not a complete K42 census, "
            "and not an exhaustive K43 search."
        ),
    }
    manifest_bytes = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()
    (output / f"manifest-{args.order}.json").write_bytes(manifest_bytes)
    (output / f"SHA256SUMS-{args.order}.txt").write_text(
        "".join(f"{value}  {name}\n" for name, value in manifest["outputs"].items())
        + f"{sha256(manifest_bytes)}  manifest-{args.order}.json\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
