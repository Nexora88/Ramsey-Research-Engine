from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any


_ARTIFACT = re.compile(r"rre-ai-guided-k43-cube-(\\d+)$")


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


def merge_cube_artifacts(artifact_root: str | Path, output_dir: str | Path) -> dict[str, Any]:
    """Merge independent worker artifacts without trusting a bare solver status.

    Each artifact contributes only the checkpoint record for the cube named by
    its artifact directory. Missing worker artifacts leave the global result
    UNKNOWN. SAT and UNSAT records are accepted only with their required
    verification metadata and matching payload hashes.
    """
    root = Path(artifact_root)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, Any] | None = None
    metadata: dict[str, Any] | None = None
    merged: dict[str, Any] = {}
    seen_indices: set[int] = set()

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

        cube_count = manifest.get("cube_count")
        cubes = manifest.get("cubes")
        if type(cube_count) is not int or not isinstance(cubes, list) or len(cubes) != cube_count:
            raise ValueError("invalid exhaustive cube manifest")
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
        if current_metadata["formula_sha256"] != manifest.get("formula_sha256"):
            raise ValueError(f"{artifact_dir}: checkpoint formula hash differs from manifest")
        if current_metadata["cube_depth"] != manifest.get("cube_depth"):
            raise ValueError(f"{artifact_dir}: checkpoint depth differs from manifest")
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
        if terminal and status == "sat":
            witness = artifact_dir / cube_id / "witness.graph6"
            if record.get("verification", {}).get("valid") is not True:
                raise ValueError(f"{artifact_dir}: SAT witness lacks successful graph verification")
            if not witness.is_file() or _sha256(witness) != record.get("graph6_sha256"):
                raise ValueError(f"{artifact_dir}: SAT witness is missing or has a hash mismatch")
        elif terminal and status == "unsat":
            proof = artifact_dir / cube_id / "cube.drup"
            cnf = artifact_dir / cube_id / "cube.cnf"
            if record.get("proof_verified_internal") is not True or record.get("proof_verified_external") is not True:
                raise ValueError(f"{artifact_dir}: terminal UNSAT lacks both proof checks")
            if not proof.is_file() or _sha256(proof) != record.get("proof_sha256"):
                raise ValueError(f"{artifact_dir}: DRUP proof is missing or has a hash mismatch")
            if not cnf.is_file() or _sha256(cnf) != record.get("cube_cnf_sha256"):
                raise ValueError(f"{artifact_dir}: cube CNF is missing or has a hash mismatch")
        elif terminal:
            raise ValueError(f"{artifact_dir}: unsupported terminal cube status {status!r}")
        merged[cube_id] = record

    if manifest is None or metadata is None:
        raise ValueError("no usable K43 cube manifests/checkpoints were found")

    cube_count = manifest["cube_count"]
    sat_witness = next(
        (record for record in merged.values() if record.get("terminal") is True and record.get("status") == "sat"),
        None,
    )
    all_unsat = (
        len(merged) == cube_count
        and all(
            merged.get(f"cube-{index:04d}", {}).get("status") == "unsat"
            and merged.get(f"cube-{index:04d}", {}).get("terminal") is True
            and merged.get(f"cube-{index:04d}", {}).get("proof_verified_external") is True
            for index in range(cube_count)
        )
    )
    status = "sat" if sat_witness is not None else ("unsat" if all_unsat else "unknown")

    checkpoint = {
        **metadata,
        "cubes": {key: merged[key] for key in sorted(merged)},
    }
    result = {
        "schema": "rre.ai-guided-exact-k43/v1",
        "status": status,
        "vertices": metadata["vertices"],
        "formula_sha256": manifest["formula_sha256"],
        "cube_depth": manifest["cube_depth"],
        "cube_count": cube_count,
        "completed_cubes": len(merged),
        "selected_cube_indices": list(range(cube_count)),
        "per_cube_status": {
            f"cube-{index:04d}": merged.get(f"cube-{index:04d}", {}).get("status", "missing")
            for index in range(cube_count)
        },
        "sat_witness": sat_witness,
        "all_unsat_proofs_externally_verified": all_unsat,
        "interpretation": (
            "Global SAT requires an independently verified full K43 witness. "
            "Global UNSAT requires all exhaustive cubes to have internally and "
            "externally verified DRUP/DRAT proofs. Missing or UNKNOWN cubes keep "
            "the global status UNKNOWN."
        ),
    }
    _write_json(output / "cube_manifest.json", manifest)
    _write_json(output / "checkpoint.json", checkpoint)
    _write_json(output / "campaign.result.json", result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge independently archived K43 cube worker artifacts")
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    print(json.dumps(
        merge_cube_artifacts(args.artifact_root, args.output_dir),
        indent=2,
        sort_keys=True,
    ))


if __name__ == "__main__":
    main()
