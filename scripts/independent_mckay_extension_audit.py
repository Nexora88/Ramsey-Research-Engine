"""Independent graph6 -> fixed-core extension CNF rebuild and fresh DRAT-trim audit.

This file intentionally imports no RRE modules. It uses a separate graph6 decoder,
K5 checker, graph digest implementation, and DIMACS serializer.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import re
import subprocess
import time
from pathlib import Path

EXPECTED_CATALOG_SHA256 = "067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb"
EXPECTED_RECORDS = 328
EXPECTED_VERTICES = 42


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def decode_graph6_record(line: bytes) -> tuple[int, ...]:
    line = line.rstrip(b"\r\n")
    line = line.removeprefix(b">>graph6<<")
    if not line or line[0] == 126 or any(c < 63 or c > 126 for c in line):
        raise ValueError("unsupported or malformed graph6 record")
    n = line[0] - 63
    if n != EXPECTED_VERTICES:
        raise ValueError(f"expected 42 vertices, got {n}")
    required = n * (n - 1) // 2
    payload = [c - 63 for c in line[1:]]
    bits = [(value >> shift) & 1 for value in payload for shift in (5, 4, 3, 2, 1, 0)]
    if len(bits) < required or len(bits) >= required + 6 or any(bits[required:]):
        raise ValueError("invalid graph6 payload length or padding")
    rows = [0] * n
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                rows[i] |= 1 << j
                rows[j] |= 1 << i
            k += 1
    return tuple(rows)


def graph_digest(rows: tuple[int, ...]) -> str:
    edges = [[i, j] for i in range(len(rows)) for j in range(i + 1, len(rows))
             if (rows[i] >> j) & 1]
    payload = json.dumps({"n": len(rows), "edges": edges},
                         separators=(",", ":"), sort_keys=True).encode("utf-8")
    return sha256(payload)


def assert_no_monochromatic_k5(rows: tuple[int, ...]) -> None:
    """Check both colours using bitset common-neighbour intersections."""
    n = len(rows)
    full = (1 << n) - 1
    greater = [full ^ ((1 << (i + 1)) - 1) for i in range(n)]

    for color in (0, 1):
        neighbours = tuple(
            row if color else (full ^ (1 << i) ^ row)
            for i, row in enumerate(rows)
        )
        for a in range(n):
            for b in range(a + 1, n):
                if not ((neighbours[a] >> b) & 1):
                    continue
                candidates_c = neighbours[a] & neighbours[b] & greater[b]
                while candidates_c:
                    bit_c = candidates_c & -candidates_c
                    candidates_c ^= bit_c
                    c = bit_c.bit_length() - 1
                    candidates_d = (neighbours[a] & neighbours[b] &
                                    neighbours[c] & greater[c])
                    while candidates_d:
                        bit_d = candidates_d & -candidates_d
                        candidates_d ^= bit_d
                        d = bit_d.bit_length() - 1
                        if (neighbours[a] & neighbours[b] & neighbours[c] &
                                neighbours[d] & greater[d]):
                            raise ValueError("catalog record contains a monochromatic K5")


def build_dimacs_independently(rows: tuple[int, ...]) -> bytes:
    n = len(rows)
    core_hash = graph_digest(rows)
    red_k4 = 0
    blue_k4 = 0
    clauses: list[tuple[int, ...]] = []
    for vertices in itertools.combinations(range(n), 4):
        red_edges = sum((rows[a] >> b) & 1 for a, b in itertools.combinations(vertices, 2))
        positive = tuple(v + 1 for v in vertices)
        if red_edges == 6:
            clauses.append(tuple(-lit for lit in positive))
            red_k4 += 1
        elif red_edges == 0:
            clauses.append(positive)
            blue_k4 += 1

    lines = [
        "c RRE fixed-core one-vertex extension; true=edge red; false=edge blue",
        f"c core_sha256 {core_hash}",
        f"c red_core_K4 {red_k4}",
        f"c blue_core_K4 {blue_k4}",
    ]
    lines.extend(f"c var {i} extension_edge {i - 1} {n}"
                 for i in range(1, n + 1))
    lines.append(f"p cnf {n} {len(clauses)}")
    lines.extend(" ".join(map(str, clause)) + " 0" for clause in clauses)
    return ("\n".join(lines) + "\n").encode("ascii")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--checker", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    started = time.perf_counter()
    catalog_bytes = args.catalog.read_bytes()
    catalog_hash = sha256(catalog_bytes)
    if catalog_hash != EXPECTED_CATALOG_SHA256:
        raise SystemExit(f"catalog hash mismatch: {catalog_hash}")
    records = catalog_bytes.splitlines()
    if records and records[0] == b">>graph6<<":
        records = records[1:]
    if len(records) != EXPECTED_RECORDS:
        raise SystemExit(f"expected 328 catalog rows, found {len(records)}")

    cnf_files = list(args.artifact_dir.rglob("extension.cnf"))
    proof_files = list(args.artifact_dir.rglob("extension.drup"))
    manifest_files = list(args.artifact_dir.rglob("manifest.json"))
    if not (len(cnf_files) == len(proof_files) == len(manifest_files) == EXPECTED_RECORDS):
        raise SystemExit("artifact must contain exactly 328 CNFs, DRUP proofs, and manifests")

    by_index: dict[int, Path] = {}
    for path in manifest_files:
        item = json.loads(path.read_text(encoding="utf-8"))
        index = item.get("core_index")
        if type(index) is not int or index in by_index:
            raise SystemExit("duplicate or malformed manifest core_index")
        by_index[index] = path.parent
    if set(by_index) != set(range(1, EXPECTED_RECORDS + 1)):
        raise SystemExit("manifest indices are not exactly 1..328")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    results = []
    failures = []
    for index, line in enumerate(records, start=1):
        rows = decode_graph6_record(line)
        assert_no_monochromatic_k5(rows)
        core_hash = graph_digest(rows)
        rebuilt = build_dimacs_independently(rows)
        directory = by_index[index]
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        cnf_path = directory / "extension.cnf"
        proof_path = directory / "extension.drup"
        existing = cnf_path.read_bytes()
        rebuilt_hash = sha256(rebuilt)
        existing_hash = sha256(existing)
        proof_hash = sha256(proof_path.read_bytes())
        checks = {
            "core_hash_match": manifest.get("core_sha256") == core_hash
                               and directory.name.endswith(core_hash),
            "cnf_hash_match": rebuilt_hash == existing_hash
                              and manifest.get("formula_sha256") == existing_hash,
            "proof_hash_match": manifest.get("external_drat_trim", {}).get("proof_sha256")
                                == proof_hash,
            "manifest_status_unsat": manifest.get("status") == "unsat"
                                     and manifest.get("terminal") is True,
        }
        if not all(checks.values()):
            failures.append({"core_index": index, "stage": "integrity", "checks": checks})
            results.append({"core_index": index, **checks, "drat_verified": False})
            continue

        checker_started = time.perf_counter()
        try:
            proc = subprocess.run([str(args.checker), str(cnf_path), str(proof_path)],
                                  capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=300, check=False)
            verified_line = any(re.fullmatch(r"s\s+VERIFIED", s.strip())
                                for s in proc.stdout.replace("\r", "\n").splitlines())
            verified = proc.returncode == 0 and verified_line
            detail = {"returncode": proc.returncode, "stdout": proc.stdout,
                      "stderr": proc.stderr, "elapsed_seconds": time.perf_counter()-checker_started}
        except subprocess.TimeoutExpired:
            verified = False
            detail = {"timeout": True, "elapsed_seconds": time.perf_counter()-checker_started}
        row = {"core_index": index, **checks, "drat_verified": verified,
               "core_sha256": core_hash, "cnf_sha256": existing_hash,
               "proof_sha256": proof_hash, "drat": detail}
        results.append(row)
        if not verified:
            failures.append({"core_index": index, "stage": "fresh_drat_trim", "detail": detail})

    report = {
        "schema": "rre.independent-mckay-328-audit/v1",
        "catalog_sha256": catalog_hash,
        "records": len(records),
        "independent_implementation": "standalone Python; no imports from rre",
        "cnf_rebuild_exact_matches": sum(r.get("cnf_hash_match") is True for r in results),
        "fresh_drat_trim_verified": sum(r.get("drat_verified") is True for r in results),
        "failures": failures,
        "elapsed_seconds": time.perf_counter() - started,
        "results": results,
        "scope": "328 supplied fixed labelled cores only; not a complete catalogue or unrestricted K43 result",
    }
    (args.output_dir / "independent-audit.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "results"}, indent=2, sort_keys=True))
    return 0 if not failures and len(results) == EXPECTED_RECORDS else 1


if __name__ == "__main__":
    raise SystemExit(main())
