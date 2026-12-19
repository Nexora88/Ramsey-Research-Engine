"""Run a tiny contradictory SMS smoke test; this is not an R(5,5) result."""
from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from rre.sms_integration import build_sms_k5_dimacs, run_smsg


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smsg", type=Path, required=True)
    args = parser.parse_args()
    all_edges = tuple((u, v) for u in range(5) for v in range(u + 1, 5))
    dimacs, metadata = build_sms_k5_dimacs(5, force_red_edges=all_edges)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "forced-red-k5.cnf"
        path.write_text(dimacs, encoding="ascii")
        result = run_smsg(args.smsg, path, 5, timeout_seconds=120)
    if result["status"] != "UNSAT":
        raise SystemExit(f"SMS smoke test inconclusive or failed: {result}")
    print({"metadata": metadata, "result": result["status"],
           "interpretation": "expected contradiction in a forced-red K5 toy instance"})
    

if __name__ == "__main__":
    main()
