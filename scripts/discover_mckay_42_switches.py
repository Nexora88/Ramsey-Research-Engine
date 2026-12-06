from __future__ import annotations

import argparse
import json

from rre.vertex_switch_discovery import run_vertex_switch_discovery


def main() -> None:
    parser = argparse.ArgumentParser(description="Search one-vertex cut switches of McKay 42-cores")
    parser.add_argument("--output-dir", default="artifacts/mckay-42-switch-discovery")
    parser.add_argument("--catalog", default="data/mckay_r55_42some.graph6")
    parser.add_argument("--provenance", default="data/mckay_r55_42some.yml")
    parser.add_argument("--labelg", default="labelg")
    args = parser.parse_args()
    result = run_vertex_switch_discovery(
        args.output_dir, catalog_path=args.catalog,
        provenance_path=args.provenance, labelg=args.labelg,
    )
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
