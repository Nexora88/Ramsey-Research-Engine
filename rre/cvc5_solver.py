"""Proof-producing cvc5 backend for the independent R(5,5) SMT-LIB encoding."""
from __future__ import annotations

import importlib.metadata
import json
import os
import platform
import tempfile
import time
from pathlib import Path
from typing import Any

from .certificate import export_certificate
from .graph import Graph
from .sat import build_r55_cnf, verify_boolean_model, write_smt2
from .solvers import _source_revision, sha256_file
from .verify import verify_graph

CVC5_VERSION = "1.3.4"


def _save_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(payload, stream, sort_keys=True, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _load_cvc5():
    try:
        import cvc5
    except ImportError as exc:
        raise RuntimeError('Install cvc5 with: pip install -e ".[solvers]"') from exc
    actual = importlib.metadata.version("cvc5")
    if actual != CVC5_VERSION:
        raise RuntimeError(f"cvc5 version mismatch: expected {CVC5_VERSION}, found {actual}")
    return cvc5


def _check_smt2(smt2_path: Path, timeout_ms: int):
    cvc5 = _load_cvc5()
    tm = cvc5.TermManager()
    solver = cvc5.Solver(tm)
    solver.setOption("produce-models", "true")
    solver.setOption("produce-proofs", "true")
    solver.setOption("proof-format-mode", "alethe")
    solver.setOption("simplification", "none")
    solver.setOption("dag-thresh", "0")
    solver.setOption("proof-granularity", "theory-rewrite")
    if timeout_ms:
        solver.setOption("tlimit-per", str(timeout_ms))

    parser = cvc5.InputParser(solver)
    parser.setFileInput(cvc5.InputLanguage.SMT_LIB_2_6, str(smt2_path))
    symbol_manager = parser.getSymbolManager()
    while True:
        command = parser.nextCommand()
        if command.isNull():
            break
        if command.getCommandName() == "check-sat":
            break
        command.invoke(solver, symbol_manager)

    started = time.perf_counter()
    result = solver.checkSat()
    elapsed = time.perf_counter() - started
    if result.isSat():
        status = "sat"
    elif result.isUnsat():
        status = "unsat"
    else:
        status = "unknown"

    proof_text: str | None = None
    proof_error: str | None = None
    if status == "unsat":
        try:
            proof = solver.getProof()
            if not proof:
                proof_error = "cvc5 returned an empty proof vector"
            else:
                proof_output = solver.proofToString(proof[0], cvc5.ProofFormat.ALETHE)
                proof_text = (
                    proof_output.decode("utf-8")
                    if isinstance(proof_output, bytes) else str(proof_output)
                )
                if not proof_text.strip():
                    proof_text = None
                    proof_error = "cvc5 returned an empty Alethe proof"
        except (RuntimeError, ValueError, TypeError, AttributeError) as exc:
            proof_error = f"{type(exc).__name__}: {exc}"

    return cvc5, solver, symbol_manager, status, elapsed, proof_text, proof_error


def run_cvc5_smt2(
    smt2_path: str | Path,
    output_dir: str | Path,
    *,
    timeout_ms: int = 0,
) -> dict[str, Any]:
    """Solve an SMT-LIB2 file and export an Alethe proof on UNSAT."""
    if type(timeout_ms) is not int or timeout_ms < 0:
        raise ValueError("timeout_ms must be a non-negative integer")
    source = Path(smt2_path)
    if not source.is_file():
        raise FileNotFoundError(source)
    root = Path(output_dir)
    if root.exists() and any(root.iterdir()):
        raise FileExistsError("cvc5 output directory must be empty or absent")
    root.mkdir(parents=True, exist_ok=True)

    _cvc5, _solver, _symbol_manager, status, elapsed, proof_text, proof_error = (
        _check_smt2(source, timeout_ms)
    )
    proof_path: Path | None = None
    if proof_text is not None:
        proof_path = root / (source.stem + ".alethe")
        proof_path.write_text(proof_text.rstrip() + "\n", encoding="utf-8")

    manifest: dict[str, Any] = {
        "schema": "rre.cvc5-run",
        "schema_version": 1,
        "solver": "cvc5",
        "solver_version": CVC5_VERSION,
        "status": status,
        "timeout_ms": timeout_ms,
        "elapsed_seconds": elapsed,
        "smt2_path": str(source),
        "smt2_sha256": sha256_file(source),
        "proof_path": str(proof_path) if proof_path else None,
        "proof_sha256": sha256_file(proof_path) if proof_path else None,
        "proof_format": "Alethe",
        "proof_error": proof_error,
        "proof_verified_by_carcara": None,
        "rre_source_revision": _source_revision(),
        "platform": platform.platform(),
        "interpretation": (
            "cvc5 SAT is a candidate result and requires independent graph verification. "
            "cvc5 UNSAT is not a proof until the Alethe artifact is accepted by Carcara. "
            "Unknown, timeout, or missing proof output is inconclusive."
        ),
    }
    manifest_path = root / "cvc5.manifest.json"
    _save_json(manifest_path, manifest)
    manifest["manifest_path"] = str(manifest_path)
    return manifest


def run_cvc5(
    vertices: int,
    output_dir: str | Path,
    *,
    timeout_ms: int = 0,
) -> dict[str, Any]:
    """Solve R(5,5) at one order and independently validate any SAT model."""
    formula = build_r55_cnf(vertices)
    root = Path(output_dir)
    smt2_path = root / f"r55-{vertices}.smt2"
    expected_artifacts = [
        smt2_path,
        root / f"r55-{vertices}.alethe",
        root / f"r55-{vertices}.cvc5.model.json",
        root / f"r55-{vertices}.candidate.json",
        root / "cvc5.manifest.json",
    ]
    if any(path.exists() for path in expected_artifacts):
        raise FileExistsError("cvc5 output artifacts already exist")
    root.mkdir(parents=True, exist_ok=True)
    with smt2_path.open("w", encoding="utf-8", newline="\n") as stream:
        write_smt2(vertices, stream)

    _cvc5, solver, symbol_manager, status, elapsed, proof_text, proof_error = (
        _check_smt2(smt2_path, timeout_ms)
    )
    proof_path: Path | None = None
    if proof_text is not None:
        proof_path = root / f"r55-{vertices}.alethe"
        proof_path.write_text(proof_text.rstrip() + "\n", encoding="utf-8")

    model_path: Path | None = None
    candidate_path: Path | None = None
    model_verified = False
    model_error: str | None = None
    if status == "sat":
        assignment: dict[int, bool] = {}
        try:
            edge_ids = {edge: index + 1 for index, edge in enumerate(formula.variables)}
            for term in symbol_manager.getDeclaredTerms():
                symbol = term.getSymbol()
                if not symbol.startswith("e_"):
                    continue
                parts = symbol.split("_")
                if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
                    raise ValueError(f"unexpected edge variable symbol: {symbol}")
                edge = (int(parts[1]), int(parts[2]))
                variable = edge_ids.get(edge)
                if variable is None:
                    raise ValueError(f"unexpected edge variable: {symbol}")
                value = solver.getValue(term)
                if not value.isBooleanValue():
                    raise ValueError(f"non-Boolean model value for {symbol}")
                assignment[variable] = value.getBooleanValue()
            if not verify_boolean_model(formula, assignment):
                raise ValueError("cvc5 model does not satisfy the RRE CNF")
            red_edges = [
                edge for index, edge in enumerate(formula.variables, start=1)
                if assignment[index]
            ]
            graph = Graph.from_edges(vertices, red_edges)
            verification = verify_graph(graph)
            if not verification["valid"]:
                raise ValueError("cvc5 model failed independent graph verification")
            model_path = root / f"r55-{vertices}.cvc5.model.json"
            _save_json(model_path, {
                "vertices": vertices,
                "red_edges": [list(edge) for edge in graph.edges()],
                "graph_sha256": graph.digest(),
                "verified": True,
                "verification": verification,
            })
            candidate_path = root / f"r55-{vertices}.candidate.json"
            export_certificate(
                graph, candidate_path,
                generator={"name": "cvc5", "version": CVC5_VERSION},
            )
            model_verified = True
        except (KeyError, TypeError, ValueError) as exc:
            model_error = f"{type(exc).__name__}: {exc}"

    manifest: dict[str, Any] = {
        "schema": "rre.cvc5-r55-run",
        "schema_version": 1,
        "solver": "cvc5",
        "solver_version": CVC5_VERSION,
        "vertices": vertices,
        "status": status,
        "timeout_ms": timeout_ms,
        "elapsed_seconds": elapsed,
        "smt2_path": str(smt2_path),
        "smt2_sha256": sha256_file(smt2_path),
        "proof_path": str(proof_path) if proof_path else None,
        "proof_sha256": sha256_file(proof_path) if proof_path else None,
        "proof_format": "Alethe",
        "proof_error": proof_error,
        "proof_verified_by_carcara": None,
        "model_path": str(model_path) if model_path else None,
        "candidate_path": str(candidate_path) if candidate_path else None,
        "model_verified": model_verified,
        "model_error": model_error,
        "rre_source_revision": _source_revision(),
        "platform": platform.platform(),
        "interpretation": (
            "A SAT candidate is accepted only after complete CNF and graph verification. "
            "An UNSAT status is not a mathematical proof until its Alethe artifact is "
            "independently accepted by Carcara. Unknown, timeout, and missing proof "
            "output are inconclusive."
        ),
    }
    manifest_path = root / "cvc5.manifest.json"
    _save_json(manifest_path, manifest)
    manifest["manifest_path"] = str(manifest_path)
    return manifest
