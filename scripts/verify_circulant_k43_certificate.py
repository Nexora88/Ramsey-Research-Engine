#!/usr/bin/env python3
"""Independent direct-edge verifier for the exhaustive K43 circulant census."""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path


N = 43
MASK_COUNT = 1 << 20


def edge_is_red(mask: int, u: int, v: int) -> bool:
    distance = min((v - u) % N, (u - v) % N)
    return distance <= 20 and bool((mask >> (distance - 1)) & 1)


def verify(witness_path: Path, summary_path: Path) -> dict[str, object]:
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if summary["colour_complement_representatives"] != MASK_COUNT:
        raise ValueError("unexpected colour-complement representative count")

    red_count = 0
    blue_count = 0
    expected_count = 0
    last_mask = -1

    with witness_path.open(newline="", encoding="utf-8") as stream:
        rows = iter(csv.DictReader(stream))
        for mask in range(MASK_COUNT):
            degree = 2 * mask.bit_count()
            if not 18 <= degree <= 24:
                continue

            try:
                row = next(rows)
            except StopIteration as exc:
                raise ValueError(f"missing witness for mask {mask}") from exc

            observed_mask = int(row["mask"])
            if observed_mask != mask or observed_mask <= last_mask:
                raise ValueError(
                    f"mask coverage/order mismatch: expected {mask}, got {observed_mask}"
                )
            last_mask = observed_mask

            colour = row["color"]
            vertices = [
                0,
                int(row["a"]),
                int(row["b"]),
                int(row["c"]),
                int(row["d"]),
            ]
            if len(set(vertices)) != 5 or any(v < 0 or v >= N for v in vertices):
                raise ValueError(f"invalid K5 vertex set for mask {mask}: {vertices}")
            if vertices != sorted(vertices):
                raise ValueError(f"witness vertices are not strictly ordered: {vertices}")

            edge_colours = [
                edge_is_red(mask, u, v)
                for u, v in itertools.combinations(vertices, 2)
            ]
            if colour == "R":
                if not all(edge_colours):
                    raise ValueError(f"invalid red K5 witness for mask {mask}")
                red_count += 1
            elif colour == "B":
                if any(edge_colours):
                    raise ValueError(f"invalid blue K5 witness for mask {mask}")
                blue_count += 1
            else:
                raise ValueError(f"unknown witness colour {colour!r}")
            expected_count += 1

        try:
            extra = next(rows)
        except StopIteration:
            extra = None
        if extra is not None:
            raise ValueError(f"unexpected extra witness row: {extra}")

    if expected_count != summary["degree_feasible_representatives"]:
        raise ValueError("degree-feasible witness count disagrees with C++ summary")
    if red_count != summary["red_k5_witnesses"]:
        raise ValueError("red witness count disagrees with C++ summary")
    if blue_count != summary["blue_k5_witnesses"]:
        raise ValueError("blue witness count disagrees with C++ summary")
    if red_count + blue_count != expected_count:
        raise ValueError("some degree-feasible mask has no monochromatic K5 witness")
    if summary["unexcluded_circulants"] != 0:
        raise ValueError("C++ census reported an unexcluded circulant")

    return {
        "schema": "rre.circulant-k43-independent-verification/v1",
        "verified": True,
        "canonical_representatives": MASK_COUNT,
        "degree_excluded_representatives": MASK_COUNT - expected_count,
        "degree_feasible_representatives": expected_count,
        "red_k5_witnesses": red_count,
        "blue_k5_witnesses": blue_count,
        "unexcluded_circulants": 0,
        "witness_file_bytes": witness_path.stat().st_size,
        "witness_file_sha256": hashlib.sha256(witness_path.read_bytes()).hexdigest(),
        "summary_file_sha256": hashlib.sha256(summary_path.read_bytes()).hexdigest(),
        "checker": "Python direct edge-colour test over all ten K5 edges",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--witnesses", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.witnesses, args.summary)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
