from __future__ import annotations

import argparse
import json
from pathlib import Path

from rre.extension import load_mckay_cores
from rre.source_guided import run_source_guided_campaign


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path("data/mckay_r55_42some.graph6"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--trials", type=int, default=8)
    parser.add_argument("--seed", type=int, default=20261225)
    parser.add_argument("--annealing-iterations", type=int, default=100_000)
    parser.add_argument("--cycles-per-trial", type=int, default=16)
    parser.add_argument("--perturbation-sizes", type=int, nargs="+", default=[1, 2, 4, 8])
    args = parser.parse_args()
    if min(args.trials, args.annealing_iterations) < 0 or args.trials == 0:
        parser.error("trials must be positive and iterations non-negative")
    if args.cycles_per_trial < 0 or any(size < 0 or size > 861 for size in args.perturbation_sizes):
        parser.error("cycle budget and perturbation sizes are outside their valid ranges")

    catalog = load_mckay_cores(args.catalog)
    summary = run_source_guided_campaign(
        catalog,
        args.output_dir,
        trials=args.trials,
        seed=args.seed,
        perturbation_sizes=tuple(args.perturbation_sizes),
        annealing_iterations=args.annealing_iterations,
        cycles_per_trial=args.cycles_per_trial,
        allow_colour_swap=True,
    )
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
