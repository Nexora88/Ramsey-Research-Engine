"""Pinned SAT/SMT solver adapters and reproducible run records."""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import threading
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Self

from .graph import Graph
from .proof import verify_drup
from .sat import build_r55_cnf, verify_boolean_model, write_dimacs, write_smt2
from .verify import verify_graph

PYSAT_VERSION = "1.8.dev24"
Z3_VERSION = "4.13.0.0"
PSUTIL_VERSION = "6.1.1"


@dataclass(frozen=True, slots=True)
class RunMetrics:
    solver: str
    solver_version: str
    status: str
    elapsed_seconds: float
    peak_rss_bytes: int
    formula_sha256: str
    solver_output_sha256: str | None
    proof_sha256: str | None
    proof_verified: bool | None
    proof_verifier: str | None
    variables: int
    clauses: int
    vertices: int
    platform: str
    python_version: str
    parameters: dict[str, Any]


class _PeakRSS:
    def __init__(self) -> None:
        try:
            import psutil
        except ImportError as exc:
            raise RuntimeError("Install the pinned solver extra: pip install -e .[solvers]") from exc
        self.psutil = psutil
        self.process = psutil.Process()
        self.peak = self.process.memory_info().rss
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self._sample, daemon=True)

    def _sample(self) -> None:
        while not self.stop.wait(0.01):
            try:
                self.peak = max(self.peak, self.process.memory_info().rss)
            except self.psutil.Error:
                return

    def __enter__(self) -> Self:
        self.thread.start()
        return self

    def __exit__(self, *_: object) -> None:
        self.stop.set()
        self.thread.join()
        self.peak = max(self.peak, self.process.memory_info().rss)


def _require_distribution_version(name: str, expected: str) -> str:
    from importlib.metadata import version

    actual = version(name)
    if actual != expected:
        raise RuntimeError(f"{name} version mismatch: expected {expected}, found {actual}")
    return actual


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _source_revision() -> str | None:
    override = os.environ.get("RRE_SOURCE_REVISION")
    if override:
        return override
    root = Path(__file__).resolve().parent.parent
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, check=True,
            capture_output=True, text=True, timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    revision = result.stdout.strip()
    return revision or None


def _write_manifest(path: Path, metrics: RunMetrics, *, command: list[str],
                    input_path: Path, output_path: Path | None,
                    proof_path: Path | None) -> None:
    payload = {
        "schema_version": 1,
        "rre_source_revision": _source_revision(),
        "run": asdict(metrics),
        "command": command,
        "input": {"path": str(input_path), "sha256": metrics.formula_sha256},
        "solver_output": (
            {"path": str(output_path), "sha256": metrics.solver_output_sha256}
            if output_path and metrics.solver_output_sha256 else None
        ),
        "proof": (
            {"path": str(proof_path), "sha256": metrics.proof_sha256,
             "verified": metrics.proof_verified, "verifier": metrics.proof_verifier}
            if proof_path and metrics.proof_sha256 else None
        ),
        "environment": {
            "os": platform.platform(),
            "python": platform.python_version(),
            "pysat": PYSAT_VERSION,
            "z3": Z3_VERSION,
            "psutil": PSUTIL_VERSION,
        },
    }
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def run_pysat(
    vertices: int, output_dir: str | Path, *, conflict_budget: int = 0,
    symmetry_breaking: bool = False,
) -> RunMetrics:
    """Run deterministic single-thread Glucose4; verify SAT models and DRUP proofs."""
    from pysat.formula import CNF
    from pysat.solvers import Glucose4

    _require_distribution_version("python-sat", PYSAT_VERSION)
    _require_distribution_version("psutil", PSUTIL_VERSION)
    if conflict_budget < 0:
        raise ValueError("conflict_budget must be non-negative")
    if type(symmetry_breaking) is not bool:
        raise TypeError("symmetry_breaking must be a bool")
    formula = build_r55_cnf(vertices, symmetry_breaking=symmetry_breaking)
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    cnf_path = directory / f"r55-{vertices}.cnf"
    model_path = directory / f"r55-{vertices}.model.json"
    proof_path = directory / f"r55-{vertices}.drup"
    manifest_path = directory / f"r55-{vertices}.pysat.manifest.json"
    for stale in (model_path, proof_path, manifest_path):
        stale.unlink(missing_ok=True)
    with cnf_path.open("w", encoding="utf-8", newline="\n") as stream:
        write_dimacs(formula, stream)
    formula_hash = sha256_file(cnf_path)

    started = time.perf_counter()
    with _PeakRSS() as memory, Glucose4(with_proof=True) as solver:
        parsed_cnf = CNF(from_file=str(cnf_path))
        solver.append_formula(parsed_cnf.clauses)
        if conflict_budget:
            solver.conf_budget(conflict_budget)
            sat = solver.solve_limited(expect_interrupt=True)
        else:
            sat = solver.solve()
        proof_lines = solver.get_proof() if sat is False else None
        model = solver.get_model() if sat is True else None
    elapsed = time.perf_counter() - started

    status = "unknown" if sat is None else ("sat" if sat else "unsat")
    output_hash: str | None = None
    proof_hash: str | None = None
    proof_verified: bool | None = None
    proof_verifier: str | None = None
    if model is not None:
        assignment = {index: False for index in range(1, formula.variable_count + 1)}
        assignment.update({abs(lit): lit > 0 for lit in model if abs(lit) <= formula.variable_count})
        if not verify_boolean_model(formula, assignment):
            raise RuntimeError("Glucose4 returned a model rejected by RRE's CNF verifier")
        red_edges = [edge for index, edge in enumerate(formula.variables, start=1)
                     if assignment[index]]
        graph = Graph.from_edges(vertices, red_edges)
        graph_check = verify_graph(graph)
        if not graph_check["valid"]:
            raise RuntimeError("SAT model failed independent monochromatic-K5 graph verification")
        model_payload = {
            "solver": "Glucose4", "vertices": vertices,
            "red_edges": red_edges, "graph_sha256": graph.digest(),
            "verification": graph_check,
        }
        model_path.write_text(json.dumps(model_payload, indent=2) + "\n", encoding="utf-8")
        output_hash = sha256_file(model_path)
    if proof_lines:
        proof_path.write_text("\n".join(proof_lines) + "\n", encoding="utf-8")
        proof_hash = sha256_file(proof_path)
        proof_verified, _ = verify_drup(
            formula.clauses, proof_lines, variable_count=formula.variable_count
        )
        proof_verifier = "RRE independent DRUP unit-propagation checker"
        if not proof_verified:
            raise RuntimeError("Glucose4 UNSAT proof failed independent DRUP verification")
    elif sat is False:
        proof_verified = False
        proof_verifier = "No proof emitted; UNSAT is not certified"

    metrics = RunMetrics(
        solver="Glucose4", solver_version=PYSAT_VERSION, status=status,
        elapsed_seconds=elapsed, peak_rss_bytes=memory.peak,
        formula_sha256=formula_hash, solver_output_sha256=output_hash,
        proof_sha256=proof_hash, proof_verified=proof_verified,
        proof_verifier=proof_verifier, variables=formula.variable_count,
        clauses=formula.clause_count, vertices=vertices, platform=platform.platform(),
        python_version=platform.python_version(),
        parameters={"proof": True, "conflict_budget": conflict_budget,
                    "symmetry_breaking": symmetry_breaking,
                    "threads": 1, "memory_sample_interval_ms": 10},
    )
    _write_manifest(
        manifest_path, metrics,
        command=["Glucose4", "--proof", f"--symmetry-breaking={symmetry_breaking}"],
        input_path=cnf_path, output_path=model_path if output_hash else None,
        proof_path=proof_path if proof_hash else None,
    )
    return metrics


