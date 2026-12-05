# Ramsey Research Engine (RRE)

A reproducible computational mathematics research platform for graph theory and Ramsey-number investigations.

**Current scope:** v0.1 graph representation, exact monochromatic K5 verification, JSON graph certificates, CLI, and optional C++20 acceleration.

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

The package can fall back to its pure-Python verifier if pybind11/C++ compilation is unavailable.

## CLI

```bash
rre generate-random --vertices 20 --seed 42 --output sample.json
rre inspect sample.json --json
rre verify sample.json --json
rre benchmark --json
```

Exit code 2 from `rre verify` means a monochromatic K5 was found.

## Development

```bash
python -m pytest
ruff check .
```

See [Architecture](docs/ARCHITECTURE.md), [Mathematical Background](docs/MATHEMATICAL_BACKGROUND.md), [Experiment Protocol](docs/EXPERIMENT_PROTOCOL.md), and [Proof Standard](docs/PROOF_STANDARD.md).

## Research integrity

Heuristic search failure is not proof. A graph certificate is always rechecked; stored verification metadata is never trusted as authority.
