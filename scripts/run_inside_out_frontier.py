from __future__ import annotations

import argparse
import hashlib
import json
import platform
from pathlib import Path
from typing import Any

from rre.graph6 import decode_graph6_catalog
from rre.inside_out import FrontierStore, run_inside_out_layers, sample_induced_seeds


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run a resumable canonical K20-K24 to K43 inside-out search."
    )
    parser.add_argument("--source-graph6", type=Path, required=True)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--seed-order", type=int, default=24)
    parser.add_argument("--samples-per-source", type=int, default=8)
    parser.add_argument("--random-seed", type=int, default=55_2026)
    parser.add_argument("--target-order", type=int, default=43)
    parser.add_argument("--max-total-masks-per-layer", type=int, default=100_000)
    parser.add_argument("--max-masks-per-source", type=int, default=10_000)
    parser.add_argument("--canonical-batch-size", type=int, default=128)
    parser.add_argument("--beam-width", type=int, default=64)
    parser.add_argument("--labelg", default="labelg")
    parser.add_argument("--colour-policy", choices=("fixed", "swap"), default="swap")
    args = parser.parse_args()

    source_bytes = args.source_graph6.read_bytes()
    source_graphs = decode_graph6_catalog(source_bytes)
    seeds = sample_induced_seeds(
        source_graphs,
        seed_order=args.seed_order,
        samples_per_source=args.samples_per_source,
        random_seed=args.random_seed,
    )
    args.database.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    seed_manifest = args.report.with_name(args.report.stem + "-seeds.jsonl")
    with seed_manifest.open("w", encoding="utf-8") as stream:
        for seed in seeds:
            stream.write(json.dumps(seed.manifest(), sort_keys=True) + "\n")

    with FrontierStore(args.database, colour_policy=args.colour_policy) as store:
        seed_registration = store.add_seed_records(
            seeds,
            canonical_batch_size=args.canonical_batch_size,
            executable=args.labelg,
        )
        campaign = run_inside_out_layers(
            store,
            seed_order=args.seed_order,
            target_order=args.target_order,
            red_degree_bounds=(18, 24) if args.target_order == 43 else None,
            max_total_masks_per_layer=args.max_total_masks_per_layer,
            max_masks_per_source=args.max_masks_per_source,
            canonical_batch_size=args.canonical_batch_size,
            beam_width=args.beam_width,
            executable=args.labelg,
        )
        frontier_counts = {
            str(order): store.state_count(order)
            for order in range(args.seed_order, args.target_order + 1)
        }

    report: dict[str, Any] = {
        "schema": "rre.inside-out-frontier-campaign",
        "schema_version": 1,
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "source_graph6_path": str(args.source_graph6),
        "source_graph6_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "source_graph_count": len(source_graphs),
        "seed_order": args.seed_order,
        "samples_per_source": args.samples_per_source,
        "random_seed": args.random_seed,
        "seed_count": len(seeds),
        "seed_manifest_path": str(seed_manifest),
        "seed_manifest_sha256": sha256(seed_manifest),
        "seed_registration": seed_registration,
        "database_path": str(args.database),
        "colour_policy": args.colour_policy,
        "frontier_counts_by_order": frontier_counts,
        "campaign": campaign,
        "interpretation": (
            "This is a sampled-seed discovery search. Canonical deduplication "
            "and exact one-vertex checks apply to stored states and supplied "
            "sources only. Beam pruning, seed sampling, or mask budgets prevent "
            "any unrestricted K43 completeness or UNSAT claim."
        ),
    }
    args.report.write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, sort_keys=True))
    print(f"database_sha256={sha256(args.database)}")
    print(f"report_sha256={sha256(args.report)}")


if __name__ == "__main__":
    main()
