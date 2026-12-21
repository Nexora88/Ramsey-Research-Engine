# Ramsey Research Engine (RRE)

**An open-source computational research platform for Ramsey theory and reproducible graph experimentation.**

RRE provides graph validation, structured search, SAT/SMT integrations, optional C++20 acceleration, proof-certificate checking, and content-addressed experiment records. Its current research focus is the classical two-colour Ramsey number R(5,5).

**Researcher and software author:** Ahmet Eymen Bakraç  
**ORCID:** https://orcid.org/0009-0009-9921-7990  
**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**License:** MIT  
**Research status:** Open research; no claim that R(5,5) has been solved.

## Scientific status

The established interval used by this project is:

\[
43 \leq R(5,5) \leq 46.
\]

The lower bound is due to Exoo's 42-vertex construction; the upper bound of 46 is due to Angeltveit and McKay. RRE has not produced a verified 43-vertex colouring without a monochromatic K5. A SAT model must be reconstructed and independently graph-checked. An UNSAT result is accepted only with an independently checked proof and a precisely stated formula scope. UNKNOWN, timeout, and budget exhaustion are inconclusive.

## Research and documentation

| Resource | Description |
|---|---|
| [Academic research profile](docs/ACADEMIC_RESEARCH_PROFILE.md) | Research question, scope, and authorship |
| [Working manuscript](paper/RRE_COMPUTATIONAL_FRAMEWORK.md) | Software and methods paper draft; not peer reviewed |
| [Research integrity policy](docs/RESEARCH_INTEGRITY.md) | Evidence, proof, attribution, and AI transparency standards |
| [Bibliography](REFERENCES.bib) | BibTeX records for primary literature |
| [Citation metadata](CITATION.cff) | Machine-readable software citation |
| [Architecture](docs/ARCHITECTURE.md) | Software components and design |
| [Mathematical background](docs/MATHEMATICAL_BACKGROUND.md) | Ramsey definitions and encodings |
| [Experiment protocol](docs/EXPERIMENT_PROTOCOL.md) | Reproducibility requirements |
| [Proof standard](docs/PROOF_STANDARD.md) | SAT/UNSAT acceptance rules |
| [Evidence archive index](docs/EVIDENCE_ARCHIVE_INDEX.md) | Artifact IDs, hashes, and retention |
| [Experiment ledger](EXPERIMENT_LEDGER.md) | Recorded experiment history |
| [Proof status](PROOF_STATUS.md) | Current proof and verification status |
| [Related work and gaps](RELATED_WORK_AND_GAPS.md) | Literature context and unresolved questions |

## Capabilities

- Exact red/blue monochromatic K5 verification using a graph and its complement.
- Strict graph6 decoding and JSON graph certificates.
- Deterministic backtracking search with symmetry breaking.
- Parallel search with integrity-checked checkpoint/resume.
- SAT and SMT experiment interfaces, including Glucose4, Z3, and cvc5 integrations.
- Optional C++20 native search and Python/native parity tests.
- External DRAT proof checking and proof-oriented experiment records.
- SHA-256 manifests for inputs, formulas, proofs, and outputs.

## Requirements

- Python 3.11+
- CMake 3.18+
- C++20 compiler (optional native module)
- pip

## Installation

```bash
python -m pip install -e ".[dev]"
```

For solver and research extras:

```bash
python -m pip install -e ".[dev,solvers,research]"
```

## Example commands

```bash
rre generate-random --vertices 20 --seed 42 --output sample.json
rre inspect sample.json --json
rre verify sample.json --json
rre verify-catalog data/mckay_r55_42some.graph6 --json
rre search --vertices 20 --node-limit 100000 --output candidate.json --json
rre parallel-search --vertices 20 --workers 4 --prefix-depth 2 --checkpoint rre-checkpoint.json --json
rre benchmark --json
```

A budget stop is inconclusive, never an UNSAT result. See [Search Engine](docs/SEARCH_ENGINE.md) and [Parallel Search](docs/PARALLEL_SEARCH.md).

## Research integrity

Every external dataset and published construction is attributed. Solver output is not treated as a theorem. SAT witnesses require full graph reconstruction and K5 validation in both colours. UNSAT claims require the exact formula, proof object, and independent checker result. A proof applies only to the formula and assumptions actually checked.

The 328-core McKay extension campaign excludes one-vertex extensions of the supplied 328 representatives only; the source collection is not claimed to be complete. The order-43 multi-engine campaign documented in the evidence archive was inconclusive. These results do not change the established interval.

## Contributing

Contributions should include tests, provenance, exact reproduction commands, and a statement of mathematical scope. See [CONTRIBUTING.md](CONTRIBUTING.md) and [Research Integrity](docs/RESEARCH_INTEGRITY.md).

## Citing and archiving RRE

The repository includes machine-readable [CITATION.cff](CITATION.cff) metadata with the software author's ORCID, a BibTeX bibliography, and [Zenodo deposition metadata](.zenodo.json). The Zenodo metadata is prepared for software archiving. Once this GitHub repository is enabled in Zenodo and a versioned GitHub Release is published, Zenodo can archive that release and mint a version-specific DOI. No DOI is claimed until Zenodo confirms the deposit. Cite the exact release and DOI when available; do not cite a moving branch as a reproducible software version.

## License

RRE source code is released under the MIT License. Third-party datasets, solvers, proof checkers, and external materials retain their own licenses and attribution requirements.
