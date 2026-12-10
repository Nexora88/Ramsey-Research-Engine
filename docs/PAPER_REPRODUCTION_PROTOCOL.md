# Independent reproduction protocol: Angeltveit--McKay (2026)

## Primary source

V. Angeltveit and B. D. McKay, “R(5,5) <= 46,” *Journal of Graph Theory*
112(3), 198--208 (2026), first published 20 March 2026.
DOI: [10.1002/jgt.70029](https://doi.org/10.1002/jgt.70029).

The paper states that the computational parts were independently implemented
by both authors and that the overall computation involved roughly 30 CPU-years
for one implementation and roughly 50 additional CPU-years for replication.
RRE must not describe a local partial implementation as a reproduction of the
paper's proof.

## First reproducible checkpoint: R(4,5,n) high-edge census

For a supplied graph G, RRE checks that G has no red K4 and no blue K5,
then canonicalizes under vertex relabelling (colour is fixed), and counts
canonical graphs by order and edge count. Run, for example:

```bash
python scripts/audit_paper_r45_census.py \
  --order 24 --input data/paper-r45/R45-24-high-edge.graph6 \
  --output artifacts/paper-r45-24-audit.json
```

The expected high-edge counts transcribed from Sections 3.1--3.4 are:

| n | Edge count : number of canonical graphs |
|---|---|
| 21 | 107: 31 |
| 22 | 114: 133; 113: 30,976 |
| 23 | 122: 2; 121: 119; 120: 7,800; 119: 332,778 |
| 24 | 132: 2; 131: 3; 130: 32; 129: 147; 128: 843; 127: 3,401 |

The audit deliberately requires the user-supplied graph6 catalogue. It does
not download or silently assume the paper's source data, and a count match
only validates the supplied files. Record the source URL, retrieval date,
file hashes, licence, and exact command in the experiment manifest.

## Next stages (not yet claimed reproduced)

1. Reconstruct the degree constraints from R(4,5)=25. For a hypothetical
   member of R(5,5,m), verify m-25 <= d(v) <= 24; in particular K43 gives
   18 <= d(v) <= 24 and K46 gives 21 <= d(v) <= 24.
2. Reproduce the excess identity and every coefficient in the paper's
   Sections 1 and 4 using independent integer arithmetic and small exhaustive
   checks before using it as a pruning rule.
3. Reconstruct the pointed-neighbourhood classes, overlap conventions,
   gluing cases, and the choice of extra vertices L1 from Sections 2 and 5.
   Verify coverage claims separately from solver correctness.
4. Reproduce the two authors' distinct LP/branching approaches separately.
   Compare exact input hashes, rational LP coefficients, objective values,
   branch order, output counts, and proof artifacts.
5. Classify every mismatch as source-data mismatch, transcription error,
   implementation defect, interpretation ambiguity, or independently
   reproducible discrepancy. Never label it a paper error without independent
   reproduction and authorial context.

## Evidence policy

A failed or incomplete audit is not evidence against the publication. A
successful graph6 count audit is a component check, not a reproduction of the
R(5,5) <= 46 theorem. Preserve raw files, SHA-256 manifests, software versions,
commands, stdout/stderr, and independent verification outputs.

RRE also implements and tests the direct degree interval
`max(0,n-25) <= d_R(v) <= min(n-1,24)` implied by R(4,5)=25:
K43 gives [18,24], and K46 gives [21,24]. This arithmetic check is a
necessary-condition reproduction, not by itself a reproduction of the paper's
LP or gluing computations.
