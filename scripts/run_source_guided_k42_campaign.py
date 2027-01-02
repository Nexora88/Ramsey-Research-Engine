from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from rre.extension import load_mckay_cores
from rre.graph6 import decode_graph6_catalog
from rre.source_guided import run_source_guided_campaign
from scripts.run_novel_k42_extension_campaign import test_candidate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, default=Path("data/mckay_r55_42some.graph6"))
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--trials", type=int, default=32)
    parser.add_argument("--seed", type=int, default=20261225)
    parser.add_argument("--annealing-iterations", type=int, default=100_000)
    parser.add_argument("--cycles-per-trial", type=int, default=16)
    parser.add_argument("--drat-trim-checker", type=Path, required=True)
    parser.add_argument("--proof-timeout-seconds", type=int, default=1800)
    parser.add_argument("--perturbation-sizes", type=int, nargs="+", default=[1, 2, 4, 8])
    args = parser.parse_args()
    if min(args.trials, args.annealing_iterations) < 0 or args.trials == 0:
        parser.error("trials must be positive and iterations non-negative")
    if args.proof_timeout_seconds < 1:
        parser.error("proof timeout must be positive")
    if args.cycles_per_trial < 0 or any(
        size < 0 or size > 861 for size in args.perturbation_sizes
    ):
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
    candidate_path = args.output_dir / "new_k42_candidates.graph6"
    candidates = (
        decode_graph6_catalog(candidate_path.read_bytes())
        if candidate_path.exists() else []
    )
    sat_results = []
    for index, candidate in enumerate(candidates, start=1):
        result = test_candidate(
            candidate,
            args.output_dir / "fixed-core-extensions",
            str(args.drat_trim_checker),
            args.proof_timeout_seconds,
        )
        result["candidate_index"] = index
        sat_results.append(result)
    summary["exact_k43_extension_tests"] = sat_results
    summary["exact_k43_candidates_tested"] = len(sat_results)
    summary["verified_k43_witness_found"] = any(
        item.get("verified_k43_witness") for item in sat_results
    )
    summary_path = args.output_dir / "summary.json"
    summary_path.write_text(
        json.dumps(summary, indent=2, sort_keys=True) + chr(10), encoding="utf-8"
    )
    checksum_lines = []
    for path in sorted(args.output_dir.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS.txt":
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            checksum_lines.append(
                f"{digest}  {path.relative_to(args.output_dir).as_posix()}" + chr(10)
            )
    (args.output_dir / "SHA256SUMS.txt").write_text(
        "".join(checksum_lines), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
