# Ramsey Research Engine (RRE)

**An open-source computational research platform for Ramsey theory and reproducible graph experimentation.**

RRE combines exact graph validation, structured candidate generation, SAT/SMT integrations, optional C++20 acceleration, proof-certificate checking, and content-addressed experiment records. Its current mathematical focus is the classical two-colour Ramsey number R(5,5).

**Researcher and software author:** Ahmet Eymen Bakraç  
**Affiliation:** Independent researcher  
**ORCID:** https://orcid.org/0009-0009-9921-7990  
**Repository:** https://github.com/Nexora88/Ramsey-Research-Engine  
**License:** MIT  
**Manuscript:** [Computational framework draft](paper/RRE_COMPUTATIONAL_FRAMEWORK.md)  
**Publication status:** Working manuscript; not peer reviewed; no DOI claimed.

## Scientific status

The established interval used by this project is

$$
43 \leq R(5,5) \leq 46.
$$

The lower bound is due to Exoo's 42-vertex construction; the upper bound of 46 is due to Angeltveit and McKay. RRE has **not** produced a verified 43-vertex colouring without a monochromatic K5, and it has **not** solved R(5,5).

A SAT model is accepted as a witness only after complete graph reconstruction and independent checking of both colour classes. An UNSAT result is accepted as a mathematical exclusion only when the exact formula and its proof certificate are independently checked. The conclusion is always limited to the assumptions and search space encoded. UNKNOWN, timeout, cancellation, and resource-budget exhaustion are inconclusive.

## Start here

| Area | Document |
|---|---|
| Latest verified research snapshot (28 Dec 2026) | [Research and evidence status](docs/RESEARCH_STATUS_2026-12-28.md) |
| Research question, authorship and scope | [Academic research profile](docs/ACADEMIC_RESEARCH_PROFILE.md) |
| Software and methods manuscript | [Working manuscript](paper/RRE_COMPUTATIONAL_FRAMEWORK.md) |
| JOSS-style software paper | [paper.md](paper/paper.md) |
| Publication gates and venue assessment | [Publication readiness](paper/PUBLICATION_READINESS.md) |
| Architecture | [Architecture](docs/ARCHITECTURE.md) |
| Mathematical formulation | [Mathematical background](docs/MATHEMATICAL_BACKGROUND.md) |
| Experiment protocol | [Experiment protocol](docs/EXPERIMENT_PROTOCOL.md) |
| Proof acceptance rules | [Proof standard](docs/PROOF_STANDARD.md) |
| Discovery candidate archive and SAT handoff | [Candidate archive](docs/CANDIDATE_ARCHIVE.md) |
| Research integrity and AI disclosure | [Research integrity](docs/RESEARCH_INTEGRITY.md) |
| Evidence archive inventory | [Evidence archive index](docs/EVIDENCE_ARCHIVE_INDEX.md) |
| Experiment history | [Experiment ledger](EXPERIMENT_LEDGER.md) |
| Proof and claim status | [Proof status](PROOF_STATUS.md) |
| Literature and open gaps | [Related work and gaps](RELATED_WORK_AND_GAPS.md) |
| Academic review request | [Collaboration brief](OUTREACH/ACADEMIC_COLLABORATION.md) |

## What the software provides

- Exact red/blue monochromatic K5 validation using a graph and its complement.
- Strict graph6 decoding and JSON graph certificates.
- Deterministic backtracking search, symmetry handling, and checkpoint/resume.
- SAT and SMT experiment interfaces, including Glucose 4, Z3, and cvc5 integrations.
- Fixed-core extension encodings with explicit assumptions and formula hashes.
- Optional C++20 native search and Python/native parity checks.
- External DRAT proof-checking integration for supported clausal proofs.
- SHA-256 manifests for inputs, formulas, proofs, outputs, and experiment archives.
- Content-addressed candidate graph6 archives with independent K5 revalidation and a read-only importer for inside-out SQLite frontiers.

## Evidence workflow

~~~mermaid
flowchart TD
    A[Published graph data / generated candidates] --> B[Graph parser and exact validator]
    B --> C[Python reference search / optional C++20 search]
    B --> D[Structured SAT / SMT encodings]
    C --> E{Recorded outcome}
    D --> E
    E -->|SAT| F[Reconstruct complete colouring]
    F --> G[Independent red and blue K5 checks]
    G --> H[Witness certificate and SHA-256]
    E -->|UNSAT| I[Exact formula and proof object]
    I --> J[Independent DRAT proof checker]
    J --> K[Formula-scoped exclusion]
    E -->|UNKNOWN / timeout / budget| L[Inconclusive experiment record]
    H --> M[Content-addressed evidence manifest]
    K --> M
    L --> M
