"""Independent Alethe proof checking with pinned Carcara."""
from __future__ import annotations

import hashlib
import math
import platform
import subprocess
import time
from pathlib import Path
from typing import Any

CARCARA_REPOSITORY = "https://github.com/ufmg-smite/carcara"
CARCARA_COMMIT = "e3f72308bd09236a260024fad08ed284a53ef950"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_with_carcara(
    smt2_path: str | Path,
    proof_path: str | Path,
    checker_path: str | Path,
    *,
    timeout_seconds: float = 3600.0,
) -> dict[str, Any]:
    """Check an Alethe proof against its exact SMT-LIB problem file."""
    smt2 = Path(smt2_path)
    proof = Path(proof_path)
    checker = Path(checker_path)
    if not smt2.is_file() or not proof.is_file() or not checker.is_file():
        raise FileNotFoundError("SMT-LIB input, Alethe proof, and Carcara binary must exist")
    if (
        type(timeout_seconds) not in (int, float)
        or not math.isfinite(timeout_seconds)
        or timeout_seconds <= 0
    ):
        raise ValueError("timeout_seconds must be a finite positive number")

    started = time.perf_counter()
    timed_out = False
    return_code: int | None = None
    stdout = ""
    stderr = ""
    try:
        completed = subprocess.run(
            [str(checker), "check", str(proof), str(smt2)],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=float(timeout_seconds),
        )
        return_code = completed.returncode
        stdout = completed.stdout or ""
        stderr = completed.stderr or ""
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        stdout = (
            exc.stdout.decode("utf-8", errors="replace")
            if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        )
        stderr = (
            exc.stderr.decode("utf-8", errors="replace")
            if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        )

    elapsed = time.perf_counter() - started
    verified = not timed_out and return_code == 0 and stdout.strip() == "valid"
    return {
        "schema": "rre.external-alethe-check",
        "schema_version": 1,
        "status": "verified" if verified else ("timeout" if timed_out else "not_verified"),
        "verified": verified,
        "checker": "Carcara",
        "checker_repository": CARCARA_REPOSITORY,
        "checker_commit": CARCARA_COMMIT,
        "checker_binary_sha256": _sha256(checker),
        "smt2_path": str(smt2),
        "smt2_sha256": _sha256(smt2),
        "proof_path": str(proof),
        "proof_sha256": _sha256(proof),
        "return_code": return_code,
        "timed_out": timed_out,
        "elapsed_seconds": elapsed,
        "platform": platform.platform(),
        "stdout": stdout,
        "stderr": stderr,
        "interpretation": (
            "Carcara accepted the Alethe proof against the exact SMT-LIB input."
            if verified else
            "No independently accepted Alethe proof result was obtained; this is not a proof."
        ),
    }
