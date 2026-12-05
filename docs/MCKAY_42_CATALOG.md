# McKay 42-vertex Ramsey(5,5) catalog

## Why this dataset is included

Brendan D. McKay's public combinatorial-data page lists `r55_42some.g6` as 328
known Ramsey(5,5,42) graph representatives. Their 328 complements give 656
known colourings. McKay's page explicitly cautions that additional 42-vertex
graphs may exist; this is a reference corpus, not a complete classification.

Primary source: <https://users.cecs.anu.edu.au/~bdm/data/ramsey.html>

Direct source file:
<https://users.cecs.anu.edu.au/~bdm/data/r55_42some.g6>

Attribution: Brendan D. McKay, *Combinatorial Data*. The data files on the
source page are released under CC BY 4.0; see the source page for terms.

## Transport and byte identity

The committed bytes were retrieved from the pinned transport mirror
`ErvinXie/ramsey55`, commit
`7fbbfbe09d50e350475c16252f61766418dffff3`, path
`data/reference/r55_42some.g6`. The mirror's source manifest identifies the
ANU direct URL and records the upstream SHA-256 below. The mirror is not the
mathematical authority. RRE records the transport route explicitly rather than
claiming a direct download from ANU.

- Records: 328
- Bytes: 47,888
- SHA-256: `067902e853d87b49bcef0d1d4c0e3bbadd238ee18bc65341b079a3ca4780eccb`

## RRE reproduction

Run:

```bash
rre verify-catalog data/mckay_r55_42some.graph6 --json
```

The command checks each graph for red K5 and blue K5. Since the complement
swaps the two colours, a valid record also establishes validity of its
complement. The test suite pins the byte count, SHA-256, record count, order,
and exact verifier outcome for all 328 records.

## What this does and does not establish

A successful run independently rechecks the supplied finite witnesses using
RRE's own graph6 decoder and exact bitset clique search. It does not establish
that the 328 records are the complete set of Ramsey(5,5,42) graphs, and it
does not determine R(5,5). The current known bounds remain
`43 <= R(5,5) <= 46`.
