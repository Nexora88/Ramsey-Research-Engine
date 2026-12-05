# Ramsey Research Engine (RRE)

A reproducible computational mathematics research platform for graph theory and Ramsey-number investigations.

**Current scope:** graph representation, exact monochromatic K5 verification, strict graph6 decoding, JSON graph certificates, published witness catalogs, CLI, and optional C++20 acceleration.

RRE does not claim to have determined the exact value of R(5,5).

## Requirements

- Python 3.11+
- CMake 3.18+
- A C++20 compiler (optional native module)
- pip

## Install

```bash
python -m pip install -e ".[dev]"
```

## CLI

```bash
rre generate-random --vertices 20 --seed 42 --output sample.json
rre inspect sample.json --json
rre verify sample.json --json
rre verify-catalog data/mckay_r55_42some.graph6 --json
rre benchmark --json
```

Exit code 2 from `rre verify` or `rre verify-catalog` means at least one monochromatic K5 was found.

## Development

```bash
python -m compileall -q rre tests
python -m pytest
ruff check .
```

See [Architecture](docs/ARCHITECTURE.md), [Mathematical Background](docs/MATHEMATICAL_BACKGROUND.md), [Experiment Protocol](docs/EXPERIMENT_PROTOCOL.md), [Proof Standard](docs/PROOF_STANDARD.md), [Exoo witness](docs/EXOO_42_WITNESS.md), and [McKay catalog](docs/MCKAY_42_CATALOG.md).

## Research integrity

Heuristic search failure is not proof. Every graph certificate is strictly
parsed and its verification metadata is recomputed. External data, transport
mirrors, RRE implementations, and RRE claims are kept distinct.
