"""Archive PR #96 SAT evidence after validating hashes and proof scopes."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import urllib.request
import zipfile

ARTIFACTS = (
    {
        "id": 15973308634,
        "run_id": 47616472533,
        "name": "rre-mckay-42-to-43-run-47616472533.zip",
        "sha256": "b10d8a2b170c4e0247a92002d1be7bb059e1a0153f5417a2ad10d7c1549c5943",
        "kind": "mckay_328",
    },
    {
        "id": 17450665368,
        "run_id": 50819862361,
        "name": "rre-k43-multicandidate-repair-50819862361.zip",
        "sha256": "ce141b8529e4209c53a615632b58eec662302f4d37e70f2e3a6049c28e1b0916",
        "kind": "multicandidate",
    },
    {
        "id": 17467836101,
        "run_id": 50819862351,
        "name": "rre-k43-hitting-set-repair-50819862351.zip",
        "sha256": "4f91fd52272dd830e1469098f23800660df0bb98e76c9eeba1a84d89b4d5fac2",
        "kind": "hitting_set",
    },
    {
        "id": 17446355763,
        "run_id": 50819862571,
        "name": "rre-structured-three-block-k43.zip",
        "sha256": "315369da800b8168a0c009b60ae1579bf5cddf2e399e6b4ea76e56ef30001495",
        "kind": "structured_k43",
    },
    {
        "id": 17446042193,
        "run_id": 50819862571,
        "name": "rre-structured-three-block-k44.zip",
        "sha256": "5410b914660edc1c62c2de30e261f6fa2764616d3d268d0a3da8daaf39e48948",
        "kind": "structured_k44_three_block",
    },
    {
        "id": 17444838588,
        "run_id": 50819862571,
        "name": "rre-structured-relaxed-two-block-k44.zip",
        "sha256": "afc79b98f7734dfed7e1851c09f3b0db6acf8e9bde12d4c466216674f697484a",
        "kind": "structured_k44",
    },
    {
        "id": 17445722572,
        "run_id": 50819862242,
        "name": "rre-exoo-k43-lp-vs-anneal.zip",
        "sha256": "1b9918682bb3afd70683a1901c9aaf3b0c6067ba3721a8bd310eb2ab7000cfde",
        "kind": "exoo_lp_anneal",
    },
    {
        "id": 17445077736,
        "run_id": 50819862517,
        "name": "rre-mckay-42-switch-discovery-50819862517.zip",
        "sha256": "97f59a0610af04123d0591716c9c5b449a3573a927bc98c7a963e7af16365595",
        "kind": "mckay_switch",
    },
    {
        "id": 17445489654,
        "run_id": 50819862294,
        "name": "rre-mckay-656-inventory-50819862294.zip",
        "sha256": "72dc76f674581a79bda3347abd9bd8d45e468cc5792ef28a2f5820ea53f57e46",
        "kind": "mckay_inventory",
    },
    {
        "id": 17445102850,
        "run_id": 50819862294,
        "name": "rre-independent-mckay-audit-50819862294.zip",
        "sha256": "e02e6629ccf24b22fca3743f83c0ac19ce8d06618554d76c9d541bb4c2f2097a",
        "kind": "mckay_independent_audit",
    },
)

API = "https://api.github.com"


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def digest_member(archive: zipfile.ZipFile, name: str) -> str:
    digest = hashlib.sha256()
    with archive.open(name) as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def api_json(url: str, token: str) -> dict:
    request = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        return json.loads(response.read().decode("utf-8"))


def download(repo: str, token: str, item: dict, destination: Path) -> dict:
    metadata = api_json(
        f"{API}/repos/{repo}/actions/artifacts/{item['id']}", token
    )
    if metadata.get("expired"):
        raise RuntimeError(f"Artifact {item['id']} has expired")
    if metadata.get("name") != item["name"].removesuffix(".zip"):
        raise RuntimeError(f"Artifact name mismatch for {item['name']}")
    expected_metadata_digest = metadata.get("digest")
    if expected_metadata_digest and expected_metadata_digest != f"sha256:{item['sha256']}":
        raise RuntimeError(f"GitHub artifact digest mismatch for {item['name']}")

    request = urllib.request.Request(
        f"{API}/repos/{repo}/actions/artifacts/{item['id']}/zip",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
    )
    with urllib.request.urlopen(request, timeout=600) as response, destination.open("wb") as output:
        while chunk := response.read(1024 * 1024):
            output.write(chunk)

    actual = digest_file(destination)
    if actual != item["sha256"]:
        raise RuntimeError(f"ZIP SHA-256 mismatch for {item['name']}: {actual}")
    return metadata


def verify_mckay_328(archive: zipfile.ZipFile) -> dict:
    summary = json.loads(archive.read("mckay-42-to-43-summary.json"))
    if (
        summary.get("record_count") != 328
        or summary.get("certified_unsat") != 328
        or summary.get("sat_witnesses") != 0
        or summary.get("inconclusive") != 0
    ):
        raise RuntimeError("McKay summary does not report 328 certified UNSAT cases")

    records = {row["core_index"]: row for row in summary["records"]}
    manifests = [name for name in archive.namelist() if name.endswith("/manifest.json")]
    if len(manifests) != 328:
        raise RuntimeError(f"Expected 328 McKay manifests, found {len(manifests)}")
    for manifest_path in manifests:
        manifest = json.loads(archive.read(manifest_path))
        index = manifest["core_index"]
        prefix = manifest_path.rsplit("/", 1)[0]
        cnf_hash = digest_member(archive, f"{prefix}/extension.cnf")
        proof_hash = digest_member(archive, f"{prefix}/extension.drup")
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
        "scope": "supplied labelled 42-vertex catalogue only; not a complete catalogue or unrestricted K43 result",
    }


def verify_multicandidate(archive: zipfile.ZipFile) -> dict:
    summary = json.loads(archive.read("summary.json"))
    if (
        summary.get("candidate_count_requested") != 12
        or summary.get("candidate_count_unique") != 12
        or summary.get("repair_attempts") != 8
    ):
        raise RuntimeError("Unexpected multi-candidate campaign dimensions")

    verified = []
    unknown = []
    capped = []
    for index, candidate in enumerate(summary["candidates"], start=1):
        status = candidate.get("status")
        if status == "restricted_neighbourhood_unsat_verified":
            repair = candidate["repair"]
            checker = repair["proof_check"]
            cnf_path = f"candidate-{index:02d}/repair.cnf"
            proof_path = f"candidate-{index:02d}/repair.drup"
            cnf_hash = digest_member(archive, cnf_path)
            proof_hash = digest_member(archive, proof_path)
            if (
                checker.get("status") != "verified"
                or "s VERIFIED" not in checker.get("stdout", "")
                or cnf_hash != repair.get("cnf_sha256")
                or cnf_hash != checker.get("cnf_sha256")
                or proof_hash != checker.get("proof_sha256")
            ):
                raise RuntimeError(f"DRAT evidence mismatch for candidate {index:02d}")
            verified.append(candidate["candidate"])
        elif status == "unknown":
            unknown.append(candidate["candidate"])
        elif status == "repair_attempt_cap_reached":
            capped.append(candidate["candidate"])
        else:
            raise RuntimeError(f"Unexpected candidate status: {status}")

    if (len(verified), len(unknown), len(capped)) != (6, 2, 4):
        raise RuntimeError("Multi-candidate outcome counts differ from audited result")
    return {
        "candidates": 12,
        "restricted_neighbourhood_unsat_drat_verified": verified,
        "unknown": unknown,
        "repair_attempt_cap_reached": capped,
        "scope": "candidate-specific neighbourhoods only; not unrestricted K43",
    }


def verify_hitting_set(archive: zipfile.ZipFile) -> dict:
    result = json.loads(archive.read("k43-hitting-set-repair/result.json"))
    if (
        result.get("status") != "unknown"
        or result.get("vertices") != 43
        or result.get("initial_energy") != 260
        or result.get("variable_count") != 603
        or result.get("clause_count") != 499914
        or result.get("conflict_budget") != 100000000
        or result.get("cnf_sha256")
        != "90935b84ebf8b8820c25386dc107fdb190116804f4b8a3e8305a8ceaea2cd0d2"
    ):
        raise RuntimeError("Hitting-set result does not match the audited record")
    return {
        "status": "UNKNOWN",
        "variables": 603,
        "clauses": 499914,
        "conflict_budget": 100000000,
        "scope": "one candidate-specific hitting-set neighbourhood; not unrestricted K43",
    }


def verify_structured_k43(archive: zipfile.ZipFile) -> dict:
    summary = json.loads(archive.read("summary.json"))
    cnf_hash = digest_member(archive, "three-block-k43.cnf")
    if (
        summary.get("solver_status") != "UNKNOWN"
        or summary.get("proof") is not None
        or summary.get("witness") is not None
        or summary.get("conflict_budget") != 1000000
        or cnf_hash != summary.get("cnf_sha256")
    ):
        raise RuntimeError("Structured K43 artifact does not match its audit record")
    return {
        "status": "UNKNOWN",
        "variables": summary["variables"],
        "clauses": summary["clauses"],
        "formula_sha256": cnf_hash,
        "scope": summary["scope"],
    }


def verify_structured_k44_three_block(archive: zipfile.ZipFile) -> dict:
    summary = json.loads(archive.read("summary.json"))
    cnf_hash = digest_member(archive, "three-block-k44.cnf")
    if (
        summary.get("solver_status") != "UNKNOWN"
        or summary.get("proof") is not None
        or summary.get("witness") is not None
        or summary.get("conflict_budget") != 1000000
        or cnf_hash != summary.get("cnf_sha256")
    ):
        raise RuntimeError("Three-block K44 artifact does not match its audit record")
    return {
        "status": "UNKNOWN",
        "variables": summary["variables"],
        "clauses": summary["clauses"],
        "formula_sha256": cnf_hash,
        "scope": summary["scope"],
    }


def verify_structured_k44(archive: zipfile.ZipFile) -> dict:
    summary = json.loads(archive.read("summary.json"))
    cnf_hash = digest_member(archive, "relaxed-two-block-k44.cnf")
    proof_hash = digest_member(archive, "relaxed-two-block-k44.drup")
    proof = summary.get("proof") or {}
    if (
        summary.get("solver_status") != "UNSAT"
        or proof.get("status") != "VERIFIED"
        or "s VERIFIED" not in proof.get("checker_stdout", "")
        or cnf_hash != summary.get("cnf_sha256")
        or proof_hash != proof.get("sha256")
    ):
        raise RuntimeError("Structured K44 DRAT proof failed archive validation")
    return {
        "status": "UNSAT",
        "proof_checker": "DRAT-trim",
        "proof_status": "VERIFIED",
        "variables": summary["variables"],
        "clauses": summary["clauses"],
        "formula_sha256": cnf_hash,
        "proof_sha256": proof_hash,
        "scope": summary["scope"],
    }



def verify_mckay_inventory(archive: zipfile.ZipFile) -> dict:
    manifest = json.loads(archive.read("mckay_656_manifest.json"))
    csv_hash = digest_member(archive, "mckay_656_inventory.csv")
    graph6_hash = digest_member(archive, "mckay_656_oriented.graph6")
    checks = manifest.get("verification", {})
    if (
        manifest.get("source_records") != 328
        or manifest.get("oriented_records") != 656
        or manifest.get("vertices_per_record") != 42
        or csv_hash != manifest.get("inventory_sha256")
        or graph6_hash != manifest.get("oriented_graph6_sha256")
        or any(value != "PASS for every source and complement record"
               for key, value in checks.items() if key != "complement_involution")
        or checks.get("complement_involution") != "PASS for every source record"
    ):
        raise RuntimeError("McKay 656-orientation inventory validation failed")
    return {
        "source_records": 328,
        "oriented_records_including_complements": 656,
        "inventory_sha256": csv_hash,
        "graph6_sha256": graph6_hash,
        "scope": "the supplied 328-record source corpus and its complements; completeness is not established",
    }


def verify_mckay_independent_audit(archive: zipfile.ZipFile) -> dict:
    audit = json.loads(archive.read("independent-audit.json"))
    results = audit.get("results", [])
    if (
        audit.get("records") != 328
        or audit.get("cnf_rebuild_exact_matches") != 328
        or audit.get("fresh_drat_trim_verified") != 328
        or audit.get("failures") != []
        or len(results) != 328
        or not all(
            item.get("drat_verified") is True
            and item.get("cnf_hash_match") is True
            and item.get("proof_hash_match") is True
            and item.get("core_hash_match") is True
            and item.get("manifest_status_unsat") is True
            for item in results
        )
    ):
        raise RuntimeError("Independent McKay audit did not verify all 328 records")
    return {
        "records": 328,
        "independent_cnf_rebuild_exact_matches": 328,
        "fresh_drat_trim_verified": 328,
        "failures": 0,
        "implementation": audit.get("independent_implementation"),
        "scope": audit.get("scope"),
    }


def verify_mckay_switch_discovery(archive: zipfile.ZipFile) -> dict:
    manifest = json.loads(archive.read("discovery.manifest.json"))
    if (
        manifest.get("candidate_attempts") != 13776
        or manifest.get("known_catalog_representatives") != 328
        or manifest.get("valid_candidates") != 0
        or manifest.get("new_representatives") != 0
        or manifest.get("rejected_by_exact_k5_verifier") != 13776
        or digest_member(archive, "valid_switch_candidates.graph6")
        != manifest.get("valid_candidates_sha256")
        or digest_member(archive, "new_representatives.graph6")
        != manifest.get("new_representatives_sha256")
    ):
        raise RuntimeError("McKay switch-discovery manifest validation failed")
    return {
        "candidate_attempts": 13776,
        "valid_candidates": 0,
        "new_representatives": 0,
        "interpretation": manifest.get("interpretation"),
        "scope": "single-vertex cut-switch family only; no catalogue-completeness conclusion",
    }


def verify_exoo_lp_anneal(archive: zipfile.ZipFile) -> dict:
    summary = json.loads(archive.read("summary.json"))
    seeds = summary.get("seed_results", [])
    if (
        summary.get("vertices") != 43
        or summary.get("seed_family_size") != 3
        or len(seeds) != 3
        or summary.get("verified_k43_witness_found") is not False
        or any(
            item.get("lp", {}).get("status") != "LP_FEASIBLE"
            or item.get("lp", {}).get("verified_witness_found") is not False
            or item.get("annealing", {}).get("witness_verified") is not False
            or item.get("annealing", {}).get("best_energy", 0) <= 0
            for item in seeds
        )
    ):
        raise RuntimeError("Exoo LP/annealing evidence does not match the audited outcomes")
    return {
        "seed_families": [item["seed_family"] for item in seeds],
        "iterations_per_seed": summary.get("iterations_per_seed"),
        "annealing_best_energy": [item["annealing"]["best_energy"] for item in seeds],
        "lp_feasible_no_integral_witness": True,
        "verified_k43_witness_found": False,
        "scope": "three Exoo-derived starting graphs and the recorded LP/annealing budgets only",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--token", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    validators = {
        "mckay_328": verify_mckay_328,
        "multicandidate": verify_multicandidate,
        "hitting_set": verify_hitting_set,
        "structured_k43": verify_structured_k43,
        "structured_k44_three_block": verify_structured_k44_three_block,
        "structured_k44": verify_structured_k44,
        "exoo_lp_anneal": verify_exoo_lp_anneal,
        "mckay_switch": verify_mckay_switch_discovery,
        "mckay_inventory": verify_mckay_inventory,
        "mckay_independent_audit": verify_mckay_independent_audit,
    }
    index = {"repository": args.repo, "archive_schema": "rre.pr96.evidence.v1", "artifacts": []}
    for item in ARTIFACTS:
        destination = args.output_dir / item["name"]
        metadata = download(args.repo, args.token, item, destination)
        with zipfile.ZipFile(destination) as archive:
            verification = validators[item["kind"]](archive)
        index["artifacts"].append(
            {
                "name": item["name"],
                "artifact_id": item["id"],
                "workflow_run_id": item["run_id"],
                "zip_size_bytes": destination.stat().st_size,
                "sha256": item["sha256"],
                "expires_at": metadata.get("expires_at"),
                "verification": verification,
            }
        )

    index_path = args.output_dir / "evidence-index.json"
    index_path.write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
    notes_path = args.output_dir / "release-notes.md"
    notes_path.write_text(
        "# RRE PR #96 evidence snapshot\n\n"
        "This release preserves ten raw, SHA-256-checked research artifacts. "
        "Six candidate-specific K43 neighbourhoods have DRAT-trim-verified UNSAT proofs; "
        "these exclude only their encoded neighbourhoods. The high-budget K43 hitting-set "
        "repair and the three-block K43 SAT model are UNKNOWN. The relaxed two-block K44 "
        "model is UNSAT with an independently DRAT-trim-verified proof, but only for that "
        "restricted family. The independent McKay audit freshly rebuilt and checked all 328 supplied fixed-core formulas; the oriented inventory contains those 328 records and their 328 complements, without claiming catalogue completeness. The single-vertex switch campaign produced no valid new representative. The Exoo LP/annealing comparison found no K43 witness. No K43 witness or unrestricted Ramsey proof is claimed.\n",
        encoding="utf-8",
    )
    checks = []
    for path in sorted(args.output_dir.iterdir()):
        if path.is_file() and path.name not in {"SHA256SUMS"}:
            checks.append(f"{digest_file(path)}  {path.name}")
    (args.output_dir / "SHA256SUMS").write_text("\n".join(checks) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
