"""Reduced SAT encoding for extending a fixed two-colour Ramsey core by one vertex."""
from __future__ import annotations
import hashlib
import itertools
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO
from .graph import Graph
from .graph6 import decode_graph6_catalog
from .verify import verify_graph

CATALOG_PATH = Path("data/mckay_r55_42some.graph6")
PROVENANCE_PATH = Path("data/mckay_r55_42some.yml")
EXPECTED_CATALOG_RECORDS = 328
CORE_ORDER = 42

@dataclass(frozen=True, slots=True)
class ExtensionCNF:
    """CNF whose only variables are the new vertex's edges to a fixed core."""
    core_sha256: str
    variables: tuple[tuple[int, int], ...]
    clauses: tuple[tuple[int, ...], ...]
    red_k4_count: int
    blue_k4_count: int
    @property
    def variable_count(self) -> int:
        return len(self.variables)
    @property
    def clause_count(self) -> int:
        return len(self.clauses)

def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def _provenance_value(document: str, key: str) -> str | None:
    prefix = key + ":"
    for line in document.splitlines():
        if line.startswith(prefix):
            return line[len(prefix):].strip()
    return None

def load_mckay_cores(catalog_path: str | Path = CATALOG_PATH,
                     provenance_path: str | Path = PROVENANCE_PATH) -> tuple[Graph, ...]:
    """Load and validate the supplied 328 records; this is not a completeness claim."""
    catalog_file, provenance_file = Path(catalog_path), Path(provenance_path)
    raw = catalog_file.read_bytes()
    provenance = provenance_file.read_text(encoding="utf-8")
    records = decode_graph6_catalog(raw)
    actual_hash = _sha256(catalog_file)
    if _provenance_value(provenance, "sha256") != actual_hash:
        raise ValueError("McKay catalog hash does not match its provenance manifest")
    if _provenance_value(provenance, "records") != str(len(records)):
        raise ValueError("McKay catalog record count does not match its provenance manifest")
    if _provenance_value(provenance, "vertices_per_record") != str(CORE_ORDER):
        raise ValueError("McKay catalog provenance has an unexpected vertex count")
    if len(records) != EXPECTED_CATALOG_RECORDS:
        raise ValueError(f"expected {EXPECTED_CATALOG_RECORDS} supplied records, found {len(records)}")
    for index, graph in enumerate(records, start=1):
        if graph.n != CORE_ORDER:
            raise ValueError(f"catalog record {index} has {graph.n} vertices, expected {CORE_ORDER}")
        if not verify_graph(graph)["valid"]:
            raise ValueError(f"catalog record {index} is not a valid K5-avoiding colouring")
    return tuple(records)

def build_extension_cnf(core: Graph) -> ExtensionCNF:
    """Encode extension of a fixed valid core using only one variable per new edge."""
    if core.n < 4:
        raise ValueError("core must contain at least four vertices")
    if not verify_graph(core)["valid"]:
        raise ValueError("core is not a valid K5-avoiding two-colouring")
    new_vertex = core.n
    variables = tuple((vertex, new_vertex) for vertex in range(core.n))
    clauses: list[tuple[int, ...]] = []
    red_k4_count = blue_k4_count = 0
    for vertices in itertools.combinations(range(core.n), 4):
        red_edges = sum(bool(core.adjacency[u] & (1 << v))
                        for u, v in itertools.combinations(vertices, 2))
        literals = tuple(vertex + 1 for vertex in vertices)
        if red_edges == 6:
            clauses.append(tuple(-literal for literal in literals))
            red_k4_count += 1
        elif red_edges == 0:
            clauses.append(literals)
            blue_k4_count += 1
    return ExtensionCNF(core.digest(), variables, tuple(clauses),
                        red_k4_count, blue_k4_count)

def write_extension_dimacs(formula: ExtensionCNF, stream: TextIO) -> None:
    """Write deterministic DIMACS with explicit core and variable provenance."""
    stream.write("c RRE fixed-core one-vertex extension; true=edge red; false=edge blue\n")
    stream.write(f"c core_sha256 {formula.core_sha256}\n")
    stream.write(f"c red_core_K4 {formula.red_k4_count}\n")
    stream.write(f"c blue_core_K4 {formula.blue_k4_count}\n")
    stream.writelines(
        f"c var {index} extension_edge {u} {v}\n"
        for index, (u, v) in enumerate(formula.variables, start=1)
    )
    stream.write(f"p cnf {formula.variable_count} {formula.clause_count}\n")
    stream.writelines(" ".join(map(str, clause)) + " 0\n" for clause in formula.clauses)


