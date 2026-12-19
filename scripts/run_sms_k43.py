"""Run a full K43 K5-free graph search with SMS dynamic isomorph rejection."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import subprocess
import time
from itertools import combinations
from pathlib import Path
from typing import Any

from rre.graph import Graph
from rre.sms_integration import sms_edge_variable
from rre.verify import verify_graph


def write_k43_cnf(n: int, path: Path) -> dict[str, Any]:
    from pysat.card import CardEnc, EncType

    edge_variables = n * (n - 1) // 2
    five_sets = n * (n - 1) * (n - 2) * (n - 3) * (n - 4) // 120
    degree_clauses: list[list[int]] = []
    top_id = edge_variables
    for vertex in range(n):
        incident = [
            sms_edge_variable(n, min(vertex, other), max(vertex, other))
            for other in range(n) if other != vertex
        ]
        upper = CardEnc.atmost(
            lits=incident, bound=24, encoding=EncType.seqcounter, top_id=top_id
        )
        top_id = upper.nv
        degree_clauses.extend(upper.clauses)
        lower = CardEnc.atleast(
            lits=incident, bound=18, encoding=EncType.seqcounter, top_id=top_id
        )
        top_id = lower.nv
        degree_clauses.extend(lower.clauses)

    clauses = 2 * five_sets + len(degree_clauses) + 1
    digest = hashlib.sha256()
    with path.open("w", encoding="ascii", newline="\\n") as stream:
        header = f"p cnf {top_id} {clauses}\\n"
        stream.write(header)
        digest.update(header.encode("ascii"))
        for group in combinations(range(n), 5):
            edge_vars = [
                sms_edge_variable(n, u, v)
                for u, v in combinations(group, 2)
            ]
            for clause in ([-v for v in edge_vars], edge_vars):
                line = " ".join(map(str, clause)) + " 0\\n"
                stream.write(line)
                digest.update(line.encode("ascii"))
        for clause in degree_clauses:
            line = " ".join(map(str, clause)) + " 0\\n"
            stream.write(line)
            digest.update(line.encode("ascii"))
        line = "-1 0\\n"
        stream.write(line)
        digest.update(line.encode("ascii"))
    return {
        "vertices": n,
        "edge_variables": edge_variables,
        "variables": top_id,
        "five_sets": five_sets,
        "k5_clauses": 2 * five_sets,
        "degree_bound": [18, 24],
        "degree_clauses": len(degree_clauses),
        "clauses": clauses,
        "cnf_sha256": digest.hexdigest(),
        "variable_order": "PySMS GraphEncodingBuilder undirected row-wise upper-triangle",
        "true_means": "red edge",
        "necessary_degree_bounds": "18 <= red_degree(v) <= 24 for every vertex",
    }

def decode_graph(stdout: str, n: int) -> Graph | None:
    for line in stdout.splitlines():
        start = line.find("[")
        if start < 0:
            continue
        try:
            value = ast.literal_eval(line[start:])
        except (SyntaxError, ValueError):
            continue
        if isinstance(value, list):
            try:
                edges = [tuple(edge) for edge in value]
                if all(
                    len(edge) == 2
                    and all(type(v) is int and 0 <= v < n for v in edge)
                    and edge[0] != edge[1]
                    for edge in edges
                ):
                    return Graph.from_edges(n, edges)
            except (TypeError, ValueError):
                pass
    return None


def run_search(
    smsg: Path,
    output_dir: Path,
    timeout_seconds: int,
    drat_trim: Path | None = None,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    cnf = output_dir / "k43-k5-free.cnf"
    encoding = write_k43_cnf(43, cnf)
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            [str(smsg), "--vertices", "43", "--dimacs", str(cnf)],
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
        elapsed = time.perf_counter() - started
        if proc.returncode == 10:
            status = "SAT"
        elif proc.returncode == 20:
            status = "UNSAT"
        else:
            status = "UNKNOWN"
        stdout, stderr, return_code = proc.stdout, proc.stderr, proc.returncode
    except subprocess.TimeoutExpired as exc:
        elapsed = time.perf_counter() - started
        status = "TIMEOUT"
        stdout = (exc.stdout or b"").decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = (exc.stderr or b"").decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        return_code = None

    (output_dir / "sms.stdout.txt").write_text(stdout, encoding="utf-8")
    (output_dir / "sms.stderr.txt").write_text(stderr, encoding="utf-8")
    record: dict[str, Any] = {
        "schema": "rre.sms-k43-search",
        "schema_version": 1,
        "solver": "SAT Modulo Symmetries smsg",
        "symmetry_mode": "SMS dynamic graph isomorph rejection enabled",
        "status": status,
        "return_code": return_code,
        "elapsed_seconds": elapsed,
        "timeout_seconds": timeout_seconds,
        **encoding,
        "sms_stdout_sha256": hashlib.sha256(stdout.encode()).hexdigest(),
        "sms_stderr_sha256": hashlib.sha256(stderr.encode()).hexdigest(),
        "independent_verification": None,
        "drat_check": None,
        "interpretation": "No global claim is made unless a model is RRE-verified or base-CNF UNSAT is independently DRAT-verified.",
    }
    if status == "SAT":
        graph = decode_graph(stdout, 43)
        if graph is None:
            record["status"] = "SAT_UNDECODED"
            record["interpretation"] = "SMS reported SAT but its edge-list output could not be decoded; no witness claim."
        else:
            verification = verify_graph(graph)
            record["independent_verification"] = verification
            record["graph_sha256"] = graph.digest()
            record["red_edges"] = graph.edges()
            record["witness_verified"] = bool(verification["valid"])
            (output_dir / "k43-witness.json").write_text(
                json.dumps({
                    "vertices": 43,
                    "red_edges": graph.edges(),
                    "graph_sha256": graph.digest(),
                    "verification": verification,
                }, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            if not verification["valid"]:
                record["status"] = "INVALID_MODEL"
    elif status == "UNSAT" and drat_trim is not None:
        proof = output_dir / "k43-base.cnf.drat"
        proof_started = time.perf_counter()
        try:
            base = subprocess.run(
                [str(smsg), "--dimacs", str(cnf), "--no-SMS", "--proof", str(proof)],
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                check=False,
            )
            if base.returncode == 20 and proof.exists():
                check = subprocess.run(
                    [str(drat_trim), str(cnf), str(proof)],
                    capture_output=True,
                    text=True,
                    timeout=timeout_seconds,
                    check=False,
                )
                proof_status = "VERIFIED" if check.returncode == 0 and "s VERIFIED" in check.stdout else "FAILED"
            else:
                check = None
                proof_status = "NO_PROOF"
            record["drat_check"] = {
                "status": proof_status,
                "base_solver_return_code": base.returncode,
                "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest() if proof.exists() else None,
                "proof_bytes": proof.stat().st_size if proof.exists() else None,
                "checker_stdout": "" if check is None else check.stdout,
                "checker_stderr": "" if check is None else check.stderr,
                "elapsed_seconds": time.perf_counter() - proof_started,
            }
        except subprocess.TimeoutExpired:
            record["drat_check"] = {
                "status": "TIMEOUT",
                "elapsed_seconds": time.perf_counter() - proof_started,
            }
    record["artifact_hashes"] = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(output_dir.iterdir()) if p.is_file()
    }
    (output_dir / "summary.json").write_text(
        json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(record, indent=2))
    return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smsg", type=Path, required=True)
    parser.add_argument("--drat-trim", type=Path)
    parser.add_argument("--timeout-seconds", type=int, default=21600)
    parser.add_argument("--output-dir", type=Path, default=Path("sms-k43-run"))
    args = parser.parse_args()
    run_search(args.smsg, args.output_dir, args.timeout_seconds, args.drat_trim)


if __name__ == "__main__":
    main()
