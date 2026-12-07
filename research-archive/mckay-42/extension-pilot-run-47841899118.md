# McKay 42-to-43 extension pilot — run 47841899118

- Source commit: `0a153dac9861fa93fbb3b50dc078b382cfe46331`
- Workflow: [McKay 42-to-43 extension pilot](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47841899118)
- Artifact: `mckay-42-to-43-10-47841899118` (ID `16068983308`)
- Artifact size: 99,553 bytes
- Artifact SHA-256: `70e2ae8764bbcffd91e9bdef8a3ed93fa742959ebaa1a18a22c0e45dd3c3ef4c`
- Artifact expiry at capture: 2027-01-06T14:27:55Z

## Result

The artifact contains the first ten supplied catalogue records (indices 1–10), each with a fixed-core extension CNF, a DRUP proof and a per-core manifest.

- 10/10 extension instances returned UNSAT.
- 10/10 DRUP proofs were accepted by the pinned external DRAT-trim checker.
- 0 SAT extensions and 0 inconclusive instances in this ten-core pilot.
- DRAT-trim source commit: `effa1dcce85c878236f8313133dff1a2b766cd7c`.
- Checker executable SHA-256: `417f11148f3f62289f5932d33ea1fda1386f6af54e048e7db7934d4d155b94bd`.

Across these ten cases, the generated CNFs contain 2,304–2,313 clauses; the recorded red/blue K4 counts range from 1,122–1,162 and 1,143–1,186 respectively. The individual manifests preserve each core hash, CNF hash, DRUP hash, solver runtime, sampled peak RSS and full external checker result.

## Interpretation

This run is a successful ten-record reproducibility/pipeline pilot, not a new unrestricted K43 result. The separate earlier 328-record run is the source for the broader 328/328 fixed-core extension claim. Do not combine this ten-record pilot with that run as if they were 338 distinct source cores.

The complete proof payload is still in the Actions artifact; this report records its identity and digest but is not a permanent archive of all ten CNF/proof pairs.

## Independent rerun on the hardened PR head

The same ten-core extension pilot completed successfully again on commit `76d958a9de414fe745cf45f353a1740be42f327b`: [run 47846551880](https://github.com/Nexora88/Ramsey-Research-Engine/actions/runs/47846551880), run number 204. Its artifact `mckay-42-to-43-10-47846551880` (ID `16071327965`) has SHA-256 `9d450289dbb8435cea7d8506e72b26b322c4749206ba5d336f671787385296ef`, retained until 2027-01-06T14:52:46Z. The repeated run again records 10/10 UNSAT and 10/10 external DRAT-trim accepted proofs.
