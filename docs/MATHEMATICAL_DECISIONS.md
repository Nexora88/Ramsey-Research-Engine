# Mathematical decision ledger

The research engine must explain what its experiments establish, including
when a run fails. A solver status is not itself a mathematical conclusion.

## Machine-readable report

Create a JSON input file with one record per solver/order result:

```json
{
  "results": [
    {
      "order": 43,
      "status": "sat",
      "certificate_verified": true,
      "certificate_sha256": "..."
    },
    {
      "order": 44,
      "status": "unsat",
      "proof_verified": true,
      "proof_sha256": "..."
    }
  ]
}
```

Run:

```sh
rre decision-report --results results.json --json
```

The report starts from the repository's established baseline
43 <= R(5,5) <= 46. It raises the lower bound only for a SAT graph whose
certificate has been independently verified, and lowers the upper bound only
for a complete UNSAT proof accepted by an independent checker. It preserves
run IDs and artifact hashes when supplied.

## Why 42 is excluded

A verified K42 two-colouring with no monochromatic K5 proves
R(5,5) >= 43. Therefore R(5,5) cannot be 42. Merely running a K42 solver,
or receiving SAT without checking the graph certificate, is not enough.

## What would prove 43 or 44

- A complete independently proof-checked UNSAT result for K43, combined with
  the established K42 witness, gives R(5,5) = 43.
- A verified K43 SAT witness proves R(5,5) >= 44.
- A complete independently proof-checked K44 UNSAT result proves
  R(5,5) <= 44. Together with that K43 witness, this gives R(5,5) = 44.
- A K44 SAT witness alone proves only R(5,5) >= 45; it does not prove 44.

UNKNOWN, timeout, crash, memory exhaustion, budget exhaustion, missing
certificate, or missing/failed proof verification is inconclusive and changes
neither bound. Contradictory verified evidence is treated as an integrity
incident, not silently reconciled.

## Catalog classification is a separate proof obligation

For every independently verified K43 witness, RRE must enumerate all 43
induced K42 subgraphs and compare each against the supplied 328 McKay records
and their colour complements. Every positive match must retain its checked
vertex bijection. A no-match result means only “not found in this supplied
catalog”; it does not establish a new isomorphism class or catalog
completeness.

A completeness proof requires a separate exhaustive classification: an
orderly/canonical augmentation of K5-avoiding two-colourings, a proved
canonical-parent rule, complete branch accounting, and independently
checkable certificates for every rejected branch or canonical representative.
The current 328-record source is explicitly a partial known-witness collection,
not a complete classification. Do not upgrade it to complete by counting
records or by eliminating their one-vertex extensions.
