"""Reduced SAT encoding for extending a fixed two-colour Ramsey core by one vertex."""
from __future__ import annotations

import hashlib
import itertools
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO

from .external_proof import verify_with_drat_trim
from .graph import Graph
from .graph6 import decode_graph6_catalog
from .proof import verify_drup
from .structural import neighborhood_edge_interval
from .verify import verify_graph

CATALOG_PATH = Path("data/mckay_r55_42some.graph6")
PROVENANCE_PATH = Path("data/mckay_r55_42some.yml")
EXPECTED_CATALOG_RECORDS = 328
CORE_ORDER = 42
K43_MIN_DEGREE = 18
K43_MAX_DEGREE = 24


@dataclass(frozen=True, slots=True)
class ExtensionCNF:
    """CNF for a fixed core; edge variables come first, followed by auxiliaries."""
    core_sha256: str
    variables: tuple[tuple[int, int], ...]
    clauses: tuple[tuple[int, ...], ...]
    red_k4_count: int
    blue_k4_count: int
    auxiliary_variable_count: int = 0
    neighborhood_interval_constraints: int = 0

    @property
    def variable_count(self) -> int:
        return len(self.variables) + self.auxiliary_variable_count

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


def _append_guarded_cardinality(
    clauses: list[tuple[int, ...]],
    literals: list[int],
    lower: int,
    upper: int,
    guard: int,
    top_id: int,
) -> int:
    """Append guard => lower <= sum(literals) <= upper using sequential counters."""
    from pysat.card import CardEnc, EncType

    size = len(literals)
    if lower > size or upper < 0 or lower > upper:
        clauses.append((guard,))
        return top_id
    lower = max(0, lower)
    upper = min(size, upper)
    if lower > 0:
        encoded = CardEnc.atleast(
            lits=literals, bound=lower, top_id=top_id, encoding=EncType.seqcounter
        )
        clauses.extend((guard, *clause) for clause in encoded.clauses)
        top_id = max(top_id, encoded.nv)
    if upper < size:
        encoded = CardEnc.atmost(
            lits=literals, bound=upper, top_id=top_id, encoding=EncType.seqcounter
        )
        clauses.extend((guard, *clause) for clause in encoded.clauses)
        top_id = max(top_id, encoded.nv)
    return top_id


def _append_k43_neighborhood_constraints(
    core: Graph,
    clauses: list[tuple[int, ...]],
    first_auxiliary_id: int,
) -> tuple[int, int]:
    """Add degree and R(4,5,n) interval constraints for all 42 old vertices.

    Variable i is true exactly when the new vertex's edge to core vertex i-1
    is red. Each conditional neighbourhood interval is a linear cardinality
    constraint because the old core and each old neighbourhood are fixed.
    """
    top_id = first_auxiliary_id
    interval_count = 0
    for vertex in range(core.n):
        red_neighbors = [
            other for other in range(core.n)
            if other != vertex and core.adjacency[vertex] & (1 << other)
        ]
        blue_neighbors = [
            other for other in range(core.n)
            if other != vertex and not core.adjacency[vertex] & (1 << other)
        ]
        red_degree = len(red_neighbors)
        blue_degree = len(blue_neighbors)
        new_edge = vertex + 1

        # The completed K43 must have both colour-degrees in [18, 24].
        red_extension_allowed = (
            K43_MIN_DEGREE <= red_degree + 1 <= K43_MAX_DEGREE
            and K43_MIN_DEGREE <= blue_degree <= K43_MAX_DEGREE
        )
        blue_extension_allowed = (
            K43_MIN_DEGREE <= red_degree <= K43_MAX_DEGREE
            and K43_MIN_DEGREE <= blue_degree + 1 <= K43_MAX_DEGREE
        )
        if not red_extension_allowed:
            clauses.append((-new_edge,))
        if not blue_extension_allowed:
            clauses.append((new_edge,))

        # If v-new is red, N_R(v) gains the new vertex. Its red edge count
        # increases by the number of red new-vertex edges into old N_R(v).
        red_order = red_degree + 1
        red_interval = neighborhood_edge_interval(red_order)
        if red_extension_allowed and red_interval is not None:
            fixed_red_edges = sum(
                bool(core.adjacency[u] & (1 << w))
                for u, w in itertools.combinations(red_neighbors, 2)
            )
            minimum, maximum = red_interval
            top_id = _append_guarded_cardinality(
                clauses,
                [u + 1 for u in red_neighbors],
                minimum - fixed_red_edges,
                maximum - fixed_red_edges,
                -new_edge,
                top_id,
            )
            interval_count += 1

        # If v-new is blue, N_B(v) gains the new vertex. Count blue edges
        # into the old blue neighbourhood using negated extension literals.
        blue_order = blue_degree + 1
        blue_interval = neighborhood_edge_interval(blue_order)
        if blue_extension_allowed and blue_interval is not None:
            fixed_blue_edges = sum(
                not bool(core.adjacency[u] & (1 << w))
                for u, w in itertools.combinations(blue_neighbors, 2)
            )
            minimum, maximum = blue_interval
            top_id = _append_guarded_cardinality(
                clauses,
                [-(u + 1) for u in blue_neighbors],
                minimum - fixed_blue_edges,
                maximum - fixed_blue_edges,
                new_edge,
                top_id,
            )
            interval_count += 1
    return top_id, interval_count