~~~

The workflow deliberately keeps a candidate witness, a checked restricted UNSAT result, and an inconclusive run as three different evidence classes.

## Installation

Requirements: Python 3.11+, pip; CMake 3.18+ and a C++20 compiler are optional for the native module.

~~~bash
python -m pip install -e ".[dev]"
# Optional solver and research dependencies:
python -m pip install -e ".[dev,solvers,research]"
~~~

## Example commands

~~~bash
rre generate-random --vertices 20 --seed 42 --output sample.json
rre inspect sample.json --json
rre verify sample.json --json
rre verify-catalog data/mckay_r55_42some.graph6 --json
rre search --vertices 20 --node-limit 100000 --output candidate.json --json
rre parallel-search --vertices 20 --workers 4 --prefix-depth 2 --checkpoint rre-checkpoint.json --json
rre benchmark --json
~~~

A budget stop is not UNSAT. See [Search Engine](docs/SEARCH_ENGINE.md) and [Parallel Search](docs/PARALLEL_SEARCH.md).

## Selected computational evidence

- **328 fixed-core extensions:** the supplied 328 order-42 representatives were each encoded as a 42-variable one-vertex extension problem; the recorded campaign reports 328 UNSAT outcomes and 328 independently accepted DRAT-trim proofs. This excludes extensions of those supplied representatives only; catalogue completeness is not established.
- **Bounded Python/C++20 parity:** the recorded one-million-node benchmark reports exact parity across eight configurations and native throughput of approximately 86.25–115.09 million decision nodes per second in that environment. Every run exhausted its budget; no exhaustive K43–K46 search is implied.
- **Unrestricted order-43 multi-engine campaign:** Python DFS, C++20 DFS, Glucose 4, Z3, and cvc5 ended inconclusively; no witness or proof was produced.
- **PR #96 structured families:** six candidate-specific repair neighbourhoods have proof-checked UNSAT results; two were UNKNOWN and four were not attempted. Restricted two-block/three-block models also remain family-scoped. None excludes unrestricted K43 or K44.

See the [evidence archive index](docs/EVIDENCE_ARCHIVE_INDEX.md), [PR #96 evidence ledger](EVIDENCE_PR96_2026-12-22.md), and the [experiment ledger](EXPERIMENT_LEDGER.md) for exact artifact identifiers, hashes, and scopes.

## Research directions, not results

Near-circulant perturbations and two-block circulant constructions are candidate families for future study. A result in a restricted family applies only to that family unless a completeness theorem proves that every possible colouring is represented. In particular, an UNSAT result for the current two-block K44 encoding does not prove global K44 nonexistence.

## Reproducibility and research integrity

Every external dataset, construction, solver, canonicalizer, and proof checker must be attributed. Each archived experiment should preserve the source revision, input and formula hashes, parameters, seeds, platform, tool versions, raw outputs, and independent verification result.

The 328-core McKay collection is not claimed to be complete. Solver output is not a theorem. Workflow success is not mathematical proof. The Ge et al. Example 6.2 count discrepancy is a provisional example-level reproducibility observation pending independent external review, not an erratum or refutation.

## Citing and archiving RRE

The repository provides [CITATION.cff](CITATION.cff), [BibTeX references](REFERENCES.bib), and [Zenodo deposition metadata](.zenodo.json). See [Zenodo release setup](docs/ZENODO_RELEASE.md) for the one-time GitHub connection and versioned DOI workflow. The repository has not yet established a verified version-specific Zenodo DOI. A DOI must not be quoted until Zenodo confirms a deposit for an immutable, versioned GitHub Release.

Before publication, freeze the source commit, preserve raw inputs/formulas/proofs/logs/manifests, verify all checksums, publish the evidence package as a versioned release, deposit that release in Zenodo, and cite the DOI assigned to that exact version. Temporary GitHub Actions artifacts are not a permanent archive.

## Contributing

Contributions should include provenance, exact reproduction commands, independent validation where relevant, and a precise statement of mathematical scope. See [CONTRIBUTING.md](CONTRIBUTING.md) and [Research Integrity](docs/RESEARCH_INTEGRITY.md).

## License

RRE source code is released under the MIT License. Third-party datasets, solvers, proof checkers, and external materials retain their own licenses and attribution requirements.