def run_z3(vertices: int, output_dir: str | Path, *, timeout_ms: int = 0) -> RunMetrics:
    """Run Z3 on the generated SMT-LIB2 file and verify SAT models."""
    import z3

    _require_distribution_version("z3-solver", Z3_VERSION)
    _require_distribution_version("psutil", PSUTIL_VERSION)
    formula = build_r55_cnf(vertices)
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    smt_path = directory / f"r55-{vertices}.smt2"
    model_path = directory / f"r55-{vertices}.z3.model.json"
    manifest_path = directory / f"r55-{vertices}.z3.manifest.json"
    for stale in (model_path, manifest_path):
        stale.unlink(missing_ok=True)
    with smt_path.open("w", encoding="utf-8", newline="\n") as stream:
        write_smt2(vertices, stream)
    formula_hash = sha256_file(smt_path)

    started = time.perf_counter()
    with _PeakRSS() as memory:
        solver = z3.Solver()
        solver.set(random_seed=0, threads=1)
        if timeout_ms:
            solver.set(timeout=timeout_ms)
        solver.from_file(str(smt_path))
        variables = {
            edge: z3.Bool(f"e_{edge[0]}_{edge[1]}")
            for edge in formula.variables
        }
        result = solver.check()
        model = solver.model() if result == z3.sat else None
    elapsed = time.perf_counter() - started

    status = "sat" if result == z3.sat else ("unsat" if result == z3.unsat else "unknown")
    output_hash: str | None = None
    if model is not None:
        red_edges = [
            edge for edge, variable in variables.items()
            if z3.is_true(model.eval(variable, model_completion=True))
        ]
        graph = Graph.from_edges(vertices, red_edges)
        graph_check = verify_graph(graph)
        if not graph_check["valid"]:
            raise RuntimeError("Z3 model failed independent monochromatic-K5 graph verification")
        payload = {"solver": "Z3", "vertices": vertices, "red_edges": red_edges,
                   "graph_sha256": graph.digest(), "verification": graph_check}
        model_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        output_hash = sha256_file(model_path)

    metrics = RunMetrics(
        solver="Z3", solver_version=_require_distribution_version("z3-solver", Z3_VERSION), status=status,
        elapsed_seconds=elapsed, peak_rss_bytes=memory.peak,
        formula_sha256=formula_hash, solver_output_sha256=output_hash,
        proof_sha256=None, proof_verified=None, proof_verifier=None,
        variables=formula.variable_count, clauses=formula.clause_count,
        vertices=vertices, platform=platform.platform(),
        python_version=platform.python_version(),
        parameters={"timeout_ms": timeout_ms, "threads": 1, "random_seed": 0,
                    "logic": "QF_UF", "memory_sample_interval_ms": 10},
    )
    _write_manifest(manifest_path, metrics, command=["Z3", "QF_UF"],
                    input_path=smt_path, output_path=model_path if output_hash else None,
                    proof_path=None)
    return metrics
