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
