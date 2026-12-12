"""Generate independently checked circulant K20--K24 seed catalogues."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from rre.catalog_audit import encode_graph6
from rre.core_generators import circulant_candidate_count, generate_circulant_cores
from rre.verify import find_monochromatic_k5


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--orders", type=int, nargs="+", default=[20, 21, 22, 23, 24])
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--max-candidates", type=int)
    parser.add_argument("--max-cores", type=int)
    parser.add_argument("--labelg", default="labelg")
    parser.add_argument("--no-canonical-dedup", action="store_true")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    for order in args.orders:
        records = []
        for graph in generate_circulant_cores(
            order,
            max_candidates=args.max_candidates,
            max_cores=args.max_cores,
            canonical_deduplicate=not args.no_canonical_dedup,
            labelg=args.labelg,
        ):
            if find_monochromatic_k5(graph) is not None:
                raise RuntimeError("generator emitted a graph rejected by independent K5 validation")
            records.append(encode_graph6(graph))
        payload = b"".join(record + b"\n" for record in records)
        output = args.output_dir / f"circulant-k{order}.graph6"
        output.write_bytes(payload)
        manifest = {
            "generator": "RRE cyclic-distance circulant family",
            "order": order,
            "candidate_space_size": circulant_candidate_count(order),
            "max_candidates": args.max_candidates,
            "max_cores": args.max_cores,
            "canonical_deduplicate": not args.no_canonical_dedup,
            "valid_core_count": len(records),
            "graph6_sha256": hashlib.sha256(payload).hexdigest(),
            "scope": "structured circulant subfamily; not a complete K_m census",
        }
        (args.output_dir / f"circulant-k{order}.manifest.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        print(json.dumps(manifest, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
