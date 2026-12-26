"""Run reproducible McKay 42-vertex discovery strategies."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from rre.discovery import run_incremental_annealing_search, run_mutation_search
from rre.graph6 import decode_graph6_catalog
from rre.k42_moves import run_k42_kempe_discovery


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", type=Path, default=Path("data/mckay_r55_42some.graph6"))
    parser.add_argument("--output-dir", type=Path, default=Path("runs/mckay42-discovery"))
    parser.add_argument(
        "--strategy", choices=("incremental-annealing", "edge-mutation", "kempe-cycle"),
        default="incremental-annealing",
    )
    parser.add_argument("--seed", type=int, default=20261206)
    parser.add_argument("--attempts", type=int, default=2)
    parser.add_argument("--iterations-per-stage", type=int, default=150_000)
    parser.add_argument("--max-retries-per-stage", type=int, default=2)
    parser.add_argument("--time-budget-seconds", type=int, default=4_800)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--trials", type=int, default=50)
    parser.add_argument("--flips-per-trial", type=int, default=2)
    parser.add_argument("--cycle-lengths", type=int, nargs="+", default=[4, 6, 8])
    parser.add_argument("--labelg", default="labelg")
    parser.add_argument(
        "--labelled-colours", action="store_true",
        help="Do not identify a graph with its global colour complement.",
    )
    args = parser.parse_args()
    graphs = decode_graph6_catalog(args.catalog.read_bytes())
    if len(graphs) != 328 or any(graph.n != 42 for graph in graphs):
        raise ValueError("expected the pinned 328-record, 42-vertex McKay source corpus")
    allow_colour_swap = not args.labelled_colours
    if args.strategy == "incremental-annealing":
        result = run_incremental_annealing_search(
            graphs, args.output_dir,
            attempts=args.attempts,
            iterations_per_stage=args.iterations_per_stage,
            seed=args.seed,
            max_retries_per_stage=args.max_retries_per_stage,
            time_budget_seconds=args.time_budget_seconds,
            allow_colour_swap=allow_colour_swap,
            resume=args.resume,
        )
    elif args.strategy == "edge-mutation":
        if args.trials < 0 or args.flips_per_trial < 1 or args.flips_per_trial > 861:
            parser.error("trials must be >=0 and flips-per-trial must be in [1, 861]")
        result = run_mutation_search(
            graphs, args.output_dir, trials=args.trials, seed=args.seed,
            flips_per_trial=args.flips_per_trial,
            allow_colour_swap=allow_colour_swap,
        )
    else:
        if args.trials < 0:
            parser.error("trials must be >=0")
        result = run_k42_kempe_discovery(
            tuple(graphs), args.output_dir, trials=args.trials, seed=args.seed,
            cycle_lengths=tuple(args.cycle_lengths), labelg=args.labelg,
            allow_colour_swap=allow_colour_swap,
        )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
