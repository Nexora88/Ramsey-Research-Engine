"""Auditable Cube-and-Conquer proof coverage and configurable DRAT/LRAT adapters.

The module does not implement a SAT solver, a DRAT-to-LRAT converter, or an LRAT
checker. It orchestrates explicitly supplied, independently pinned tools and
only reports a cube campaign as verified when the partition is exhaustive and
every child proof is accepted against its exact child CNF.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import platform
import subprocess
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from .external_proof import verify_with_drat_trim


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def enumerate_cubes(split_variables: Sequence[int], variable_count: int) -> list[tuple[int, ...]]:
    """Return the complete, disjoint Boolean partition over selected variables."""
    if type(variable_count) is not int or variable_count < 0:
        raise ValueError("variable_count must be a non-negative integer")
    variables = tuple(split_variables)
    if len(set(variables)) != len(variables):
        raise ValueError("split variables must be unique")
    if any(type(v) is not int or v < 1 or v > variable_count for v in variables):
        raise ValueError("split variables must be valid positive DIMACS variables")
    if len(variables) > 20:
        raise ValueError("refusing to materialize more than 2^20 cubes")
    return [
        tuple(v if bit else -v for v, bit in zip(variables, bits, strict=True))
        for bits in itertools.product((False, True), repeat=len(variables))
    ]



def parse_march_cu_cubes(
    cube_file: str | Path, variable_count: int
) -> list[tuple[int, ...]]:
    """Parse March_cu's -o output (inccnf 'a ... 0' records) strictly."""
    if type(variable_count) is not int or variable_count < 0:
        raise ValueError("variable_count must be a non-negative integer")
    cubes: list[tuple[int, ...]] = []
    for line_number, raw_line in enumerate(
        Path(cube_file).read_text(encoding="ascii").splitlines(), start=1
    ):
        line = raw_line.strip()
        if not line or line.startswith("c"):
            continue
        tokens = line.split()
        if len(tokens) < 2 or tokens[0] != "a" or tokens[-1] != "0":
            raise ValueError(f"invalid March_cu cube record on line {line_number}")
        try:
            assumptions = tuple(int(token) for token in tokens[1:-1])
        except ValueError as exc:
            raise ValueError(f"non-integer literal on March_cu line {line_number}") from exc
        assigned: set[int] = set()
        for literal in assumptions:
            if literal == 0 or abs(literal) > variable_count:
                raise ValueError(f"literal outside parent CNF on March_cu line {line_number}")
            variable = abs(literal)
            if variable in assigned:
                raise ValueError(f"variable assigned more than once on March_cu line {line_number}")
            assigned.add(variable)
        cubes.append(assumptions)
    if not cubes:
        raise ValueError("March_cu emitted no cube records")
    return cubes


