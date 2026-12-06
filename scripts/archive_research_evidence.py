"""Download, hash-check, and validate the selected RRE research evidence artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

REPOSITORY = "Nexora88/Ramsey-Research-Engine"
API = "https://api.github.com"
ARTIFACTS = (
    {
        "id": 15973308634,
        "name": "mckay-328-fixed-core-proofs.zip",
        "kind": "mckay",
        "sha256": "b10d8a2b170c4e0247a92002d1be7bb059e1a0153f5417a2ad10d7c1549c5943",
        "run_id": 47616472533,
        "source_commit": "6ae61ab467662b37257986db81027dbe6d084ae9",
    },
    {
        "id": 15991257985,
        "name": "r55-order43-multi-engine-campaign.zip",
        "kind": "campaign43",
        "sha256": "e8556dfdec3f918c8897fde8713ee6b178fb344e16eeb9cbbda60c7519057b96",
        "run_id": 47636792582,
        "source_commit": "f35a9fe07b8c631e956c21898ae0253fc83bff09",
    },
    {
        "id": 15988495566,
        "name": "exoo-energy12-5m-repair.zip",
        "kind": "energy12",
        "sha256": "d9e6e8c63c6ab25f8504325d6c10b5f0a6d08085828e5ba1c262ffa33060774f",
        "run_id": 47636792581,
        "source_commit": "b9ff0d0eaaa99988613b9d0ec11ade539bea4ea8",
    },
    {
        "id": 15987926885,
        "name": "exoo-energy13-5m-repair.zip",
        "kind": "energy13",
        "sha256": "7b502412ee17eef36202213cda8085a3741e1658c10f84a867e4650054dfc893",
        "run_id": 47636792581,
        "source_commit": "b9ff0d0eaaa99988613b9d0ec11ade539bea4ea8",
    },
    {
        "id": 15953240351,
        "name": "cpp20-dfs-orders43-44.zip",
        "kind": "native43_44",
        "sha256": "0fec14e1f3e19cd603ff027e60b14622d57da0918078aa6348d44f23f095514f",
        "run_id": 47567562119,
        "source_commit": "d481d8b8c2a4d09f21a8ecf51b291918ebc49102",
    },
    {
        "id": 15952856440,
        "name": "cpp20-dfs-orders45-46.zip",
        "kind": "native45_46",
        "sha256": "7b23d0177fe2629b98fbb04dd86de3139700c874c26fe12f06a742664500355b",
        "run_id": 47567562119,
        "source_commit": "d481d8b8c2a4d09f21a8ecf51b291918ebc49102",
    },
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_member(archive: zipfile.ZipFile, name: str) -> str:
    digest = hashlib.sha256()
    with archive.open(name) as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def request_json(url: str, token: str) -> dict:
    request = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        return json.loads(response.read().decode("utf-8"))


def download_artifact(repo: str, token: str, item: dict, destination: Path) -> dict:
    metadata = request_json(
        f"{API}/repos/{repo}/actions/artifacts/{item['id']}", token
    )
    if metadata.get("expired"):
        raise RuntimeError(f"Artifact {item['id']} has expired")
    if metadata.get("digest") != f"sha256:{item['sha256']}":
        raise RuntimeError(f"GitHub metadata digest mismatch for {item['name']}")

    request = urllib.request.Request(
        f"{API}/repos/{repo}/actions/artifacts/{item['id']}/zip",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with (
        urllib.request.urlopen(request, timeout=300) as response,
        destination.open("wb") as output,
    ):
        while chunk := response.read(1024 * 1024):
            output.write(chunk)

    actual = sha256_file(destination)
    if actual != item["sha256"]:
        raise RuntimeError(
            f"Downloaded ZIP digest mismatch for {item['name']}: {actual}"
        )
    return metadata


def verify_mckay(archive: zipfile.ZipFile) -> dict:
    summary = json.loads(archive.read("mckay-42-to-43-summary.json"))
    if (
        summary.get("record_count") != 328
        or summary.get("certified_unsat") != 328
        or summary.get("sat_witnesses") != 0
        or summary.get("inconclusive") != 0
    ):
        raise RuntimeError("McKay summary does not report 328 certified UNSAT cases")

    records = {row["core_index"]: row for row in summary["records"]}
    manifest_paths = [
        name for name in archive.namelist() if name.endswith("/manifest.json")
    ]
    if len(manifest_paths) != 328:
        raise RuntimeError(f"Expected 328 core manifests, found {len(manifest_paths)}")

    for manifest_path in manifest_paths:
        manifest = json.loads(archive.read(manifest_path))
        index = manifest["core_index"]
        prefix = manifest_path.rsplit("/", 1)[0]
        cnf_path = f"{prefix}/extension.cnf"
        proof_path = f"{prefix}/extension.drup"
        cnf_hash = sha256_member(archive, cnf_path)
        proof_hash = sha256_member(archive, proof_path)
        checker = manifest["external_drat_trim"]
        row = records[index]
        if (
            manifest.get("status") != "unsat"
            or not manifest.get("proof_verified")
            or checker.get("status") != "verified"
            or "s VERIFIED" not in checker.get("stdout", "")
            or cnf_hash != manifest.get("formula_sha256")
            or cnf_hash != checker.get("cnf_sha256")
            or proof_hash != checker.get("proof_sha256")
            or row.get("status") != "unsat"
            or row.get("formula_sha256") != cnf_hash
            or row.get("external_drat_trim", {}).get("proof_sha256") != proof_hash
        ):
            raise RuntimeError(f"McKay proof/manifest verification failed at core {index}")

    return {
        "record_count": 328,
        "certified_unsat": 328,
        "external_drat_trim_verified": 328,
        "internal_hash_mismatches": 0,
        "scope": "supplied catalogue only; not an exhaustive classification of all 42-vertex cores",
    }


def verify_targeted(archive: zipfile.ZipFile, expected_energy: int) -> dict:
    manifest = json.loads(archive.read("sha256-manifest.json"))
    for name, expected in manifest.items():
        if sha256_member(archive, name) != expected:
            raise RuntimeError(f"Targeted-repair payload hash mismatch: {name}")

    report = json.loads(archive.read("campaign-report.json"))
    if report.get("conflict_limit_per_solver") != 5_000_000:
        raise RuntimeError("Unexpected targeted-repair conflict limit")
    seed = report["seeds"][0]
    if seed.get("energy") != expected_energy or not seed.get("same_cnf_all_solvers"):
        raise RuntimeError("Unexpected energy seed or non-identical solver CNFs")
    results = {row["solver"]: row for row in seed["results"]}
    if set(results) != {"glucose4", "cadical195", "kissat404"}:
        raise RuntimeError("Targeted-repair solver set is incomplete")
    if (
        results["glucose4"].get("status") != "unknown"
        or results["cadical195"].get("status") != "unknown"
        or results["kissat404"].get("status") != "timeout"
        or results["kissat404"].get("returncode") != -9
    ):
        raise RuntimeError("Targeted-repair statuses differ from the audited result")

    return {
        "energy": expected_energy,
        "critical_vertices": seed["critical_vertex_count"],
        "free_edges": seed["free_edge_count"],
        "fixed_edges": seed["fixed_edge_count"],
        "variables": seed["variables"],
        "clauses": seed["clauses"],
        "cnf_sha256": results["glucose4"]["cnf_sha256"],
        "solver_statuses": {
            key: value["status"] for key, value in results.items()
        },
        "partial_kissat_drat_is_not_a_certified_proof": True,
        "internal_manifest_entries_verified": len(manifest),
    }


def verify_native(archive: zipfile.ZipFile, orders: set[int]) -> dict:
    json_paths = [name for name in archive.namelist() if name.endswith(".json")]
    if len(json_paths) != 1:
        raise RuntimeError("Expected one native benchmark JSON payload")
    report = json.loads(archive.read(json_paths[0]))
    results = report.get("results", [])
    if len(results) != 4:
        raise RuntimeError("Expected four native benchmark configurations")
    if any(
        row.get("vertices") not in orders
        or row.get("decision_nodes") != 1_000_000
        or row.get("parity") != "exact"
        or row.get("status") != "budget_exhausted"
        or row.get("witness") is not None
        for row in results
    ):
        raise RuntimeError("Native benchmark parity/budget validation failed")
    speeds = [row["native_nodes_per_second"] for row in results]
    return {
        "orders": sorted(orders),
        "configurations": len(results),
        "decision_nodes_each": 1_000_000,
        "parity": "exact for all configurations",
        "status": "budget_exhausted for all configurations",
        "native_nodes_per_second_min": min(speeds),
        "native_nodes_per_second_max": max(speeds),
    }


def verify_campaign43(archive: zipfile.ZipFile) -> dict:
    actions = json.loads(archive.read("actions-summary.json"))
    campaign = json.loads(archive.read("campaign.manifest.json"))
    comparison_path = "n43/run-001/comparison.manifest.json"
    comparison_bytes = archive.read(comparison_path)
    comparison_hash = hashlib.sha256(comparison_bytes).hexdigest()
    if (
        actions.get("status") != "complete"
        or campaign.get("status") != "complete"
        or actions["completed"]["43"]["manifest_sha256"] != comparison_hash
        or campaign.get("rre_source_revision")
        != "f35a9fe07b8c631e956c21898ae0253fc83bff09"
    ):
        raise RuntimeError("K43 campaign summary/manifest integrity check failed")

    comparison = json.loads(comparison_bytes)
    runs = comparison["runs"]
    if set(runs) != {"dfs", "dfs_native", "sat", "smt", "cvc5"}:
        raise RuntimeError("K43 campaign engine set is incomplete")
    if any(row.get("normalized_status") != "unknown" for row in runs.values()):
        raise RuntimeError("K43 campaign contains an unexpected definitive result")
    for key in ("dfs", "dfs_native"):
        result = runs[key]["parsed_result"]
        if result.get("status") != "budget_exhausted" or result.get("decision_nodes") != 50_000_000:
            raise RuntimeError(f"K43 {key} budget record is inconsistent")
    if runs["sat"].get("timed_out") is not True:
        raise RuntimeError("K43 Glucose4 wall timeout is not recorded")
    if runs["smt"]["parsed_result"].get("proof_sha256") is not None:
        raise RuntimeError("Unexpected Z3 proof artifact")
    if runs["cvc5"]["parsed_result"].get("proof_path") is not None:
        raise RuntimeError("Unexpected cvc5 Alethe proof artifact")

    expected_hashes = {
        "n43/run-001/sat/r55-43.cnf": "4b931bc6fc5d50900b9f6920375dec5281ef23c2ff44199854ef1836288c296c",
        "n43/run-001/smt/r55-43.smt2": "d3115419eb95da33c2c4a4070a3a80bf132dab9b76ccb20f879dc03fb0463ddc",
        "n43/run-001/cvc5/r55-43.smt2": "d3115419eb95da33c2c4a4070a3a80bf132dab9b76ccb20f879dc03fb0463ddc",
        "n43/run-001/cvc5/cvc5.manifest.json": "36146cb8a62e721de4b34017674be24897ea56b8e28a9ed391c1528ab9160399",
        "n43/run-001/smt/r55-43.z3.manifest.json": "b73b3dadd0bae439a3bb39bf752f54259ffe8d456eda265717a33ad89d4a5f42",
    }
    for path, expected in expected_hashes.items():
        if sha256_member(archive, path) != expected:
            raise RuntimeError(f"K43 campaign payload hash mismatch: {path}")

    return {
        "order": 43,
        "campaign_status": "complete",
        "engine_statuses": {key: row["normalized_status"] for key, row in runs.items()},
        "all_engine_decisions_inconclusive": True,
        "sat_witness": False,
        "certified_unsat_proof": False,
        "verified_payload_hashes": len(expected_hashes),
        "scope": "bounded K43 campaign; no new Ramsey bound",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=REPOSITORY)
    parser.add_argument("--token", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    index = {"repository": args.repo, "artifacts": []}
    checksum_lines = []
    for item in ARTIFACTS:
        path = args.output_dir / item["name"]
        metadata = download_artifact(args.repo, args.token, item, path)
        with zipfile.ZipFile(path) as archive:
            if item["kind"] == "mckay":
                verification = verify_mckay(archive)
            elif item["kind"] == "energy12":
                verification = verify_targeted(archive, 12)
            elif item["kind"] == "energy13":
                verification = verify_targeted(archive, 13)
            elif item["kind"] == "campaign43":
                verification = verify_campaign43(archive)
            elif item["kind"] == "native43_44":
                verification = verify_native(archive, {43, 44})
            else:
                verification = verify_native(archive, {45, 46})

        index["artifacts"].append(
            {
                "name": item["name"],
                "artifact_id": item["id"],
                "workflow_run_id": item["run_id"],
                "source_commit": item["source_commit"],
                "sha256": item["sha256"],
                "expires_at": metadata.get("expires_at"),
                "verification": verification,
            }
        )
        checksum_lines.append(f"{item['sha256']}  {item['name']}")

    audit = subprocess.run(
        [sys.executable, "scripts/audit_ge_2022_example_6_2.py"],
        check=True,
        capture_output=True,
        text=True,
    )
    audit_data = json.loads(audit.stdout)
    example_62 = audit_data["example_6_2"]
    if example_62["red_count"] != 1 or example_62["blue_count"] != 11:
        raise RuntimeError("Ge et al. Example 6.2 audit did not reproduce 1 red / 11 blue")
    audit_path = args.output_dir / "ge-et-al-example6-2-audit.json"
    audit_path.write_text(audit.stdout + "\n", encoding="utf-8")
    checksum_lines.append(f"{sha256_file(audit_path)}  {audit_path.name}")

    (args.output_dir / "evidence-index.json").write_text(
        json.dumps(index, indent=2) + "\n", encoding="utf-8"
    )
    (args.output_dir / "SHA256SUMS").write_text(
        "\n".join(checksum_lines) + "\n", encoding="utf-8"
    )
    notes = (
        "RRE reproducibility evidence snapshot\n\n"
        "This release archives raw, hash-verified benchmark artifacts and reports. "
        "The McKay package contains 328 externally DRAT-trim-verified fixed-core "
        "extension UNSAT proofs, limited to the supplied catalogue. The Exoo "
        "energy-12/13 runs are inconclusive (UNKNOWN/TIMEOUT), not Ramsey proofs. "
        "The C++20 package is a bounded microbenchmark with exact Python/native "
        "parity, not an exhaustive search. The order-43 multi-engine campaign completed with all engines UNKNOWN. "
        "The Ge et al. Example 6.2 audit is an "
        "exhaustive finite count. None of these artifacts determines R(5,5); "
        "the established interval remains 43 <= R(5,5) <= 46.\n"
    )
    (args.output_dir / "release-notes.md").write_text(notes, encoding="utf-8")


if __name__ == "__main__":
    main()
