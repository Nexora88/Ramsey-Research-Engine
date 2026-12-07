from __future__ import annotations

import argparse
import json

from rre.ai_guided_sat import run_ai_guided_k43


def main() -> None:
    parser = argparse.ArgumentParser(description="Proof-preserving AI-guided exact K43 cube campaign")
    parser.add_argument("--output-dir", default="artifacts/ai-guided-k43")
    parser.add_argument("--cube-depth", type=int, default=4)
    parser.add_argument("--conflict-budget-per-cube", type=int, default=100_000_000)
    parser.add_argument("--drat-trim-checker", required=True)
    parser.add_argument("--no-resume", action="store_true")
    parser.add_argument("--cube-index", type=int, help="Run only this zero-based cube index")
    args = parser.parse_args()
    result = run_ai_guided_k43(
        args.output_dir, cube_depth=args.cube_depth,
        conflict_budget_per_cube=args.conflict_budget_per_cube,
        drat_trim_checker=args.drat_trim_checker, resume=not args.no_resume,
        cube_indices=[args.cube_index] if args.cube_index is not None else None,
    )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
