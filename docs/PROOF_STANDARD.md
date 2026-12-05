# Proof and Evidence Standard

RRE distinguishes:

1. **Candidate:** an object produced by a heuristic or search.
2. **Verified witness:** a graph independently checked to contain no red or blue K5.
3. **SAT result:** a solver's satisfiable/unsatisfiable response.
4. **Proof certificate:** a solver proof artifact accepted by an independent checker.
5. **Formal proof:** a theorem checked in a proof assistant with explicit definitions and assumptions.

An UNSAT result is not accepted as a mathematical proof unless the encoding,
solver version, proof artifact, and independent proof checker are documented.
A timeout, crash, or heuristic failure is never an UNSAT result.

## Provenance rules

Every external input must record its primary source, exact URL, author or
institution, publication or dataset identifier, license/attribution, transport
mirror (if any), pinned revision, byte length, and SHA-256. A mirror is a
transport source, not mathematical authority. Do not claim direct retrieval or
byte identity unless it has actually been checked.

RRE-owned decoders, graph representations, verifiers, tests, and certificate
checkers must be clearly separated from external data and published results.
Borrowed data and algorithms must never be described as RRE discoveries.
Any new mathematical claim requires a reproducible artifact, independent
verification, and an explicit statement of scope and limitations.

A finite witness can establish a lower bound. A finite catalog only supports
claims about its listed members unless completeness is independently proved.