def verify_cube_partition(
    cubes: Sequence[Sequence[int]], variable_count: int
) -> dict[str, Any]:
    """Prove that arbitrary-depth cubes are pairwise disjoint and cover 2^n.

    The verifier treats each cube as a partial Boolean assignment and recursively
    splits on the most frequently assigned remaining variable. A full cube
    overlapping any other cube is rejected; an empty branch is a coverage gap.
    This does not assume a fixed split depth or a fixed variable order.
    """
    if type(variable_count) is not int or variable_count < 0:
        raise ValueError("variable_count must be a non-negative integer")
    if not cubes:
        raise ValueError("cube partition is empty")

    encoded: list[tuple[int, int]] = []
    normalized: list[tuple[int, ...]] = []
    for cube in cubes:
        positive = 0
        negative = 0
        literals: list[int] = []
        for literal in cube:
            if type(literal) is not int or literal == 0 or abs(literal) > variable_count:
                raise ValueError("cube contains an invalid DIMACS literal")
            bit = 1 << (abs(literal) - 1)
            if (positive | negative) & bit:
                raise ValueError("cube assigns a variable more than once")
            if literal > 0:
                positive |= bit
            else:
                negative |= bit
            literals.append(literal)
        encoded.append((positive, negative))
        normalized.append(tuple(literals))

    full_mask = (1 << variable_count) - 1

    def covers_exactly_one_subspace(
        state: tuple[tuple[int, int], ...], remaining: int
    ) -> bool:
        if not state:
            return False
        if any(((positive | negative) & remaining) == 0 for positive, negative in state):
            return len(state) == 1

        frequencies: dict[int, int] = {}
        for positive, negative in state:
            mask = (positive | negative) & remaining
            while mask:
                bit = mask & -mask
                frequencies[bit] = frequencies.get(bit, 0) + 1
                mask ^= bit
        if not frequencies:
            return len(state) == 1

        pivot = max(frequencies, key=lambda bit: (frequencies[bit], -bit))
        next_remaining = remaining ^ pivot
        zero_branch: list[tuple[int, int]] = []
        one_branch: list[tuple[int, int]] = []
        for positive, negative in state:
            if negative & pivot:
                zero_branch.append((positive, negative ^ pivot))
            elif positive & pivot:
                one_branch.append((positive ^ pivot, negative))
            else:
                zero_branch.append((positive, negative))
                one_branch.append((positive, negative))
        return (
            covers_exactly_one_subspace(tuple(zero_branch), next_remaining)
            and covers_exactly_one_subspace(tuple(one_branch), next_remaining)
        )

    if not covers_exactly_one_subspace(tuple(encoded), full_mask):
        raise ValueError("March_cu cubes overlap or do not cover the complete assignment space")

    volume = sum(1 << (variable_count - len(cube)) for cube in normalized)
    total = 1 << variable_count
    if volume != total:
        raise ValueError("cube partition volume does not equal the complete assignment space")
    return {
        "verified": True,
        "cube_count": len(normalized),
        "variable_count": variable_count,
        "covered_assignments": total,
        "volume_sum": volume,
        "partition_kind": "variable-depth-disjoint-exhaustive",
    }

def read_dimacs_header(path: str | Path) -> tuple[int, int]:
    """Read only DIMACS dimensions without loading a large CNF into memory."""
    with Path(path).open(encoding="ascii") as stream:
        for line_number, raw in enumerate(stream, start=1):
            line = raw.strip()
            if not line or line.startswith("c"):
                continue
            fields = line.split()
            if len(fields) != 4 or fields[:2] != ["p", "cnf"]:
                raise ValueError(f"invalid DIMACS header on line {line_number}")
            variables, clauses = int(fields[2]), int(fields[3])
            if variables < 0 or clauses < 0:
                raise ValueError("negative DIMACS dimensions")
            return variables, clauses
    raise ValueError("missing DIMACS header")


def write_child_cnf(
    parent_cnf: str | Path, assumptions: Sequence[int], output_cnf: str | Path
) -> str:
    """Stream parent CNF plus cube unit clauses without materializing its clauses."""
    variable_count, clause_count = read_dimacs_header(parent_cnf)
    if any(type(lit) is not int or lit == 0 or abs(lit) > variable_count for lit in assumptions):
        raise ValueError("cube contains an invalid DIMACS literal")
    if len({abs(lit) for lit in assumptions}) != len(assumptions):
        raise ValueError("cube assigns a variable more than once")
    target = Path(output_cnf)
    target.parent.mkdir(parents=True, exist_ok=True)
    header_written = False
    with Path(parent_cnf).open(encoding="ascii") as source, target.open(
        "w", encoding="ascii", newline="\n"
    ) as destination:
        for raw in source:
            stripped = raw.strip()
            if not header_written and stripped.startswith("p"):
                destination.write(
                    f"p cnf {variable_count} {clause_count + len(assumptions)}\n"
                )
                header_written = True
            else:
                destination.write(raw)
        if not header_written:
            raise ValueError("missing DIMACS header")
        for literal in assumptions:
            destination.write(f"{literal} 0\n")
    return sha256_file(target)


