from __future__ import annotations

import argparse
import hashlib
import io
import itertools
import json
import re
import tempfile
from pathlib import Path
from typing import Any

from rre.ai_guided_sat import _cube_literals, _write_cube_dimacs
from rre.external_proof import verify_with_drat_trim
from rre.graph6 import decode_graph6
from rre.proof import verify_drup_files
from rre.sat import build_r55_cnf, write_dimacs
from rre.verify import verify_graph

_ARTIFACT = re.compile(r"rre-ai-guided-k43-cube-(\d+)$")


def _validate_exhaustive_manifest(manifest: dict[str, Any]) -> None:
    """Fail closed unless the manifest is the exact full Boolean cube partition."""
    if manifest.get("vertices") != 43 or type(manifest.get("vertices")) is not int:
        raise ValueError("exhaustive manifest must describe the 43-vertex formula")
    depth = manifest.get("cube_depth")
    cube_count = manifest.get("cube_count")
    split_variables = manifest.get("split_variables")
    cubes = manifest.get("cubes")
    if type(depth) is not int or not 0 <= depth <= 10:
        raise ValueError("invalid cube depth in exhaustive manifest")
    if type(cube_count) is not int or cube_count != 1 << depth:
        raise ValueError("cube count is not exactly 2**cube_depth")
    if not isinstance(split_variables, list) or len(split_variables) != depth:
        raise ValueError("split-variable count differs from cube depth")
    normalized: list[tuple[int, int]] = []
    for edge in split_variables:
        if (not isinstance(edge, list) or len(edge) != 2
                or any(type(vertex) is not int for vertex in edge)):
            raise ValueError("malformed split-variable edge")
        u, v = edge
        if not 0 <= u < v < 43:
            raise ValueError("split-variable edge is outside the 43-vertex formula")
        normalized.append((u, v))
    if len(set(normalized)) != depth:
        raise ValueError("split variables are not unique")
    if not isinstance(cubes, list) or len(cubes) != cube_count:
        raise ValueError("manifest does not contain every exhaustive cube")
    expected_assignments = [list(bits) for bits in itertools.product((False, True), repeat=depth)]
    for index, (record, assignment) in enumerate(zip(cubes, expected_assignments, strict=True)):
        recorded_assignment = record.get("assignment") if isinstance(record, dict) else None
        if (not isinstance(record, dict)
                or type(record.get("index")) is not int
                or record.get("index") != index
                or record.get("cube_id") != f"cube-{index:04d}"
                or not isinstance(recorded_assignment, list)
                or any(type(bit) is not bool for bit in recorded_assignment)
                or recorded_assignment != assignment):
            raise ValueError("cube manifest is not a disjoint, exhaustive ordered Boolean partition")


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, value: dict[str, Any]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _validate_cube_cnf(
    cnf_path: Path,
    manifest: dict[str, Any],
    record: dict[str, Any],
    assignment: list[bool],
    formula: Any,
) -> None:
    """Rebuild the unrestricted base formula and exact cube CNF from source."""
    base_stream = io.StringIO()
    write_dimacs(formula, base_stream)
    base_digest = hashlib.sha256(base_stream.getvalue().encode("ascii")).hexdigest()
    if base_digest != manifest.get("formula_sha256"):
        raise ValueError("rebuilt unrestricted K43 formula hash differs from the campaign manifest")

    split_variables = [tuple(edge) for edge in manifest.get("split_variables", [])]
    units = _cube_literals(formula.variables, split_variables, tuple(assignment))
    if record.get("unit_literals") != units:
        raise ValueError("saved cube unit literals differ from the exhaustive manifest assignment")
    with tempfile.TemporaryDirectory(prefix="rre-k43-cnf-check-") as temporary:
        expected_path = Path(temporary) / "expected-cube.cnf"
        _write_cube_dimacs(formula, units, expected_path)
        if _sha256(expected_path) != _sha256(cnf_path):
            raise ValueError("saved cube CNF is not the exact unrestricted base formula plus its cube units")


