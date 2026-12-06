"""Run the reproducible McKay 42-vertex mutation/discovery baseline."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from rre.discovery import run_mutation_search
from rre.graph6 import decode_graph6_catalog


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", type=Path, default=Path("data/mckay_r55_42some.graph6"))
    parser.add_argument("--output-dir", type=Path, default=Path("runs/mckay42-mutation"))
    parser.add_argument("--trials", type=int, default=50)
    parser.add_argument("--seed", type=int, default=20261206)
    parser.add_argument("--flips-per-trial", type=int, default=2)
    parser.add_argument("--labelled-colours", action="store_true",
                        help="Do not identify a graph with its global colour complement.")
    args = parser.parse_args()
    if args.trials < 0 or args.flips_per_trial < 1 or args.flips_per_trial > 861:
        parser.error("trials must be >=0 and flips-per-trial must be in [1, 861]")
    graphs = decode_graph6_catalog(args.catalog.read_bytes())
    if len(graphs) != 328 or any(graph.n != 42 for graph in graphs):
        raise ValueError("expected the pinned 328-record, 42-vertex McKay source corpus")
    result = run_mutation_search(
        graphs, args.output_dir, trials=args.trials, seed=args.seed,
        flips_per_trial=args.flips_per_trial,
        allow_colour_swap=not args.labelled_colours,
    )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
