from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from rre.cube_and_conquer import (
    parse_march_cu_cubes,
    sha256_file,
    verify_cube_partition,
    verify_march_cu_lrat_campaign,
    write_child_cnf,
)


def run(command: list[str], *, timeout: int) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command, check=False, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=timeout,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--march-cu", required=True)
    parser.add_argument("--cadical", required=True)
    parser.add_argument("--kissat", required=True)
    parser.add_argument("--drat-trim", required=True)
    parser.add_argument("--cake-lpr", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    out = Path(args.output_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    parent = out / "parent.cnf"
    parent.write_text(
        "p cnf 3 8\n"
        "1 2 3 0\n"
        "1 2 -3 0\n"
        "1 -2 3 0\n"
        "1 -2 -3 0\n"
        "-1 2 3 0\n"
        "-1 2 -3 0\n"
        "-1 -2 3 0\n"
        "-1 -2 -3 0\n",
        encoding="ascii",
    )

    partition = out / "march-cubes.icnf"
    march = run([args.march_cu, str(parent), "-o", str(partition)], timeout=180)
    (out / "march.stdout.txt").write_text(march.stdout, encoding="utf-8")
    (out / "march.stderr.txt").write_text(march.stderr, encoding="utf-8")
    if march.returncode != 0 or not partition.is_file():
        raise RuntimeError(
            f"March_cu failed: exit={march.returncode}, partition_exists={partition.is_file()}"
        )

    cubes = parse_march_cu_cubes(partition, variable_count=3)
    partition_result = verify_cube_partition(cubes, variable_count=3)
    records = []
    for index, assumptions in enumerate(cubes):
        child = out / f"child-{index:04d}.cnf"
        drat = out / f"child-{index:04d}.drat"
        lrat = out / f"child-{index:04d}.lrat"
        child_hash = write_child_cnf(parent, assumptions, child)
        cadical_process = subprocess.Popen(
            [args.cadical, str(child), str(drat)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            encoding="utf-8", errors="replace",
        )
        kissat_process = subprocess.Popen(
            [args.kissat, str(child)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            encoding="utf-8", errors="replace",
        )
        try:
            cadical_stdout, cadical_stderr = cadical_process.communicate(timeout=180)
            kissat_stdout, kissat_stderr = kissat_process.communicate(timeout=180)
        except subprocess.TimeoutExpired:
            cadical_process.kill()
            kissat_process.kill()
            cadical_process.communicate()
            kissat_process.communicate()
            raise RuntimeError(f"CaDiCaL/Kissat timeout on cube {index}")
        (out / f"cadical-{index:04d}.stdout.txt").write_text(cadical_stdout, encoding="utf-8")
        (out / f"cadical-{index:04d}.stderr.txt").write_text(cadical_stderr, encoding="utf-8")
        (out / f"kissat-{index:04d}.stdout.txt").write_text(kissat_stdout, encoding="utf-8")
        (out / f"kissat-{index:04d}.stderr.txt").write_text(kissat_stderr, encoding="utf-8")
        if (
            cadical_process.returncode != 20
            or kissat_process.returncode != 20
            or "s UNSATISFIABLE" not in cadical_stdout
            or "s UNSATISFIABLE" not in kissat_stdout
            or not drat.is_file()
            or drat.stat().st_size == 0
        ):
            raise RuntimeError(
                f"CaDiCaL/Kissat did not agree on UNSAT or CaDiCaL proof missing for cube {index}: "
                f"cadical_exit={cadical_process.returncode}, kissat_exit={kissat_process.returncode}, "
                f"proof_exists={drat.is_file()}"
            )
        records.append({
            "assumptions": list(assumptions),
            "child_cnf": child.name,
            "child_sha256": child_hash,
            "drat": drat.name,
            "drat_sha256": sha256_file(drat),
            "cadical_return_code": cadical_process.returncode,
            "kissat_return_code": kissat_process.returncode,
            "cadical_stdout_sha256": sha256_file(out / f"cadical-{index:04d}.stdout.txt"),
            "kissat_stdout_sha256": sha256_file(out / f"kissat-{index:04d}.stdout.txt"),
            "lrat": lrat.name,
        })

    manifest = {
        "schema": "rre.march-cu-lrat-campaign",
        "schema_version": 1,
        "parent_cnf": parent.name,
        "parent_sha256": sha256_file(parent),
        "partition_file": partition.name,
        "partition_sha256": sha256_file(partition),
        "march_cu_return_code": march.returncode,
        "march_cu_stdout_sha256": sha256_file(out / "march.stdout.txt"),
        "march_cu_stderr_sha256": sha256_file(out / "march.stderr.txt"),
        "partition": partition_result,
        "cubes": records,
        "toolchain": {
            "march_cu_source_commit": "705b60c6491ef2b61988b3ce6ac674be1b90571d",
            "cadical_source_commit": "e4d9bd93af444c6575a908a24da2c4130cb2a1c7",
            "kissat_source_commit": "8af8e56f174b778aef3aa45af9f739b2a5f492c2",
            "drat_trim_source_commit": "2e3b2dc0ecf938addbd779d42877b6ed69d9a985",
            "cake_lpr_source_commit": "033aad53d1733bd4b8ca41cf6f1b5fb5d84f8de2",
        },
    }
    manifest_path = out / "campaign.manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    result = verify_march_cu_lrat_campaign(
        manifest_path,
        converter_command=[args.drat_trim, "{cnf}", "{drat}", "-L", "{lrat}"],
        checker_command=[args.cake_lpr, "{cnf}", "{lrat}"],
        success_marker="s VERIFIED UNSAT",
        timeout_seconds=180,
    )
    result_path = out / "campaign.result.json"
    result_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "verified": result["verified"],
        "cube_count": result["expected_cubes"],
        "verified_cubes": result["verified_cubes"],
        "partition_kind": result["partition"]["partition_kind"],
        "result_file": str(result_path),
    }, indent=2))
    return 0 if result["verified"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