def merge_cube_artifacts(
    artifact_root: str | Path,
    output_dir: str | Path,
    *,
    drat_trim_checker: str | Path | None = None,
    proof_timeout_seconds: float = 3600.0,
) -> dict[str, Any]:
    """Merge workers and independently re-run every terminal evidence check.

    A saved verification flag is provenance only: SAT graph6 witnesses are
    decoded and checked again; UNSAT DRUP proofs are checked again internally
    and by the pinned external DRAT-trim executable. Missing cubes remain
    UNKNOWN, never inferred UNSAT.
    """
    root = Path(artifact_root)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    if not root.is_dir():
        raise ValueError(f"artifact root does not exist: {root}")

    manifest: dict[str, Any] | None = None
    metadata: dict[str, Any] | None = None
    merged: dict[str, Any] = {}
    seen_indices: set[int] = set()
    formula: Any | None = None

    for artifact_dir in sorted(path for path in root.iterdir() if path.is_dir()):
        match = _ARTIFACT.fullmatch(artifact_dir.name)
        if match is None:
            continue
        index = int(match.group(1))
        if index in seen_indices:
            raise ValueError(f"duplicate artifact for cube index {index}")
        seen_indices.add(index)

        manifest_path = artifact_dir / "cube_manifest.json"
        if not manifest_path.exists():
            continue
        current_manifest = _read_json(manifest_path)
        if current_manifest.get("schema") != "rre.ai-guided-exact-k43-cube-manifest/v1":
            raise ValueError(f"unsupported cube manifest in {artifact_dir}")
        if manifest is None:
            manifest = current_manifest
        elif current_manifest != manifest:
            raise ValueError("cube manifests differ across worker artifacts")

        _validate_exhaustive_manifest(manifest)
        cube_count = manifest["cube_count"]
        cubes = manifest["cubes"]
        if not 0 <= index < cube_count:
            raise ValueError(f"artifact index {index} is outside the manifest")
        expected = cubes[index]
        cube_id = f"cube-{index:04d}"
        if expected.get("index") != index or expected.get("cube_id") != cube_id:
            raise ValueError("manifest cube ordering/identity is inconsistent")

        checkpoint_path = artifact_dir / "checkpoint.json"
        if not checkpoint_path.exists():
            continue
        checkpoint = _read_json(checkpoint_path)
        current_metadata = {
            key: checkpoint.get(key)
            for key in (
                "schema", "vertices", "formula", "cube_depth", "split_variables",
                "source_core_sha256", "formula_sha256",
            )
        }
        if current_metadata["schema"] != "rre.ai-guided-exact-k43/v1":
            raise ValueError(f"{artifact_dir}: unsupported checkpoint schema")
        if current_metadata["formula_sha256"] != manifest.get("formula_sha256"):
            raise ValueError(f"{artifact_dir}: checkpoint formula hash differs from manifest")
        if current_metadata["cube_depth"] != manifest.get("cube_depth"):
            raise ValueError(f"{artifact_dir}: checkpoint depth differs from manifest")
        if current_metadata["vertices"] != manifest.get("vertices"):
            raise ValueError(f"{artifact_dir}: checkpoint order differs from manifest")
        if current_metadata["split_variables"] != manifest.get("split_variables"):
            raise ValueError(f"{artifact_dir}: split-variable policy differs from manifest")
        if metadata is None:
            metadata = current_metadata
        elif current_metadata != metadata:
            raise ValueError("checkpoint metadata differs across worker artifacts")

        record = checkpoint.get("cubes", {}).get(cube_id)
        if not isinstance(record, dict):
            continue
        if record.get("cube_id") != cube_id or record.get("cube_assignment") != expected.get("assignment"):
            raise ValueError(f"{artifact_dir}: checkpoint cube identity/assignment mismatch")
        if record.get("formula_sha256") != manifest.get("formula_sha256"):
            raise ValueError(f"{artifact_dir}: cube record formula hash mismatch")

        status = record.get("status")
        terminal = record.get("terminal") is True
        cube_dir = artifact_dir / cube_id
        if terminal and status == "sat":
            witness = cube_dir / "witness.graph6"
            if not witness.is_file() or _sha256(witness) != record.get("graph6_sha256"):
                raise ValueError(f"{artifact_dir}: SAT witness is missing or has a hash mismatch")
            graph = decode_graph6(witness.read_bytes())
            if graph.n != 43 or graph.digest() != record.get("graph_sha256"):
                raise ValueError(f"{artifact_dir}: SAT witness graph identity/hash mismatch")
            split_variables = manifest.get("split_variables", [])
            if len(split_variables) != manifest.get("cube_depth"):
                raise ValueError(f"{artifact_dir}: split-variable list has the wrong depth")
            for edge, value in zip(split_variables, expected.get("assignment", []), strict=True):
                u, v = edge
                is_red = bool(graph.adjacency[u] & (1 << v))
                if is_red is not value:
                    raise ValueError(f"{artifact_dir}: SAT witness violates its cube assignment")
            graph_check = verify_graph(graph)
            if graph_check.get("valid") is not True:
                raise ValueError(f"{artifact_dir}: SAT witness contains a monochromatic K5")
            record["restore_validation"] = {
                "sat_witness_rechecked": True,
                "graph_sha256": graph.digest(),
                "verification": graph_check,
            }
        elif terminal and status == "unsat":
            proof = cube_dir / "cube.drup"
            cnf = cube_dir / "cube.cnf"
            if not proof.is_file() or _sha256(proof) != record.get("proof_sha256"):
                raise ValueError(f"{artifact_dir}: DRUP proof is missing or has a hash mismatch")
            if not cnf.is_file() or _sha256(cnf) != record.get("cube_cnf_sha256"):
                raise ValueError(f"{artifact_dir}: cube CNF is missing or has a hash mismatch")
            if drat_trim_checker is None:
                raise ValueError("DRAT-trim checker is required to revalidate terminal UNSAT evidence")
            if formula is None:
                formula = build_r55_cnf(43, symmetry_breaking=False)
            _validate_cube_cnf(cnf, manifest, record, expected.get("assignment", []), formula)
            internal_ok, internal_message = verify_drup_files(cnf, proof)
            if not internal_ok:
                raise ValueError(f"{artifact_dir}: restored DRUP proof failed internal recheck: {internal_message}")
            external = verify_with_drat_trim(
                cnf, proof, drat_trim_checker, timeout_seconds=proof_timeout_seconds
            )
            if external.get("verified") is not True:
                raise ValueError(f"{artifact_dir}: restored DRAT proof failed external recheck")
            record["restore_validation"] = {
                "drup_internal_rechecked": True,
                "drat_trim_external_rechecked": True,
                "external_checker": external,
            }
            record["proof_verified_internal"] = True
            record["proof_verified_external"] = True
        elif terminal:
            raise ValueError(f"{artifact_dir}: unsupported terminal cube status {status!r}")
        merged[cube_id] = record

    if manifest is None or metadata is None:
        raise ValueError("no usable K43 cube manifests/checkpoints were found")

    cube_count = manifest["cube_count"]
    sat_witness = next(
        (record for record in merged.values()
         if record.get("terminal") is True and record.get("status") == "sat"
         and record.get("restore_validation", {}).get("sat_witness_rechecked") is True),
        None,
    )
    all_unsat = (
        len(merged) == cube_count
        and all(
            merged.get(f"cube-{index:04d}", {}).get("status") == "unsat"
            and merged.get(f"cube-{index:04d}", {}).get("terminal") is True
            and merged.get(f"cube-{index:04d}", {}).get("restore_validation", {}).get(
                "drat_trim_external_rechecked"
            ) is True
            for index in range(cube_count)
        )
    )
    status = "sat" if sat_witness is not None else ("unsat" if all_unsat else "unknown")

    checkpoint = {
        **metadata,
        "cubes": {key: merged[key] for key in sorted(merged)},
    }
    observed_cubes = len(merged)
    completed_cubes = sum(
        1 for record in merged.values()
        if record.get("terminal") is True
        and record.get("status") in {"sat", "unsat", "unknown"}
    )
    result = {
        "schema": "rre.ai-guided-exact-k43/v1",
        "status": status,
        "vertices": metadata["vertices"],
        "formula_sha256": manifest["formula_sha256"],
        "cube_depth": manifest["cube_depth"],
        "cube_count": cube_count,
        # Distinguish uploaded checkpoint records from solver-terminal cubes.
        # A cancelled worker can upload a checkpoint whose last status is
        # still "running"; that is observed evidence, not a completed cube.
        "observed_cubes": observed_cubes,
        "completed_cubes": completed_cubes,
        "incomplete_cubes": cube_count - completed_cubes,
        "selected_cube_indices": list(range(cube_count)),
        "per_cube_status": {
            f"cube-{index:04d}": (
                merged[f"cube-{index:04d}"].get("status", "unknown")
                if merged.get(f"cube-{index:04d}", {}).get("terminal") is True
                else ("incomplete" if f"cube-{index:04d}" in merged else "missing")
            )
            for index in range(cube_count)
        },
        "per_cube_checkpoint_status": {
            f"cube-{index:04d}": merged.get(f"cube-{index:04d}", {}).get("status", "missing")
            for index in range(cube_count)
        },
        "sat_witness": sat_witness,
        "all_unsat_proofs_externally_verified": all_unsat,
        "interpretation": (
            "Global SAT requires a re-decoded and independently re-verified full K43 witness. "
            "Global UNSAT requires all exhaustive cubes to pass fresh internal DRUP and "
            "external DRAT-trim verification. Missing or UNKNOWN cubes keep the global "
            "status UNKNOWN."
        ),
    }
    _write_json(output / "cube_manifest.json", manifest)
    _write_json(output / "checkpoint.json", checkpoint)
    _write_json(output / "campaign.result.json", result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge and independently revalidate K43 cube artifacts")
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--drat-trim-checker")
    parser.add_argument("--proof-timeout-seconds", type=float, default=3600.0)
    args = parser.parse_args()
    print(json.dumps(
        merge_cube_artifacts(
            args.artifact_root,
            args.output_dir,
            drat_trim_checker=args.drat_trim_checker,
            proof_timeout_seconds=args.proof_timeout_seconds,
        ),
        indent=2,
        sort_keys=True,
    ))


if __name__ == "__main__":
    main()
