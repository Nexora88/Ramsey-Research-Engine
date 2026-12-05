"""Optional cross-checking of DRUP/DRAT proofs with external DRAT-trim."""
from __future__ import annotations

import hashlib
import math
import platform
import re
import subprocess
import time
from pathlib import Path
from typing import Any

DRAT_TRIM_REPOSITORY = "https://github.com/marijnheule/drat-trim"
DRAT_TRIM_COMMIT = "effa1dcce85c878236f8313133dff1a2b766cd7c"


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_with_drat_trim(
    cnf_path: str | Path,
    proof_path: str | Path,
    checker_path: str | Path,
    *,
    timeout_seconds: float = 3600.0,
) -> dict[str, Any]:
    """Run pinned external DRAT-trim binary without a shell.

    A proof is accepted only when the checker exits successfully and emits
    its explicit s VERIFIED status line. Missing output, timeout, and every
    non-zero exit code are inconclusive/failed, never proof success.
    """
    cnf = Path(cnf_path)
    proof = Path(proof_path)
    checker = Path(checker_path)
    if not cnf.is_file() or not proof.is_file() or not checker.is_file():
        raise FileNotFoundError("CNF, proof, and DRAT-trim checker must all exist")
    if (
        type(timeout_seconds) not in (int, float)
        or not math.isfinite(timeout_seconds)
        or timeout_seconds <= 0
    ):
        raise ValueError("timeout_seconds must be positive")

    started = time.perf_counter()
    timed_out = False
    return_code: int | None = None
    stdout = ""
    stderr = ""
    try:
        completed = subprocess.run(
            [str(checker), str(cnf), str(proof)],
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
    verified_line = any(
        re.fullmatch(r"s\s+VERIFIED", line.strip())
        for line in stdout.replace("\r", "\n").splitlines()
    )
    verified = not timed_out and return_code == 0 and verified_line
    return {
        "schema": "rre.external-drat-check",
        "schema_version": 1,
        "status": "verified" if verified else ("timeout" if timed_out else "not_verified"),
        "verified": verified,
        "checker": "DRAT-trim",
        "checker_repository": DRAT_TRIM_REPOSITORY,
        "checker_commit": DRAT_TRIM_COMMIT,
        "checker_binary_sha256": _sha256(checker),
        "cnf_path": str(cnf),
        "cnf_sha256": _sha256(cnf),
        "proof_path": str(proof),
        "proof_sha256": _sha256(proof),
        "return_code": return_code,
        "timed_out": timed_out,
        "elapsed_seconds": elapsed,
        "platform": platform.platform(),
        "stdout": stdout,
        "stderr": stderr,
        "interpretation": (
            "External DRAT-trim accepted the supplied proof against the supplied CNF."
            if verified else
            "No independently accepted proof result was obtained; this is not a proof."
        ),
    }