def verify_cube_campaign(
    manifest_path: str | Path,
    *,
    drat_trim_checker: str | Path,
    timeout_seconds: float = 3600.0,
) -> dict[str, Any]:
    """Verify exhaustive cube coverage and every child DRAT proof independently.

    Manifest paths are relative to the manifest directory. Each cube record
    contains assumptions, child_cnf, child_sha256, proof, and proof_sha256.
    """
    manifest_file = Path(manifest_path)
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    if manifest.get("schema") != "rre.cube-campaign" or manifest.get("schema_version") != 1:
        raise ValueError("unsupported cube campaign manifest schema")
    parent = (manifest_file.parent / manifest["parent_cnf"]).resolve()
    if not parent.is_file() or sha256_file(parent) != manifest.get("parent_sha256"):
        raise ValueError("parent CNF is missing or its SHA-256 does not match")
    variable_count, _ = read_dimacs_header(parent)
    expected = enumerate_cubes(manifest.get("split_variables", []), variable_count)
    records = manifest.get("cubes")
    if not isinstance(records, list) or len(records) != len(expected):
        raise ValueError("cube manifest does not contain the complete expected partition")

    by_cube: dict[tuple[int, ...], dict[str, Any]] = {}
    for record in records:
        assumptions = tuple(record.get("assumptions", []))
        if assumptions in by_cube:
            raise ValueError("duplicate cube assignment")
        by_cube[assumptions] = record
    if set(by_cube) != set(expected):
        raise ValueError("cube assignments are not an exhaustive disjoint partition")

    results: list[dict[str, Any]] = []
    for assumptions in expected:
        record = by_cube[assumptions]
        child = (manifest_file.parent / record["child_cnf"]).resolve()
        proof = (manifest_file.parent / record["proof"]).resolve()
        if not child.is_file() or not proof.is_file():
            raise FileNotFoundError("child CNF or proof file is missing")
        if sha256_file(child) != record.get("child_sha256"):
            raise ValueError("child CNF SHA-256 mismatch")
        if sha256_file(proof) != record.get("proof_sha256"):
            raise ValueError("proof SHA-256 mismatch")
        import tempfile

        with tempfile.TemporaryDirectory(prefix="rre-cube-check-") as temporary:
            rebuilt = Path(temporary) / "rebuilt.cnf"
            rebuilt_hash = write_child_cnf(parent, assumptions, rebuilt)
            if rebuilt_hash != sha256_file(child):
                raise ValueError("child CNF is not exactly parent CNF plus cube assumptions")
        checked = verify_with_drat_trim(
            child, proof, drat_trim_checker, timeout_seconds=timeout_seconds
        )
        results.append({
            "assumptions": list(assumptions),
            "status": checked["status"],
            "verified": checked["verified"],
            "child_cnf_sha256": checked["cnf_sha256"],
            "proof_sha256": checked["proof_sha256"],
            "checker_commit": checked["checker_commit"],
            "elapsed_seconds": checked["elapsed_seconds"],
        })

    all_verified = len(results) == len(expected) and all(item["verified"] for item in results)
    return {
        "schema": "rre.cube-campaign-result",
        "schema_version": 1,
        "status": "verified" if all_verified else "inconclusive",
        "verified": all_verified,
        "parent_cnf_sha256": manifest["parent_sha256"],
        "split_variables": list(manifest.get("split_variables", [])),
        "expected_cubes": len(expected),
        "verified_cubes": sum(item["verified"] for item in results),
        "platform": platform.platform(),
        "cubes": results,
        "interpretation": (
            "Every assignment to the split variables is covered exactly once, "
            "and every child DRAT proof was accepted against its exact parent-plus-assumptions CNF."
            if all_verified else
            "At least one child proof was not independently accepted; no parent UNSAT conclusion follows."
        ),
    }


def _run_template_command(
    command: Sequence[str],
    substitutions: dict[str, str],
    *,
    timeout_seconds: float,
) -> dict[str, Any]:
    if not command or not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
        raise ValueError("a command and positive finite timeout are required")
    argv = [part.format(**substitutions) for part in command]
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            argv, check=False, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout_seconds,
        )
        timed_out = False
        return_code: int | None = completed.returncode
        stdout, stderr = completed.stdout or "", completed.stderr or ""
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        return_code = None
        stdout = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
    return {
        "argv": argv, "return_code": return_code, "timed_out": timed_out,
        "elapsed_seconds": time.perf_counter() - started,
        "stdout": stdout, "stderr": stderr,
    }


