"""Isolated, reproducible DFS/SAT/SMT solver comparison runs."""
from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from .native import native_available
from .solvers import _source_revision, sha256_file


def _normalized_status(status: str | None, *, timed_out: bool) -> str:
    if timed_out:
        return "unknown"
    if status in {"found", "sat"}:
        return "sat"
    if status in {"exhausted", "unsat"}:
        return "unsat"
    return "unknown"


def _run_isolated(
    command: list[str], *, timeout_seconds: float, output_dir: Path
) -> dict[str, Any]:
    """Run one engine in a fresh process and sample that process's peak RSS."""
    import psutil

    stdout_path = output_dir / "stdout.txt"
    stderr_path = output_dir / "stderr.txt"
    started = time.perf_counter()
    peak_rss = 0
    timed_out = False
    return_code: int | None = None
    with stdout_path.open("w+", encoding="utf-8") as stdout, stderr_path.open(
        "w+", encoding="utf-8"
    ) as stderr:
        process = subprocess.Popen(command, stdout=stdout, stderr=stderr, text=True)
        try:
            monitored = psutil.Process(process.pid)
        except psutil.Error:
            monitored = None
        deadline = started + timeout_seconds
        while process.poll() is None:
            if monitored is not None:
                try:
                    peak_rss = max(peak_rss, monitored.memory_info().rss)
                except psutil.Error:
                    monitored = None
            if time.perf_counter() >= deadline:
                timed_out = True
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                break
            time.sleep(0.01)
        return_code = process.wait()
        if monitored is not None:
            try:
                peak_rss = max(peak_rss, monitored.memory_info().rss)
            except psutil.Error:
                pass
        elapsed = time.perf_counter() - started
        stdout.seek(0)
        stderr.seek(0)
        stdout_text = stdout.read()
        stderr_text = stderr.read()

    try:
        parsed = json.loads(stdout_text)
    except json.JSONDecodeError:
        parsed = None
    solver_status = parsed.get("status") if isinstance(parsed, dict) else None
    return {
        "command": command,
        "return_code": return_code,
        "timed_out": timed_out,
        "elapsed_seconds": elapsed,
        "peak_rss_bytes_sampled": peak_rss,
        "reported_status": solver_status,
        "normalized_status": _normalized_status(solver_status, timed_out=timed_out),
        "stdout": stdout_text,
        "stderr": stderr_text,
        "parsed_result": parsed,
    }


def _artifact_hashes(directory: Path) -> list[dict[str, str]]:
    return [
        {"path": str(path.relative_to(directory)), "sha256": sha256_file(path)}
        for path in sorted(directory.rglob("*"))
        if path.is_file() and path.name not in {"stdout.txt", "stderr.txt"}
    ]


def run_comparison(
    vertices: int,
    output_dir: str | Path,
    *,
    dfs_node_limit: int = 100_000,
    native_dfs_node_limit: int | None = None,
    sat_conflict_budget: int = 0,
    smt_timeout_ms: int = 0,
    wall_timeout_seconds: float = 300.0,
) -> dict[str, Any]:
    """Compare DFS, Glucose4, Z3 and cvc5 on the same order in isolated processes.

    Every engine gets its own output directory and wall-clock watchdog. A
    timeout, solver unknown, or DFS budget stop is inconclusive. Solver models
    are verified by their adapters; DFS candidates are verified by its CLI.
    """
    import psutil

    if type(vertices) is not int or vertices < 0:
        raise ValueError("vertices must be a non-negative integer")
    if type(dfs_node_limit) is not int or dfs_node_limit < 1:
        raise ValueError("dfs_node_limit must be a positive integer")
    if native_dfs_node_limit is not None and (
        type(native_dfs_node_limit) is not int or native_dfs_node_limit < 1
    ):
        raise ValueError("native_dfs_node_limit must be a positive integer or None")
    if type(sat_conflict_budget) is not int or sat_conflict_budget < 0:
        raise ValueError("sat_conflict_budget must be non-negative")
    if type(smt_timeout_ms) is not int or smt_timeout_ms < 0:
        raise ValueError("smt_timeout_ms must be non-negative")
    if type(wall_timeout_seconds) not in (int, float) or wall_timeout_seconds <= 0:
        raise ValueError("wall_timeout_seconds must be positive")

    root = Path(output_dir)
    if root.exists() and any(root.iterdir()):
        raise FileExistsError("comparison output directory must be empty or absent")
    root.mkdir(parents=True, exist_ok=True)
    runs: dict[str, Any] = {}
    specifications = {
        "dfs": [
            sys.executable, "-m", "rre.cli", "search",
            "--vertices", str(vertices), "--node-limit", str(dfs_node_limit),
            "--output", str(root / "dfs" / "candidate.json"), "--json",
        ],
        "sat": [
            sys.executable, "-m", "rre.cli", "solve-sat",
            "--vertices", str(vertices), "--output-dir", str(root / "sat"),
            "--conflict-budget", str(sat_conflict_budget), "--json",
        ],
        "smt": [
            sys.executable, "-m", "rre.cli", "solve-smt",
            "--vertices", str(vertices), "--output-dir", str(root / "smt"),
            "--timeout-ms", str(smt_timeout_ms), "--json",
        ],
        "cvc5": [
            sys.executable, "-m", "rre.cli", "solve-cvc5",
            "--vertices", str(vertices), "--output-dir", str(root / "cvc5"),
            "--timeout-ms", str(smt_timeout_ms), "--json",
        ],
    }
    if native_available():
        specifications["dfs_native"] = [
            sys.executable, "-m", "rre.cli", "search-native",
            "--vertices", str(vertices), "--node-limit",
            str(native_dfs_node_limit if native_dfs_node_limit is not None else dfs_node_limit),
            "--output", str(root / "dfs_native" / "candidate.json"), "--json",
        ]
    for engine, command in specifications.items():
        engine_dir = root / engine
        engine_dir.mkdir(parents=True, exist_ok=True)
        result = _run_isolated(
            command, timeout_seconds=float(wall_timeout_seconds), output_dir=engine_dir
        )
        result["artifact_hashes"] = _artifact_hashes(engine_dir)
        runs[engine] = result

    definitive = [
        result["normalized_status"]
        for result in runs.values()
        if result["normalized_status"] in {"sat", "unsat"}
    ]
    consistency = len(set(definitive)) == 1 if len(definitive) >= 2 else None
    manifest: dict[str, Any] = {
        "schema": "rre.cross-solver-comparison",
        "schema_version": 1,
        "rre_source_revision": _source_revision(),
        "vertices": vertices,
        "parameters": {
            "dfs_node_limit": dfs_node_limit,
            "native_dfs_node_limit": native_dfs_node_limit,
            "sat_conflict_budget": sat_conflict_budget,
            "smt_timeout_ms": smt_timeout_ms,
            "wall_timeout_seconds_per_engine": wall_timeout_seconds,
        },
        "environment": {
            "platform": platform.platform(),
            "python": platform.python_version(),
            "psutil": psutil.__version__,
        },
        "runs": runs,
        "cross_solver_consistent": consistency,
        "interpretation": (
            "Only found/sat and exhaustively exhausted/unsat are compared as "
            "definitive statuses. Timeouts, unknown and budget exhaustion are "
            "inconclusive. Agreement between solver statuses is not itself an "
            "UNSAT proof; inspect each proof_verified field and proof artifact."
        ),
    }
    manifest_path = root / "comparison.manifest.json"
    temporary = manifest_path.with_name(manifest_path.name + ".tmp")
    temporary.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, manifest_path)
    manifest["manifest_path"] = str(manifest_path)
    return manifest