def build_extension_cnf(
    core: Graph, *, neighborhood_bounds: bool = False
) -> ExtensionCNF:
    """Encode a fixed-core extension with optional R(4,5,n) local pruning.

    The local degree and edge-interval constraints are necessary for any valid
    K43 extension. They are encoded conditionally on each new edge colour.
    """
    if core.n < 4:
        raise ValueError("core must contain at least four vertices")
    if type(neighborhood_bounds) is not bool:
        raise TypeError("neighborhood_bounds must be a bool")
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

    top_id = len(variables)
    interval_count = 0
    if neighborhood_bounds and core.n == CORE_ORDER:
        top_id, interval_count = _append_k43_neighborhood_constraints(
            core, clauses, top_id
        )
    return ExtensionCNF(
        core.digest(), variables, tuple(clauses), red_k4_count, blue_k4_count,
        auxiliary_variable_count=top_id - len(variables),
        neighborhood_interval_constraints=interval_count,
    )


def write_extension_dimacs(formula: ExtensionCNF, stream: TextIO) -> None:
    """Write deterministic DIMACS with explicit core and variable provenance."""
    stream.write("c RRE fixed-core one-vertex extension; true=edge red; false=edge blue\n")
    stream.write(f"c core_sha256 {formula.core_sha256}\n")
    stream.write(f"c red_core_K4 {formula.red_k4_count}\n")
    stream.write(f"c blue_core_K4 {formula.blue_k4_count}\n")
    stream.write(f"c auxiliary_variables {formula.auxiliary_variable_count}\n")
    stream.write(f"c neighborhood_interval_constraints {formula.neighborhood_interval_constraints}\n")
    stream.write("c cardinality_encoding sequential_counter\n")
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
    neighborhood_bounds: bool = False,
) -> dict[str, object]:
    """Run resumable Glucose4 fixed-core extension jobs with proof/model checks."""
    import json
    import time
    from importlib.metadata import version

    from pysat.solvers import Glucose4

    from .solvers import _PeakRSS

    if not 1 <= limit <= EXPECTED_CATALOG_RECORDS:
        raise ValueError("limit must be between 1 and 328")
    if version("python-sat") != "1.8.dev24":
        raise RuntimeError("python-sat version mismatch; expected 1.8.dev24")
    if proof_timeout_seconds <= 0:
        raise ValueError("proof_timeout_seconds must be positive")

    root = Path(output_dir)
    root.mkdir(parents=True, exist_ok=True)
    checkpoint_path = root / (
        "checkpoint-r45-intervals.json" if neighborhood_bounds else "checkpoint-baseline.json"
    )
    checkpoint: dict[str, object] = {
        "schema": "rre.mckay-extension-checkpoint/v1",
        "cores": {},
        "neighborhood_bounds": neighborhood_bounds,
    }
    if resume and checkpoint_path.exists():
        checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
        if checkpoint.get("schema") != "rre.mckay-extension-checkpoint/v1":
            raise ValueError("unsupported checkpoint schema")
        if checkpoint.get("neighborhood_bounds", False) != neighborhood_bounds:
            raise ValueError("checkpoint neighbourhood-bound mode does not match requested mode")
    core_records = load_mckay_cores()
    completed = checkpoint["cores"]
    assert isinstance(completed, dict)

    for index, core in enumerate(core_records[:limit], start=1):
        key = f"{index:03d}-{core.digest()}"
        previous = completed.get(key)
        if isinstance(previous, dict) and previous.get("terminal"):
            continue
        work = root / key
        work.mkdir(parents=True, exist_ok=True)
        formula = build_extension_cnf(core, neighborhood_bounds=neighborhood_bounds)
        cnf_path = work / "extension.cnf"
        proof_path = work / "extension.drup"
        model_path = work / "extension.model.json"
        manifest_path = work / "manifest.json"
        with cnf_path.open("w", encoding="ascii", newline="\n") as stream:
            write_extension_dimacs(formula, stream)
        proof_path.unlink(missing_ok=True)
        model_path.unlink(missing_ok=True)
        started = time.perf_counter()
        with _PeakRSS() as memory, Glucose4(with_proof=True) as solver:
            solver.append_formula(list(formula.clauses))
            answer = solver.solve()
            model = solver.get_model() if answer is True else None
            proof_lines = solver.get_proof() if answer is False else None
        elapsed = time.perf_counter() - started
        peak_rss = memory.peak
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
            }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        elif answer is False and proof_lines:
            proof_path.write_text("\n".join(proof_lines) + "\n", encoding="ascii")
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
            "variables": formula.variable_count, "edge_variables": len(formula.variables),
            "auxiliary_variables": formula.auxiliary_variable_count,
            "clauses": formula.clause_count,
            "neighborhood_interval_constraints": formula.neighborhood_interval_constraints,
            "neighborhood_bounds": neighborhood_bounds,
            "red_k4": formula.red_k4_count, "blue_k4": formula.blue_k4_count,
            "elapsed_seconds": elapsed, "peak_rss_bytes_sampled": peak_rss,
            "proof_verified": proof_verified if status == "unsat" else None,
            "external_drat_trim": external_proof,
            "formula_sha256": _sha256(cnf_path),
        }
        manifest_path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n",
                                 encoding="utf-8")
        completed[key] = record
        temporary = checkpoint_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(checkpoint, indent=2, sort_keys=True) + "\n",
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
        "neighborhood_bounds": neighborhood_bounds,
        "scope_note": "Catalog-only results; not a complete classification of all 42-vertex cores.",
    }
