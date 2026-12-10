"""Audit supplied R(4,5,n) graph6 catalogues against the 2026 paper counts."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from rre.graph6 import decode_graph6
from rre.paper_reproduction import audit_r45_census


def read_graph6(path: Path):
    with path.open("rb") as stream:
        for line_number, line in enumerate(stream, 1):
            value = line.strip()
            if not value or value.startswith(b">>"):
                continue
            try:
                yield decode_graph6(value)
            except Exception as exc:
                raise ValueError(f"invalid graph6 at {path}:{line_number}") from exc


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--order", type=int, choices=(21, 22, 23, 24), required=True)
    parser.add_argument("--input", type=Path, required=True, help="graph6 file for the selected order")
    parser.add_argument("--labelg", default="labelg")
    parser.add_argument("--source-url", default="", help="URL or publication data citation for the input catalogue")
    parser.add_argument("--batch-size", type=int, default=256)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    input_bytes = args.input.read_bytes()
    result = audit_r45_census(
        read_graph6(args.input), order=args.order,
        labelg=args.labelg, batch_size=args.batch_size,
    )
    result["input_file"] = str(args.input)
    result["input_file_sha256"] = hashlib.sha256(input_bytes).hexdigest()
    result["source_url"] = args.source_url
    result["canonicalizer_executable"] = args.labelg
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
