"""Restartable, separately manifested R(5,5) order 43-46 campaigns."""
from __future__ import annotations

import json
import os
import platform
import tempfile
from hashlib import sha256
from pathlib import Path
from typing import Any

from .catalog import compare_candidate_to_catalog
from .certificate import import_certificate
from .compare import run_comparison
from .external_alethe import verify_with_carcara
from .external_proof import verify_with_drat_trim
from .graph import Graph
from .solvers import _source_revision, sha256_file
from .verify import verify_graph

_SCHEMA = "rre.r55-research-campaign"
_VERSION = 1


def _canonical_digest(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256(encoded).hexdigest()


def _save_json_atomic(path: Path, payload: dict[str, Any]) -> None:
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


def _save_checkpoint(path: Path, payload: dict[str, Any]) -> None:
    _save_json_atomic(path, {**payload, "sha256": _canonical_digest(payload)})


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _load_checkpoint(path: Path, expected: dict[str, Any]) -> dict[str, Any]:
    try:
        document = json.loads(
            path.read_text(encoding="utf-8"), object_pairs_hook=_reject_duplicate_keys
        )
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("campaign checkpoint is unreadable or invalid JSON") from exc
    if not isinstance(document, dict) or set(document) != {
        *expected, "completed", "errors", "sha256"
    }:
        raise ValueError("campaign checkpoint fields do not match schema")
    payload = {key: value for key, value in document.items() if key != "sha256"}
    if document["sha256"] != _canonical_digest(payload):
        raise ValueError("campaign checkpoint integrity hash mismatch")
    for key, value in expected.items():
        if type(payload.get(key)) is not type(value) or payload[key] != value:
            raise ValueError(f"campaign configuration mismatch: {key}")
    if not isinstance(payload["completed"], dict) or not isinstance(payload["errors"], dict):
        raise TypeError("campaign checkpoint completed/errors must be objects")
    return payload



def _audit_candidate_outputs(run_dir: Path, vertices: int) -> list[dict[str, Any]]:
    """Load candidate artifacts, deduplicate by graph hash, and audit 42-subgraphs."""
    candidates: dict[str, dict[str, Any]] = {}
    artifact_errors: list[dict[str, str]] = []
    sources = [
        ("dfs", run_dir / "dfs" / "candidate.json", "certificate"),
        ("dfs_native", run_dir / "dfs_native" / "candidate.json", "certificate"),
        ("sat", run_dir / "sat" / f"r55-{vertices}.model.json", "model"),
        ("smt", run_dir / "smt" / f"r55-{vertices}.z3.model.json", "model"),
        ("cvc5", run_dir / "cvc5" / f"r55-{vertices}.cvc5.model.json", "model"),
    ]
    for engine, path, kind in sources:
        if not path.is_file():
            continue
        try:
            if kind == "certificate":
                graph = import_certificate(path)
            else:
                payload = json.loads(path.read_text(encoding="utf-8"))
                if payload.get("vertices") != vertices:
                    raise ValueError("model vertex count does not match campaign order")
                graph = Graph.from_edges(vertices, payload["red_edges"])
                if payload.get("graph_sha256") != graph.digest():
                    raise ValueError("model graph hash mismatch")
            if not verify_graph(graph)["valid"]:
                raise ValueError("candidate artifact failed independent graph verification")
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as exc:
            artifact_errors.append({
                "engine": engine, "path": str(path),
                "error_type": type(exc).__name__, "error": str(exc),
            })
            continue
        digest = graph.digest()
        if digest not in candidates:
            candidates[digest] = {"graph": graph, "sources": []}
        candidates[digest]["sources"].append(engine)

    audits: list[dict[str, Any]] = []
    for digest, item in candidates.items():
        try:
            result = compare_candidate_to_catalog(item["graph"])
        except RuntimeError as exc:
            result = {"status": "audit_unavailable_or_failed", "error": str(exc)}
        audits.append({
            "candidate_graph_sha256": digest,
            "candidate_sources": item["sources"],
            "catalog_audit": result,
        })
    if artifact_errors:
        audits.append({"status": "invalid_candidate_artifacts", "errors": artifact_errors})
    return audits

def _verify_external_proofs(
    run_dir: Path,
    vertices: int,
    comparison: dict[str, Any],
    *,
    drat_trim_checker: str | Path | None,
    carcara_checker: str | Path | None,
    proof_timeout_seconds: float,
) -> dict[str, Any]:
    """Cross-check emitted UNSAT certificates; never promote bare UNSAT to proof."""
    checks: dict[str, Any] = {}
    sat_status = comparison["runs"]["sat"]["normalized_status"]
    cnf = run_dir / "sat" / f"r55-{vertices}.cnf"
    drup = run_dir / "sat" / f"r55-{vertices}.drup"
    if drup.is_file():
        if drat_trim_checker is None:
            checks["glucose4"] = {
                "status": "checker_not_configured", "verified": False,
                "proof_path": str(drup), "proof_sha256": sha256_file(drup),
            }
        else:
            try:
                checks["glucose4"] = verify_with_drat_trim(
                    cnf, drup, drat_trim_checker,
                    timeout_seconds=proof_timeout_seconds,
                )
            except (OSError, ValueError, RuntimeError) as exc:
                checks["glucose4"] = {
                    "status": "not_verified", "verified": False,
                    "error_type": type(exc).__name__, "error": str(exc),
                }
    else:
        checks["glucose4"] = {
            "status": "missing_proof" if sat_status == "unsat" else "not_applicable",
            "verified": False,
            "solver_status": sat_status,
            "reason": "No DRUP artifact was emitted for this run.",
        }

    cvc5_status = comparison["runs"]["cvc5"]["normalized_status"]
    smt2 = run_dir / "cvc5" / f"r55-{vertices}.smt2"
    alethe = run_dir / "cvc5" / f"r55-{vertices}.alethe"
    if alethe.is_file():
        if carcara_checker is None:
            checks["cvc5"] = {
                "status": "checker_not_configured", "verified": False,
                "proof_path": str(alethe), "proof_sha256": sha256_file(alethe),
            }
        else:
            try:
                checks["cvc5"] = verify_with_carcara(
                    smt2, alethe, carcara_checker,
                    timeout_seconds=proof_timeout_seconds,
                )
            except (OSError, ValueError, RuntimeError) as exc:
                checks["cvc5"] = {
                    "status": "not_verified", "verified": False,
                    "error_type": type(exc).__name__, "error": str(exc),
                }
    else:
        checks["cvc5"] = {
            "status": "missing_proof" if cvc5_status == "unsat" else "not_applicable",
            "verified": False,
            "solver_status": cvc5_status,
            "reason": "No Alethe artifact was emitted for this run.",
        }

    z3_status = comparison["runs"]["smt"]["normalized_status"]
    checks["z3"] = {
        "status": "solver_only_unsat_uncertified" if z3_status == "unsat" else "no_proof_backend",
        "verified": False,
        "solver_status": z3_status,
        "reason": "This RRE Z3 adapter does not export an independently checked proof.",
    }
    check_dir = run_dir / "proof-checks"
    for name, result in checks.items():
        _save_json_atomic(check_dir / f"{name}.json", result)
    return checks


def run_research_campaign(
    vertices: tuple[int, ...],
    output_dir: str | Path,
    *,
    dfs_node_limit: int = 100_000,
    native_dfs_node_limit: int | None = None,
    sat_conflict_budget: int = 0,
    smt_timeout_ms: int = 0,
    wall_timeout_seconds: float = 300.0,
    resume: bool = False,
    drat_trim_checker: str | Path | None = None,
    carcara_checker: str | Path | None = None,
    proof_timeout_seconds: float = 3600.0,
) -> dict[str, Any]:
    """Run independent DFS/SAT/SMT/cvc5 comparisons for each requested order.

    The campaign checkpoint is atomically updated after each completed order.
    A crash during one order leaves that attempt's artifacts intact; resume
    starts a fresh numbered attempt for that order rather than trusting partial
    files. Completed manifests are SHA-256 checked before reuse.
    """
    if not isinstance(vertices, tuple) or not vertices:
        raise ValueError("vertices must be a non-empty tuple")
    if any(type(n) is not int or n not in {43, 44, 45, 46} for n in vertices):
        raise ValueError("campaign orders must be selected from 43, 44, 45, 46")
    if len(set(vertices)) != len(vertices):
        raise ValueError("campaign orders must be unique")
    if type(resume) is not bool:
        raise TypeError("resume must be a bool")
    if type(proof_timeout_seconds) not in (int, float) or proof_timeout_seconds <= 0:
        raise ValueError("proof_timeout_seconds must be positive")
    if type(dfs_node_limit) is not int or dfs_node_limit < 1:
        raise ValueError("dfs_node_limit must be positive")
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
    checkpoint_path = root / "campaign.checkpoint.json"
    expected = {
        "schema": _SCHEMA,
        "version": _VERSION,
        "rre_source_revision": _source_revision(),
        "vertices": list(vertices),
        "dfs_node_limit": dfs_node_limit,
        "native_dfs_node_limit": native_dfs_node_limit,
        "sat_conflict_budget": sat_conflict_budget,
        "smt_timeout_ms": smt_timeout_ms,
        "wall_timeout_seconds": float(wall_timeout_seconds),
        "drat_trim_checker": str(drat_trim_checker) if drat_trim_checker is not None else None,
        "carcara_checker": str(carcara_checker) if carcara_checker is not None else None,
        "proof_timeout_seconds": float(proof_timeout_seconds),
    }
    if resume:
        payload = _load_checkpoint(checkpoint_path, expected)
    else:
        if root.exists() and any(root.iterdir()):
            raise FileExistsError("campaign output directory is not empty; use resume=True")
        root.mkdir(parents=True, exist_ok=True)
        payload = {**expected, "completed": {}, "errors": {}}
        _save_checkpoint(checkpoint_path, payload)

    completed: dict[str, Any] = payload["completed"]
    errors: dict[str, Any] = payload["errors"]
    for order_key, record in completed.items():
        if order_key not in {str(n) for n in vertices} or not isinstance(record, dict):
            raise ValueError("campaign checkpoint contains an invalid completed order")
        required_record_fields = {
            "order", "attempt", "run_directory", "manifest_path",
            "manifest_sha256", "cross_solver_consistent", "engine_statuses",
            "candidate_catalog_audits", "proof_checks",
        }
        if set(record) != required_record_fields:
            raise ValueError("campaign checkpoint completed record has invalid fields")
        if type(record["order"]) is not int or record["order"] != int(order_key):
            raise ValueError("campaign checkpoint order identity mismatch")
        if type(record["attempt"]) is not int or record["attempt"] < 1:
            raise ValueError("campaign checkpoint attempt number is invalid")
        relative_manifest = Path(record["manifest_path"])
        if relative_manifest.is_absolute() or ".." in relative_manifest.parts:
            raise ValueError("campaign checkpoint manifest path escapes output directory")
        manifest_path = (root / relative_manifest).resolve()
        if root.resolve() not in manifest_path.parents:
            raise ValueError("campaign checkpoint manifest path escapes output directory")
        digest = record["manifest_sha256"]
        if not isinstance(digest, str) or len(digest) != 64 or any(
            char not in "0123456789abcdef" for char in digest
        ):
            raise ValueError("campaign checkpoint manifest hash is invalid")
        if not manifest_path.is_file() or sha256_file(manifest_path) != digest:
            raise ValueError(f"completed order {order_key} manifest hash mismatch")

    for n in vertices:
        key = str(n)
        if key in completed:
            continue
        order_dir = root / f"n{n}"
        order_dir.mkdir(parents=True, exist_ok=True)
        previous = [
            int(path.name.removeprefix("run-"))
            for path in order_dir.glob("run-*")
            if path.is_dir() and path.name.removeprefix("run-").isdigit()
        ]
        attempt = max(previous, default=0) + 1
        run_dir = order_dir / f"run-{attempt:03d}"
        try:
            comparison = run_comparison(
                n, run_dir,
                dfs_node_limit=dfs_node_limit,
                native_dfs_node_limit=native_dfs_node_limit,
                sat_conflict_budget=sat_conflict_budget,
                smt_timeout_ms=smt_timeout_ms,
                wall_timeout_seconds=wall_timeout_seconds,
            )
            manifest_path = Path(comparison["manifest_path"])
            candidate_catalog_audits = _audit_candidate_outputs(run_dir, n)
            proof_checks = _verify_external_proofs(
                run_dir, n, comparison,
                drat_trim_checker=drat_trim_checker,
                carcara_checker=carcara_checker,
                proof_timeout_seconds=float(proof_timeout_seconds),
            )
            record = {
                "order": n,
                "attempt": attempt,
                "run_directory": str(run_dir.relative_to(root)),
                "manifest_path": str(manifest_path.relative_to(root)),
                "manifest_sha256": sha256_file(manifest_path),
                "cross_solver_consistent": comparison["cross_solver_consistent"],
                "engine_statuses": {
                    engine: result["normalized_status"]
                    for engine, result in comparison["runs"].items()
                },
                "candidate_catalog_audits": candidate_catalog_audits,
                "proof_checks": proof_checks,
            }
            completed[key] = record
            errors.pop(key, None)
        except (OSError, ValueError, RuntimeError, TypeError, ImportError) as exc:  # retry on resume
            errors[key] = {
                "order": n, "attempt": attempt,
                "error_type": type(exc).__name__, "error": str(exc),
            }
        _save_checkpoint(
            checkpoint_path, {**expected, "completed": completed, "errors": errors}
        )

    status = "complete" if len(completed) == len(vertices) else "partial"
    manifest = {
        "schema": _SCHEMA,
        "schema_version": _VERSION,
        "status": status,
        "rre_source_revision": _source_revision(),
        "environment": {"platform": platform.platform()},
        "configuration": expected,
        "completed": completed,
        "errors": errors,
        "interpretation": (
            "Each order is an independent experiment. SAT models are graph-verified. "
            "Glucose4 DRUP and cvc5 Alethe proofs are certified only when the configured "
            "external checker accepts the exact input and proof bytes. Z3 UNSAT remains "
            "solver-only and uncertified. Timeouts and resource limits are inconclusive. "
            "This campaign does not itself solve R(5,5)."
        ),
    }
    final_path = root / "campaign.manifest.json"
    _save_json_atomic(final_path, manifest)
    manifest["manifest_path"] = str(final_path)
    return manifest
