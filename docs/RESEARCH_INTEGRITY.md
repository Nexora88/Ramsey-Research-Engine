# Research Integrity and Evidence Policy

## 1. Claim hierarchy

Every public statement must be classified as one of:

- **Published fact:** established in a cited primary source.
- **RRE implementation fact:** directly supported by code, tests, and a pinned commit.
- **RRE experiment result:** supported by raw outputs, manifests, and reproducible parameters.
- **Independently verified result:** additionally checked by a separate implementation or external proof checker.
- **Hypothesis or open question:** explicitly labelled as unproved.

A successful CI job is not a mathematical result.

## 2. SAT and graph witnesses

A SAT result is accepted as a Ramsey witness only after:
1. reconstructing all edge colours from the solver model;
2. checking that the graph has the expected order and exactly one colour per edge;
3. independently checking the red graph and its complement for monochromatic K5;
4. recording the graph6/edge-list representation and SHA-256;
5. archiving source commit, solver version, formula hash, parameters, and raw output.

## 3. UNSAT and proof certificates

A solver's UNSAT text alone is insufficient. Preserve the exact CNF/SMT formula and proof object, record tool versions and hashes, and run an independent checker. The theorem statement must not exceed the scope of the encoded assumptions. For a fixed-core extension formula, UNSAT excludes that fixed core's one-vertex extensions only.

## 4. Inconclusive outcomes

UNKNOWN, timeout, memory exhaustion, conflict/node budget exhaustion, missing proof, failed checker, and cancelled workflow are inconclusive. They must remain visible in the ledger and must not be described as UNSAT.

## 5. Provenance and attribution

For every external graph, dataset, paper, software package, solver, canonicalizer, and proof checker, record:
- original author or maintainer;
- canonical source URL and access date;
- version, commit, or dataset identifier;
- license and required notices;
- local file hash where applicable;
- modifications, transformations, and transport mirrors.

Published constructions are reference inputs unless a distinct new construction is proved and attributed.

## 6. Reproducible experiment records

Each experiment should record a unique identifier, source commit, input and formula hashes, command line, parameters, random seed, OS/architecture, tool versions, wall time, peak memory where available, exit status, solver status, proof-check result, output hashes, and artifact retention/permanent archive location.

## 7. Literature and citation policy

Cite primary papers and authoritative dataset pages. Verify title, author list, venue, year, pagination, DOI, and the exact version used. Surveys are useful discovery tools but should not replace primary citations for individual theorems. Distinguish preprint dates from journal publication dates.

## 8. Publication and corrections

Do not claim that RRE has solved R(5,5) unless a complete mathematical proof is independently checked. Report discrepancies in published examples neutrally, preserve exact constructions and counterexamples, and seek author or independent-researcher review before describing them as corrections or errata.

## 9. AI and third-party assistance

Disclose AI-assisted coding, editing, or analysis where relevant to the target venue's policies. AI output is not a source and does not constitute independent verification. Human authors remain responsible for the mathematical statements, code, citations, and submitted manuscript.
