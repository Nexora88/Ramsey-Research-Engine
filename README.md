# Ramsey Research Engine (RRE)

**A reproducible computational research platform for Ramsey theory, graph search, and independently checkable computational evidence.**

RRE is an open-source research codebase for finite graph experiments, currently focused on the classical two-colour Ramsey number $R(5,5)$. It combines exact graph validation, candidate generation, SAT/SMT integrations, optional C++20 acceleration, proof-checking workflows, and content-addressed experiment records.

| Project | Details |
|---|---|
| Researcher / software author | **Ahmet Eymen Bakraç** — independent researcher |
| ORCID | [0009-0009-9921-7990](https://orcid.org/0009-0009-9921-7990) |
| Source | [GitHub repository](https://github.com/Nexora88/Ramsey-Research-Engine) |
| License | [MIT](LICENSE) |
| Citation metadata | [CITATION.cff](CITATION.cff) |
| Archival metadata | [.zenodo.json](.zenodo.json) |
| Manuscript | [RRE computational framework](paper/RRE_COMPUTATIONAL_FRAMEWORK.md) |
| Current research snapshot | [Research and publication status — 29 Dec 2026](docs/RESEARCH_STATUS_2026-12-29.md) |
| Publication assessment | [Publication readiness](paper/PUBLICATION_READINESS.md) |

> **Scientific status.** The established interval used by this project is $43 \leq R(5,5) \leq 46$. RRE has not solved $R(5,5)$ and does not claim a new global bound. The unrestricted order-43 search recorded to date is inconclusive.

## Research integrity first

RRE deliberately distinguishes software execution from mathematical evidence:

- **SAT** is accepted as a graph witness only after complete model reconstruction and independent checks of both colour classes.
- **UNSAT** is accepted as a mathematical exclusion only when the exact encoded formula and its proof certificate are independently checked.
- **Restricted UNSAT** excludes only the explicitly encoded core, neighbourhood, or structural family.
- **UNKNOWN, timeout, cancellation, and budget exhaustion** are inconclusive, never successful exclusions.
- A green workflow is evidence that a workflow completed; it is not, by itself, a theorem.

Every published result must identify its source revision, inputs, formula and artifact hashes, solver/checker versions, parameters, raw outputs, and exact scope.

## Start here

| Goal | Resource |
|---|---|
| Understand the mathematical question and scope | [Mathematical background](docs/MATHEMATICAL_BACKGROUND.md) |
| Understand the software architecture | [Architecture](docs/ARCHITECTURE.md) |
| Reproduce experiments | [Experiment protocol](docs/EXPERIMENT_PROTOCOL.md) |
| Understand proof acceptance | [Proof standard](docs/PROOF_STANDARD.md) |
| Review the evidence inventory | [Evidence archive index](docs/EVIDENCE_ARCHIVE_INDEX.md) |
| Review experiment-by-experiment outcomes | [Experiment ledger](EXPERIMENT_LEDGER.md) |
| Review the current proof/claim boundary | [Proof status](PROOF_STATUS.md) |
| Review related work and open gaps | [Related work and gaps](RELATED_WORK_AND_GAPS.md) |
| Read the software paper | [JOSS-style manuscript](paper/paper.md) |
| Discuss collaboration or technical review | [Academic collaboration brief](OUTREACH/ACADEMIC_COLLABORATION.md) |

## Capabilities

- Exact red/blue monochromatic $K_5$ validation using a graph and its complement.
- Strict graph6 parsing and JSON graph certificates.
- Deterministic search, symmetry-aware operations, and checkpoint/resume.
- SAT/SMT experiment interfaces, including Glucose, Z3, and cvc5 integrations.
- Fixed-core extension encodings with explicit assumptions and formula hashes.
- Optional C++20 native search with Python/native parity checks.
- External DRAT proof-checking integration for supported proof formats.
- SHA-256 manifests and content-addressed experiment archives.
- Content-addressed candidate graph6 archives with independent K5 revalidation and a read-only importer for inside-out SQLite frontiers.

## Selected documented evidence

These are finite, explicitly scoped computational records—not a solution of the Ramsey problem.

1. **328 supplied order-42 representatives:** the archived fixed-core campaign records 328 UNSAT extension formulas and 328 DRAT-trim-accepted proofs. This excludes one-vertex extensions of those exact supplied representatives; it does not prove that the catalogue contains every order-42 colouring.
2. **Bounded Python/C++20 parity:** the recorded one-million-node benchmark reports exact parity across eight configurations. All runs exhausted their configured budgets; no exhaustive K43–K46 search is implied.
3. **Unrestricted order-43 multi-engine campaign:** Python DFS, C++20 DFS, Glucose 4, Z3, and cvc5 ended inconclusively. No verified witness or global UNSAT proof was produced.
4. **Candidate-specific K43 repair neighbourhoods:** six restricted neighbourhoods have proof-checked UNSAT outcomes, two are UNKNOWN, and four were not attempted. These local exclusions do not cover unrestricted K43.

For run IDs, artifact identifiers, checksums, and scope notes, use the [evidence archive index](docs/EVIDENCE_ARCHIVE_INDEX.md) and [experiment ledger](EXPERIMENT_LEDGER.md).

## Installation

Python 3.11+ is required. CMake 3.18+ and a C++20 compiler are optional for native components.

```bash
python -m pip install -e ".[dev]"
# Optional SAT/SMT and research dependencies:
python -m pip install -e ".[dev,solvers,research]"
```

## Quick start

```bash
rre generate-random --vertices 20 --seed 42 --output sample.json
rre inspect sample.json --json
rre verify sample.json --json
rre verify-catalog data/mckay_r55_42some.graph6 --json
rre benchmark --json
```

A budget stop is not UNSAT. See [Search Engine](docs/SEARCH_ENGINE.md) and [Parallel Search](docs/PARALLEL_SEARCH.md) for search semantics and checkpointing.

## Evidence lifecycle

```mermaid
flowchart TD
    A[Source data or generated candidate] --> B[Exact graph validation]
    B --> C[Search or SAT/SMT encoding]
    C --> D{Solver outcome}
    D -->|SAT| E[Reconstruct complete colouring]
    E --> F[Independent red and blue K5 checks]
    D -->|UNSAT| G[Preserve exact formula and proof]
    G --> H[Independent proof checker]
    D -->|UNKNOWN / timeout| I[Inconclusive record]
    F --> J[Manifest and SHA-256 archive]
    H --> J
    I --> J
```

## Publication and archival status

The software/methods manuscript is a working draft and has not been peer reviewed. The repository is enabled in Zenodo's GitHub integration, but a version-specific DOI must not be cited until a reviewed GitHub Release has been deposited and the DOI record has been checked. See [publication readiness](paper/PUBLICATION_READINESS.md) and the [Zenodo release guide](docs/ZENODO_RELEASE.md).

No release tag or DOI is asserted by this repository snapshot. Temporary GitHub Actions artifacts are not permanent archival records.

## Contributing

Contributions should include reproduction commands, provenance, independent validation where relevant, and a precise statement of mathematical scope. See [CONTRIBUTING.md](CONTRIBUTING.md) and [Research Integrity](docs/RESEARCH_INTEGRITY.md).

## License and attribution

RRE source code is distributed under the MIT License. Third-party datasets, solvers, proof checkers, and external materials retain their own licenses and attribution requirements. See [REFERENCES.bib](REFERENCES.bib) and the in-repository source notices.