def convert_drat_to_lrat(
    cnf_path: str | Path,
    drat_path: str | Path,
    lrat_path: str | Path,
    *,
    converter_command: Sequence[str],
    timeout_seconds: float = 3600.0,
) -> dict[str, Any]:
    """Run a caller-pinned converter command using {cnf}, {drat}, {lrat} placeholders."""
    cnf, drat, lrat = Path(cnf_path), Path(drat_path), Path(lrat_path)
    if not cnf.is_file() or not drat.is_file():
        raise FileNotFoundError("CNF and DRAT input files must exist")
    lrat.parent.mkdir(parents=True, exist_ok=True)
    run = _run_template_command(
        converter_command,
        {"cnf": str(cnf), "drat": str(drat), "lrat": str(lrat)},
        timeout_seconds=timeout_seconds,
    )
    converted = not run["timed_out"] and run["return_code"] == 0 and lrat.is_file()
    return {
        "schema": "rre.drat-to-lrat-conversion",
        "schema_version": 1,
        "status": "converted" if converted else ("timeout" if run["timed_out"] else "failed"),
        "converted": converted,
        "cnf_sha256": sha256_file(cnf),
        "drat_sha256": sha256_file(drat),
        "lrat_sha256": sha256_file(lrat) if converted else None,
        **run,
        "interpretation": "Conversion is not proof verification; independently check the LRAT output.",
    }


def verify_lrat_with_checker(
    cnf_path: str | Path,
    lrat_path: str | Path,
    *,
    checker_command: Sequence[str],
    success_marker: str,
    timeout_seconds: float = 3600.0,
) -> dict[str, Any]:
    """Run an explicitly configured LRAT checker; require exit 0 and its exact marker."""
    cnf, lrat = Path(cnf_path), Path(lrat_path)
    if not cnf.is_file() or not lrat.is_file():
        raise FileNotFoundError("CNF and LRAT input files must exist")
    if not success_marker.strip():
        raise ValueError("success_marker must be explicit and non-empty")
    run = _run_template_command(
        checker_command,
        {"cnf": str(cnf), "lrat": str(lrat)},
        timeout_seconds=timeout_seconds,
    )
    accepted = (
        not run["timed_out"] and run["return_code"] == 0
        and success_marker in run["stdout"].splitlines()
    )
    return {
        "schema": "rre.external-lrat-check",
        "schema_version": 1,
        "status": "verified" if accepted else ("timeout" if run["timed_out"] else "not_verified"),
        "verified": accepted,
        "cnf_sha256": sha256_file(cnf),
        "lrat_sha256": sha256_file(lrat),
        "success_marker": success_marker,
        **run,
        "interpretation": (
            "The configured external checker accepted the LRAT proof against this exact CNF."
            if accepted else "No independently accepted LRAT proof result was obtained."
        ),
    }


