# C++20 native DFS microbenchmark

**Workflow run:** [47567562119](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47567562119)  
**Source commit:** `d481d8b8c2a4d09f21a8ecf51b291918ebc49102`  
**Purpose:** bounded performance and Python/native parity test; not a completed Ramsey search.

## Method

The workflow ran the native C++20 bitboard DFS and Python reference implementation on orders 43, 44, 45 and 46. Each configuration processed exactly 1,000,000 decision nodes, with symmetry breaking both disabled and enabled. The recorded parity fields require matching status, decision count, pruning count and any witness.

## Results

| Order | Symmetry break | Native nodes/s | Speedup vs Python | Parity | Solver status |
|---:|---|---:|---:|---|---|
| 43 | Off | 86,102,512 | 100.44× | Exact | Budget exhausted |
| 43 | On | 86,279,126 | 101.39× | Exact | Budget exhausted |
| 44 | Off | 87,070,144 | 98.34× | Exact | Budget exhausted |
| 44 | On | 86,251,167 | 98.53× | Exact | Budget exhausted |
| 45 | Off | 115,088,797 | 91.94× | Exact | Budget exhausted |
| 45 | On | 113,613,860 | 90.00× | Exact | Budget exhausted |
| 46 | Off | 114,639,774 | 90.04× | Exact | Budget exhausted |
| 46 | On | 114,075,685 | 89.57× | Exact | Budget exhausted |

Across the eight bounded runs, native throughput ranged from approximately 86.25 million to 115.09 million decision nodes per second, with exact parity against the Python reference. Every run stopped at the configured one-million-node budget and produced no witness.

## Interpretation

This is a meaningful systems result: the C++20 backend reproduces the Python reference's bounded search behavior and substantially improves throughput in this benchmark environment.

It is **not** evidence that the engine exhaustively searched all K43–K46 colourings. A one-million-node budget exhaustion is inconclusive and does not imply UNSAT.

## Raw artifacts

| Artifact | ID | ZIP SHA-256 | Expiry |
|---|---:|---|---|
| Orders 43–44 | 15953240351 | `0fec14e1f3e19cd603ff027e60b14622d57da0918078aa6348d44f23f095514f` | 2027-01-04 |
| Orders 45–46 | 15952856440 | `7b23d0177fe2629b98fbb04dd86de3139700c874c26fe12f06a742664500355b` | 2027-01-04 |

Both archives were downloaded and their ZIP SHA-256 values matched the GitHub artifact digests. The JSON reports contain the per-order timing, throughput, speedup, exact-parity and budget status fields.

The Actions artifacts are temporary. Include both unchanged ZIPs in the versioned evidence release.
