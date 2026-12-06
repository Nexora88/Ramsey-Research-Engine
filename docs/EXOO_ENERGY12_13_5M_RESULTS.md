# Exoo K43 targeted-repair benchmark: 5 million conflict budget

**Workflow run:** [47636792581](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47636792581)  
**Source commit:** `b9ff0d0eaaa99988613b9d0ec11ade539bea4ea8`  
**Experiment:** Exoo K43 variation, critical-vertex repair neighbourhoods for energies 12 and 13  
**Interpretation:** completed benchmark workflow; no SAT witness and no certified UNSAT result.

## Experimental design

Each energy seed creates one fixed CNF shared by Glucose 4, CaDiCaL 1.9.5 and Kissat 4.0.4. Each solver is given a 5,000,000-conflict budget and a 3,600-second wall-clock limit. A SAT result is accepted only after RRE graph verification; an UNSAT result is accepted only after independent DRAT-trim verification.

| Seed | Critical vertices | Free edges | Fixed edges | Variables | Clauses | CNF SHA-256 |
|---|---:|---:|---:|---:|---:|---|
| Energy 12 | 19 | 627 | 276 | 903 | 1,925,472 | `15c711506935e685a1a520cde94e6f5028e435efc6f43009d6155e5d37cc8c9d` |
| Energy 13 | 18 | 603 | 300 | 903 | 1,925,496 | `50221171509c8917c691823f583f25cbbcd077e11a1240fdba841a66733cc1b7` |

All three solvers used the same CNF hash within each seed.

## Results

### Energy 12

| Solver | Result | Conflicts | Time | Propagations | Memory |
|---|---|---:|---:|---:|---:|
| Glucose 4 | UNKNOWN | 5,000,383 | 288.85 s | 64,070,883 | +123.0 MiB RSS |
| CaDiCaL 1.9.5 | UNKNOWN | 5,000,002 | 579.61 s | 106,292,658 | +267.0 MiB RSS |
| Kissat 4.0.4 | TIMEOUT | no final count recorded | 3,600.20 s | not reported | 196.9 MiB peak RSS |

Kissat's captured output tail records 3,790,323 conflicts at approximately 255.35 seconds. Its interrupted DRAT stream is 1,957,691,392 bytes and has SHA-256:

`b68a40f0e591341beaad89867a8f9faa90794013139ed2954274f8a19dc85e2d`

### Energy 13

| Solver | Result | Conflicts | Time | Propagations | Memory |
|---|---|---:|---:|---:|---:|
| Glucose 4 | UNKNOWN | 5,000,215 | 310.19 s | 66,777,878 | +121.0 MiB RSS |
| CaDiCaL 1.9.5 | UNKNOWN | 5,000,000 | 611.76 s | 115,151,145 | +257.7 MiB RSS |
| Kissat 4.0.4 | TIMEOUT | no final count recorded | 3,600.21 s | not reported | 194.5 MiB peak RSS |

Kissat's captured output tail records 3,719,138 conflicts at approximately 217.73 seconds. Its interrupted DRAT stream is 1,825,570,816 bytes and has SHA-256:

`9ce2584dabfb4d3e22e0154306e7b80d01ed81bb01ddc24370fa25bf8a1a309b`

## Proof and status interpretation

- Glucose 4 and CaDiCaL reached their conflict budgets and returned UNKNOWN.
- Kissat hit the one-hour wall-clock limit and was terminated with return code -9.
- The Kissat DRAT files are incomplete/interrupted outputs. They have hashes and are retained as experimental artifacts, but they are **not accepted UNSAT proofs** and no `s VERIFIED` result exists for them.
- No solver returned an accepted SAT witness.
- Therefore these runs establish no new lower or upper bound for R(5,5).

## What the benchmark does and does not show

The data establish that, on these two fixed repair CNFs and under this exact configuration, Glucose 4 and CaDiCaL reached the conflict budget while Kissat did not finish before the wall-clock limit. The Kissat command used `--no-binary` for text DRAT output, and the captured run contains a very large partial proof stream.

This is consistent with substantial proof-output I/O overhead, but it does **not isolate or prove that text DRAT output caused the timeout**. A controlled A/B experiment (binary versus text proof output, same Kissat build, CNF, limits, and storage environment) is required before making that causal claim.

Likewise, these UNSAT/UNKNOWN outcomes apply only to the constrained repair neighbourhoods encoded by the two CNFs. They do not exclude unrestricted K43 colourings.

## Raw artifact provenance and integrity

| Artifact | ID | ZIP SHA-256 | GitHub retention expiry |
|---|---:|---|---|
| Energy 12 | 15988495566 | `d9e6e8c63c6ab25f8504325d6c10b5f0a6d08085828e5ba1c262ffa33060774f` | 2027-03-06 |
| Energy 13 | 15987926885 | `7b502412ee17eef36202213cda8085a3741e1658c10f84a867e4650054dfc893` | 2027-03-06 |

I downloaded both ZIPs and recomputed every path listed in each `sha256-manifest.json`. All five payload hashes in each archive matched, including the CNF, checkpoint, report, violations list and partial Kissat DRAT stream. The ZIP SHA-256 values also matched the GitHub artifact digests.

The GitHub Actions artifacts are temporary. Promote the exact ZIPs to a versioned GitHub Release and Zenodo before their retention expiry; see [Evidence Archive Index](EVIDENCE_ARCHIVE_INDEX.md).

## Reproduction

Use the source commit above and inspect the corresponding workflow run. The archive includes:
- `campaign-report.json`
- `campaign.checkpoint.json`
- the seed-specific `targeted-k43.cnf`
- the complete monochromatic-K5 violation list
- the Kissat partial DRAT output
- `sha256-manifest.json`

Do not describe a completed workflow as a mathematical solution. The scientifically accurate result is a completed, hash-verified benchmark with inconclusive SAT decisions.