def run_extension_campaign(
    output_dir: str | Path,
    *,
    limit: int = EXPECTED_CATALOG_RECORDS,
    resume: bool = True,
    drat_trim_checker: str | Path | None = None,
    proof_timeout_seconds: float = 600.0,
) -> dict[str, object]:
    """Run resumable Glucose4 fixed-core extension jobs with proof/model checks."""
    import json
    import os
    import time
    from importlib.metadata import version

    import psutil
    from pysat.solvers import Glucose4

    if not 1 <= limit <= EXPECTED_CATALOG_RECORDS:
        raise ValueError("limit must be between 1 and 328")
    if version("python-sat") != "1.8.dev24":
        raise RuntimeError("python-sat version mismatch; expected 1.8.dev24")
    if proof_timeout_seconds <= 0:
        raise ValueError("proof_timeout_seconds must be positive")

    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    checkpoint_path = root / "checkpoint.json"
    checkpoint: dict[str, object] = {"schema": "rre.mckay-extension-checkpoint/v1", "cores": {}}
    if resume and checkpoint_path.exists():
        checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        if checkpoint.get("schema") != "rre.mckay-extension-checkpoint/v1":
            raise ValueError("unsupported checkpoint schema")
    core_records = load_mckay_cores()
    completed = checkpoint["cores"]
    assert isinstance(completed, dict)
    process = psutil.Process(os.getpid())

    for index, core in enumerate(core_records[:limit], start=1):
        key = f"{index:03d}-{core.digest()}"
        previous = completed.get(key)
        if isinstance(previous, dict) and previous.get("terminal"):
            continue
        work = root / key
        work.mkdir(parents=True, exist_ok=True)
        formula = build_extension_cnf(core)
        cnf_path = work / "extension.cnf"
        proof_path = work / "extension.drup"
        model_path = work / "extension.model.json"
        manifest_path = work / "manifest.json"
        with cnf_path.open("w", encoding="ascii", newline="\\n") as stream:
            write_extension_dimacs(formula, stream)
        proof_path.unlink(missing_ok=True)
        model_path.unlink(missing_ok=True)
        peak_rss = process.memory_info().rss
        started = time.perf_counter()
        with Glucose4(with_proof=True) as solver:
            solver.append_formula(list(formula.clauses))
            answer = solver.solve()
            model = solver.get_model() if answer is True else None
            proof_lines = solver.get_proof() if answer is False else None
        elapsed = time.perf_counter() - started
        peak_rss = max(peak_rss, process.memory_info().rss)
        status = "unknown" if answer is None else ("sat" if answer else "unsat")
        proof_verified = False
        external_proof: dict[str, object] | None = None

        if model is not None:
            assignment = {i: False for i in range(1, formula.variable_count + 1)}
            assignment.update({abs(lit): lit > 0 for lit in model
                               if abs(lit) <= formula.variable_count})
            cnf_valid = all(
                any(assignment[abs(lit)] == (lit > 0) for lit in clause)
                for clause in formula.clauses
            )
            if not cnf_valid:
                raise RuntimeError(f"core {index}: SAT model fails reduced-CNF verification")
            red_edges = list(core.edges())
            red_edges.extend((i, core.n) for i in range(core.n) if assignment[i + 1])
            extended = Graph.from_edges(core.n + 1, red_edges)
            graph_result = verify_graph(extended)
            if not graph_result["valid"]:
                raise RuntimeError(f"core {index}: SAT extension fails independent RRE verification")
            model_path.write_text(json.dumps({
                "core_sha256": core.digest(), "graph_sha256": extended.digest(),
                "vertices": extended.n, "red_edges": list(extended.edges()),
                "verification": graph_result,
            }, indent=2, sort_keys=True) + "\\n", encoding="utf-8")
        elif answer is False and proof_lines:
            proof_path.write_text("\\n".join(proof_lines) + "\\n", encoding="ascii")
            internal_ok, internal_message = verify_drup(
                formula.clauses, proof_lines, variable_count=formula.variable_count
            )
            if internal_ok and drat_trim_checker:
                external_proof = verify_with_drat_trim(
                    cnf_path, proof_path, drat_trim_checker,
                    timeout_seconds=proof_timeout_seconds,
                )
                proof_verified = bool(external_proof["verified"])
            else:
                external_proof = {"verified": False, "reason": (
                    "DRAT-trim checker not supplied" if internal_ok else internal_message
                )}

        record = {
            "core_index": index, "core_sha256": core.digest(), "status": status,
            "terminal": status == "sat" or (status == "unsat" and proof_verified),
            "variables": formula.variable_count, "clauses": formula.clause_count,
            "red_k4": formula.red_k4_count, "blue_k4": formula.blue_k4_count,
            "elapsed_seconds": elapsed, "peak_rss_bytes_sampled": peak_rss,
            "proof_verified": proof_verified if status == "unsat" else None,
            "external_drat_trim": external_proof,
            "formula_sha256": _sha256(cnf_path),
        }
        manifest_path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\\n",
                                 encoding="utf-8")
        completed[key] = record
        temporary = checkpoint_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(checkpoint, indent=2, sort_keys=True) + "\\n",
                              encoding="utf-8")
        temporary.replace(checkpoint_path)

    records = list(completed.values())
    return {
        "requested_limit": limit, "record_count": len(records),
        "sat_witnesses": sum(item.get("status") == "sat" for item in records),
        "certified_unsat": sum(item.get("status") == "unsat" and item.get("terminal")
                               for item in records),
        "inconclusive": sum(not item.get("terminal") for item in records),
        "checkpoint": str(checkpoint_path), "records": records,
        "scope_note": "Catalog-only results; not a complete classification of all 42-vertex cores.",
    }
