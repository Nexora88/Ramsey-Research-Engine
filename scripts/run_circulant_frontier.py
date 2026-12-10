"""Run resumable SAT frontier expansion from circulant seeds."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from rre.graph6 import decode_graph6
from rre.layered_search import run_circulant_frontier


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start-order", type=int, default=20)
    parser.add_argument("--target-order", type=int, default=24)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--seed-graph6", type=Path, help="pre-generated seed catalogue for start_order")
    parser.add_argument("--max-seed-cores", type=int, default=100)
    parser.add_argument("--max-models-per-core", type=int, default=100)
    parser.add_argument("--max-frontier", type=int, default=1000)
    parser.add_argument("--conflict-budget", type=int)
    parser.add_argument("--drat-trim", default="drat-trim")
    parser.add_argument("--labelg", default="labelg")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    seeds = None
    seed_catalogue_sha256 = None
    if args.seed_graph6 is not None:
        seed_bytes = args.seed_graph6.read_bytes()
        seed_catalogue_sha256 = hashlib.sha256(seed_bytes).hexdigest()
        seeds = [
            decode_graph6(line.strip())
            for line in seed_bytes.splitlines()
            if line.strip() and not line.startswith(b">>")
        ]
    report = run_circulant_frontier(
        start_order=args.start_order,
        target_order=args.target_order,
        ledger_path=args.ledger,
        max_seed_cores=args.max_seed_cores,
        max_unique_models_per_core=args.max_models_per_core,
        max_frontier=args.max_frontier,
        conflict_budget=args.conflict_budget,
        drat_trim=args.drat_trim,
        labelg=args.labelg,
        seed_graphs=seeds,
        seed_catalogue_sha256=seed_catalogue_sha256,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["all_layers_proof_verified"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