def verify_march_cu_lrat_campaign(
    manifest_path: str | Path,
    *,
    converter_command: Sequence[str],
    checker_command: Sequence[str],
    success_marker: str = "s VERIFIED UNSAT",
    timeout_seconds: float = 3600.0,
) -> dict[str, Any]:
    """Verify March_cu's variable-depth partition and DRAT→LRAT→CakeLPR chain.

    Manifest paths are relative to the manifest directory. Required top-level
    fields: parent_cnf, parent_sha256, partition_file, partition_sha256, cubes.
    Each cube record contains assumptions, child_cnf, child_sha256, drat,
    drat_sha256, and lrat (the generated LRAT output path).
    """
    manifest_file = Path(manifest_path)
    manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    if (
        manifest.get("schema") != "rre.march-cu-lrat-campaign"
        or manifest.get("schema_version") != 1
    ):
        raise ValueError("unsupported March_cu LRAT campaign manifest schema")

    parent = (manifest_file.parent / manifest["parent_cnf"]).resolve()
    if not parent.is_file() or sha256_file(parent) != manifest.get("parent_sha256"):
        raise ValueError("parent CNF is missing or its SHA-256 does not match")
    variable_count, _ = read_dimacs_header(parent)

    partition_file = (manifest_file.parent / manifest["partition_file"]).resolve()
    if (
        not partition_file.is_file()
        or sha256_file(partition_file) != manifest.get("partition_sha256")
    ):
        raise ValueError("March_cu partition file is missing or its SHA-256 does not match")
    parsed_cubes = parse_march_cu_cubes(partition_file, variable_count)
    partition_result = verify_cube_partition(parsed_cubes, variable_count)

    records = manifest.get("cubes")
    if not isinstance(records, list) or len(records) != len(parsed_cubes):
        raise ValueError("manifest cube count does not match the March_cu partition")
    for index, (record, assumptions) in enumerate(zip(records, parsed_cubes, strict=True)):
        if tuple(record.get("assumptions", [])) != assumptions:
            raise ValueError(f"manifest assumptions differ from March_cu cube {index}")

    results: list[dict[str, Any]] = []
    for index, (record, assumptions) in enumerate(zip(records, parsed_cubes, strict=True)):
        child = (manifest_file.parent / record["child_cnf"]).resolve()
        drat = (manifest_file.parent / record["drat"]).resolve()
        lrat = (manifest_file.parent / record["lrat"]).resolve()
        if not child.is_file() or not drat.is_file():
            raise FileNotFoundError(f"child CNF or DRAT proof is missing for cube {index}")
        if sha256_file(child) != record.get("child_sha256"):
            raise ValueError(f"child CNF SHA-256 mismatch for cube {index}")
        if sha256_file(drat) != record.get("drat_sha256"):
            raise ValueError(f"DRAT proof SHA-256 mismatch for cube {index}")

        import tempfile

        with tempfile.TemporaryDirectory(prefix="rre-march-cube-") as temporary:
            rebuilt = Path(temporary) / "rebuilt.cnf"
            rebuilt_hash = write_child_cnf(parent, assumptions, rebuilt)
            if rebuilt_hash != sha256_file(child):
                raise ValueError(f"child CNF is not parent plus this cube for cube {index}")

        converted = convert_drat_to_lrat(
            child, drat, lrat,
            converter_command=converter_command,
            timeout_seconds=timeout_seconds,
        )
        checked = None
        if converted["converted"]:
            checked = verify_lrat_with_checker(
                child, lrat,
                checker_command=checker_command,
                success_marker=success_marker,
                timeout_seconds=timeout_seconds,
            )
        results.append({
            "cube_index": index,
            "assumptions": list(assumptions),
            "child_cnf_sha256": sha256_file(child),
            "drat_sha256": sha256_file(drat),
            "lrat_sha256": sha256_file(lrat) if lrat.is_file() else None,
            "drat_to_lrat": converted,
            "cake_lpr": checked,
            "verified": bool(converted["converted"] and checked and checked["verified"]),
        })

    all_verified = len(results) == len(parsed_cubes) and all(
        item["verified"] for item in results
    )
    return {
        "schema": "rre.march-cu-lrat-campaign-result",
        "schema_version": 1,
        "status": "verified" if all_verified else "inconclusive",
        "verified": all_verified,
        "parent_cnf_sha256": manifest["parent_sha256"],
        "partition_sha256": manifest["partition_sha256"],
        "partition": partition_result,
        "expected_cubes": len(parsed_cubes),
        "verified_cubes": sum(item["verified"] for item in results),
        "cubes": results,
        "interpretation": (
            "March_cu cubes form a complete disjoint partition; every child CNF "
            "is exactly parent plus its assumptions; DRAT-trim converted each "
            "child proof to LRAT and CakeLPR independently accepted every LRAT proof."
            if all_verified else
            "At least one child conversion or independent CakeLPR check failed; "
            "no parent UNSAT conclusion follows."
        ),
    }
