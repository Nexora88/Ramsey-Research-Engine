# K24 graph6 / nauty diagnostic audit — 2026-12-13

## Executive conclusion

The previously reported `264` versus `276` mismatch is **not a demonstrated discrepancy in the Angeltveit–McKay paper**. It is an RRE graph6 decoder error: a record whose header identified an order-24 graph did not contain the complete graph6 adjacency payload.

For an order-24 simple graph,

`binom(24, 2) = 276`

adjacency bits are required. Standard graph6 stores six payload bits per character, so 276 bits require 46 payload characters, plus the one-byte order header: 47 bytes excluding the newline. The historical diagnostic was:

`ValueError: truncated graph6 payload: need 276 bits, got 264`

That corresponds to 44 payload characters and is short by two graph6 payload characters (12 bits). The old exception did not preserve the original offending record bytes.

## What the paper actually reports

The source is Vigleik Angeltveit and Brendan D. McKay, “R(5,5) ≤ 46”, *Journal of Graph Theory* 112(3), 198–208 (2026), DOI: [10.1002/jgt.70029](https://doi.org/10.1002/jgt.70029), first published 20 March 2026.

Appendix A, Table 1 reports for `R(4,5,24)`:

- minimum edge count: 116;
- maximum edge count: 132;
- `N(116)=9`, `N(117)=90`, `N(131)=3`, `N(132)=2`;
- total `|R(4,5,24)| = 352,366`.

Section 3.1 separately gives the high-edge strata:
`e=132: 2`, `e=131: 3`, `e=130: 32`, `e=129: 147`, `e=128: 843`, `e=127: 3,401`.

The Ramsey Graph Repository's imported-dataset page also lists `r45_24.g6` with 352,366 graphs. This is corroboration of the published catalogue count, not an independent full recount performed by RRE.

## Evidence recovered from the original RRE investigation

PR [#79](https://github.com/Nexora88/Ramsey-Research-Engine/pull/79) records that the failed `labelg` output line was 45 bytes total for an order-24 header. It also records that the original code discarded the exact bytes when raising the exception. The PR adds contextual diagnostics and a synthetic deliberately truncated order-24 record test. That test verifies error reporting only; it does not reproduce the original producer-side fault.

The original command line, actual input graph bytes/hash, raw offending output bytes, exact nauty build identity, and a minimal reproducer were not preserved in the historical run. Therefore the root cause remains unknown. Possible categories to test include input framing, subprocess stdout handling, record splitting, unexpected output mode, or a producer/tool defect; none is asserted as the cause.

## New regression coverage in this branch

1. Preserve the failing `labelg` record's index, input index, colour orientation, expected order, byte length, Python representation, and hexadecimal bytes in the raised diagnostic.
2. Keep a synthetic truncated-output test, explicitly labelled as a diagnostic test rather than a reproduction of the historical failure.
3. Add a real-nauty order-24 integration test (required in Ubuntu CI) for empty, complete, cycle, and deterministic 132-edge circulant graphs. Check that the RRE encoder produces 47-byte records and that canonicalized output decodes as order 24.
4. Record the installed nauty package version and resolved `labelg` binary SHA-256 in CI logs so a future failing record can be tied to an exact tool build.

These tests establish basic order-24 graph6 compatibility with the CI nauty build. They do not prove that the missing historical record has been fixed, because the historical input graph and bytes are unavailable.

## Acceptance gate to close the original anomaly

- Re-run the exact historical input once recovered, or reconstruct it from the original candidate manifest/hash.
- Preserve the exact command, nauty package/source revision, binary SHA-256, input graph6 bytes/hash, stdout/stderr, and the offending line in raw and hex form.
- Independently decode the input and output with a second graph6 implementation.
- Verify the canonical output is isomorphic to the input with an independent edge-by-edge mapping check.
- If the real `labelg` output is complete and only the old parser fails, fix the RRE framing/parser. If `labelg` itself emits a short line for a valid complete input, produce a minimal upstream reproducer before attributing a defect to nauty.
- Do not call this a paper error unless an independent recount of the paper's actual graph family contradicts the stated counts.

## Status

- Paper table transcription: cross-checked against the official article.
- Published total count: 352,366, also listed by the Ramsey Graph Repository.
- Historical graph6 anomaly: confirmed as a decoder diagnostic, root cause not yet established.
- Historical raw record: not preserved.
- Real order-24 nauty regression test: added in this branch; CI result pending.
- Paper discrepancy: **not established**.
