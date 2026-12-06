"""Generate the independently verified 656-orientation McKay inventory."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from rre.catalog_audit import write_audit


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("data/mckay_r55_42some.graph6"))
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/mckay-656"))
    parser.add_argument("--expected-records", type=int, default=328)
    args = parser.parse_args()
    result = write_audit(args.source, args.output_dir, expected_records=args.expected_records)
    summary = {key: value for key, value in result.items() if key != "rows"}
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
