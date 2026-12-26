#!/usr/bin/env python3
"""Run the reproducible shared-start K42 energy-landscape comparison."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from rre.graph6 import decode_graph6_catalog
from rre.landscape import run_energy_landscape_campaign


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path("data/mckay_r55_42some.graph6"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--starts", type=int, default=8)
    parser.add_argument("--proposals-per-start", type=int, default=500)
    parser.add_argument("--local-probe-trials", type=int, default=64)
    parser.add_argument("--escape-steps", type=int, default=128)
    parser.add_argument("--perturbation-edges", type=int, default=3)
    parser.add_argument("--seed", type=int, default=20261226)
    args = parser.parse_args()

    raw_catalog = args.catalog.read_bytes()
    graphs = decode_graph6_catalog(raw_catalog)
    if any(graph.n != 42 for graph in graphs):
        parser.error("catalogue must contain only 42-vertex graphs")
    summary = run_energy_landscape_campaign(
        graphs,
        args.output_dir,
        starts=args.starts,
        proposals_per_start=args.proposals_per_start,
        local_probe_trials=args.local_probe_trials,
        escape_steps=args.escape_steps,
        perturbation_edges=args.perturbation_edges,
        seed=args.seed,
    )
    manifest = {
        "schema": "rre.k42-energy-landscape-manifest/v1",
        "catalogue": str(args.catalog),
        "catalogue_sha256": hashlib.sha256(raw_catalog).hexdigest(),
        "source_graph_count": len(graphs),
        "campaign_summary_sha256": hashlib.sha256(
            (args.output_dir / "energy_landscape.json").read_bytes()
        ).hexdigest(),
        "seed": args.seed,
        "starts": args.starts,
        "proposals_per_start": args.proposals_per_start,
        "local_probe_trials": args.local_probe_trials,
        "escape_steps": args.escape_steps,
        "perturbation_edges": args.perturbation_edges,
        "move_families": ["four-cycle", "kempe-cycle", "multi-edge"],
        "scope": summary["scope"],
    }
    (args.output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "output_dir": str(args.output_dir),
        "families": {
            name: {
                "runs": value["runs"],
                "best_energy_distribution": value["best_energy_distribution"],
                "sampled_local_minima": value["sampled_local_minima"],
                "escape_successes": value["escape_successes"],
            }
            for name, value in summary["families"].items()
        },
        "manifest_sha256": hashlib.sha256(
            (args.output_dir / "manifest.json").read_bytes()
        ).hexdigest(),
    }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
