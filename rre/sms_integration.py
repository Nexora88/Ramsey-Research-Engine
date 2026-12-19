"""DIMACS encoder and runner adapter for SAT Modulo Symmetries (SMS)."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any


def sms_edge_variable(n: int, u: int, v: int) -> int:
    """SMS upper-triangle row-wise 1-based edge variable number."""
    if type(n) is not int or n < 2:
        raise ValueError("n must be an integer >= 2")
    if type(u) is not int or type(v) is not int or u == v:
        raise ValueError("edge endpoints must be distinct integers")
    u, v = sorted((u, v))
    if not 0 <= u < v < n:
        raise ValueError("edge endpoints outside graph")
    return u * (2 * n - u - 1) // 2 + (v - u)


def build_sms_k5_dimacs(
    n: int,
    *,
    force_red_edges: tuple[tuple[int, int], ...] = (),
) -> tuple[str, dict[str, Any]]:
    """Build exact K5-free two-colouring CNF using SMS-compatible edge IDs."""
    from itertools import combinations

    if type(n) is not int or n < 5:
        raise ValueError("n must be an integer >= 5")
    clauses: list[list[int]] = []
    for five in combinations(range(n), 5):
        variables = [
            sms_edge_variable(n, u, v) for u, v in combinations(five, 2)
        ]
        clauses.append([-variable for variable in variables])
        clauses.append(variables)
    fixed = []
    for edge in force_red_edges:
        if len(edge) != 2:
            raise ValueError("forced edges must be endpoint pairs")
        fixed.append(sms_edge_variable(n, edge[0], edge[1]))
    clauses.extend([[variable] for variable in sorted(set(fixed))])
    variable_count = n * (n - 1) // 2
    lines = [f"p cnf {variable_count} {len(clauses)}"]
    lines.extend(" ".join(map(str, clause)) + " 0" for clause in clauses)
    return "\n".join(lines) + "\n", {
        "schema": "rre.sms-k5-cnf",
        "schema_version": 1,
        "vertices": n,
        "edge_variables": variable_count,
        "five_sets": n * (n - 1) * (n - 2) * (n - 3) * (n - 4) // 120,
        "ramsey_clauses": 2 * (n * (n - 1) * (n - 2) * (n - 3) * (n - 4) // 120),
        "forced_red_edges": [list(edge) for edge in force_red_edges],
        "total_clauses": len(clauses),
        "variable_order": "SMS undirected upper-triangle row-wise",
    }


def run_smsg(
    executable: str | Path,
    dimacs_path: str | Path,
    n: int,
    *,
    timeout_seconds: float = 300.0,
    extra_args: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Run SMS; SAT models still require independent RRE decoding/verification."""
    if timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive")
    command = [str(executable), "-v", str(n), "--dimacs", str(dimacs_path), *extra_args]
    try:
        completed = subprocess.run(
            command, capture_output=True, text=True, check=False, timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired as exc:
        return {
            "status": "UNKNOWN",
            "returncode": None,
            "timeout": True,
            "command": command,
            "stdout": exc.stdout or "",
            "stderr": exc.stderr or "",
        }
    status = {10: "SAT", 20: "UNSAT", 0: "UNKNOWN"}.get(
        completed.returncode, "ERROR"
    )
    return {
        "status": status,
        "returncode": completed.returncode,
        "timeout": False,
        "command": command,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "proof_status": "not_requested_or_not_independently_checked",
        "warning": (
            "SMS search results are not a DRAT/LRAT proof. SAT output must be "
            "decoded and checked by RRE; UNSAT needs an independently checked proof."
        ),
    }
