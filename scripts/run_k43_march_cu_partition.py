"""Run a pinned March_cu partition audit on the full order-43 Ramsey CNF."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import time
from typing import Any

from rre.cube_and_conquer import (
    parse_march_cu_cubes,
    read_dimacs_header,
    sha256_file,
    verify_cube_partition,
)


MARCH_CU_COMMIT = "705b60c6491ef2b61988b3ce6ac674be1b90571d"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-cnf", type=Path, required=True)
    parser.add_argument("--march-cu", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--timeout-seconds", type=int, default=18000)
    args = parser.parse_args()
    if args.timeout_seconds < 1:
        parser.error("timeout must be positive")
    if not args.parent_cnf.is_file() or not args.march_cu.is_file():
        raise FileNotFoundError("parent CNF and March_cu executable must exist")

    output = args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    variables, clauses = read_dimacs_header(args.parent_cnf)
    parent_hash = sha256_file(args.parent_cnf)
    partition_path = output / "march-cubes.icnf"
    stdout_path = output / "march.stdout.txt"
    stderr_path = output / "march.stderr.txt"

    started = time.monotonic()
    timed_out = False
    try:
        import resource

        def _unlimited_stack() -> None:
            resource.setrlimit(resource.RLIMIT_STACK, (resource.RLIM_INFINITY, resource.RLIM_INFINITY))

        process = subprocess.run(
            [str(args.march_cu), str(args.parent_cnf), "-o", str(partition_path)],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=args.timeout_seconds,
            preexec_fn=_unlimited_stack,
        )
        return_code: int | None = process.returncode
        stdout, stderr = process.stdout or "", process.stderr or ""
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        return_code = None
        stdout = (
            exc.stdout.decode("utf-8", errors="replace")
            if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        )
        stderr = (
            exc.stderr.decode("utf-8", errors="replace")
            if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        )
    stdout_path.write_text(stdout, encoding="utf-8")
    stderr_path.write_text(stderr, encoding="utf-8")

    result: dict[str, Any] = {
        "schema": "rre.k43-march-cu-partition-audit/v1",
        "order": 43,
        "parent_cnf": str(args.parent_cnf),
        "parent_cnf_sha256": parent_hash,
        "parent_variables": variables,
        "parent_clauses": clauses,
        "march_cu_source_commit": MARCH_CU_COMMIT,
        "march_cu_binary_sha256": sha256_file(args.march_cu),
        "march_cu_return_code": return_code,
        "march_cu_timed_out": timed_out,
        "march_cu_elapsed_seconds": round(time.monotonic() - started, 3),
        "march_stdout_sha256": sha256_file(stdout_path),
        "march_stderr_sha256": sha256_file(stderr_path),
        "march_stderr_excerpt": stderr[-12000:],
        "march_stdout_excerpt": stdout[-4000:],
        "status": "partition_failed",
    }

    if not timed_out and return_code == 0 and partition_path.is_file():
        cubes = parse_march_cu_cubes(partition_path, variable_count=variables)
        partition = verify_cube_partition(cubes, variable_count=variables)
        depths = Counter(len(cube) for cube in cubes)
        literal_frequency = Counter(abs(literal) for cube in cubes for literal in cube)
        result.update({
            "status": "partition_verified",
            "partition_file": partition_path.name,
            "partition_sha256": sha256_file(partition_path),
            "partition_bytes": partition_path.stat().st_size,
            "partition": partition,
            "cube_depth_min": min(depths),
            "cube_depth_max": max(depths),
            "cube_depth_histogram": {str(k): depths[k] for k in sorted(depths)},
            "most_frequently_split_variables": [
                {"variable": variable, "cube_occurrences": count}
                for variable, count in literal_frequency.most_common(25)
            ],
            "child_solving_status": "not_started",
            "interpretation": (
                "March_cu produced a variable-depth, pairwise-disjoint exhaustive partition "
                "of the full 903-variable assignment space. This is a coverage certificate "
                "for the partition only; no child SAT/UNSAT result or Ramsey conclusion is claimed."
            ),
        })
    else:
        result["interpretation"] = (
            "March_cu did not finish with a usable partition. This is an infrastructure or "
            "resource outcome, not a mathematical result."
        )

    result_path = output / "partition-summary.json"
    result_path.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    manifest = [
        f"{sha256_file(path)}  {path.relative_to(output).as_posix()}\n"
        for path in sorted(output.rglob("*"))
        if path.is_file() and path.name != "SHA256SUMS.txt"
    ]
    (output / "SHA256SUMS.txt").write_text("".join(manifest), encoding="ascii")
    print(json.dumps(result, indent=2, sort_keys=True))
    if result["status"] != "partition_verified":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
