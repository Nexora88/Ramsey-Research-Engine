# Independent audit note: Ge et al. (2022), Example 6.2

## Source statement

Ge, Jayasooriya, Qiu, Sun and Yuan, *Study of Exoo's Lower Bound for Ramsey number R(5,5)*, arXiv:2212.12630 (2022), Section 6, Examples 6.1–6.2.

The paper defines Cyclic(43) by the red edge-length set
`{1,2,7,10,12,13,14,16,18,20,21}`, then applies the fifteen red-to-blue consecutive-edge changes with initial indices
`{4,5,6,7,13,14,15,16,23,24,30,33,39,40,41}`
and the additional edge change `(11,32)`. Example 6.2 additionally changes edge `(21,22)` to blue. The paper reports one red and eight blue K5s for that colouring.

## Reproduction

Two committed implementations use different data structures:
- `audit_ge_2022_example_6_2_bitset.py`: integer adjacency bitsets and bit containment.
- `audit_ge_2022_example_6_2_matrix.py`: explicit Boolean adjacency matrices and all ten pair checks for each 5-subset.

Both enumerate all `C(43,5) = 962,598` five-vertex subsets. A third direct reproduction in the research audit used the same explicit pairwise definition and obtained the same totals.

| Construction | Red K5 | Blue K5 |
|---|---:|---:|
| Example 6.1 (no extra (21,22) flip) | 4 | 9 |
| Example 6.2 (also flip (21,22)) | 1 | 11 |
 
All nine blue K5s from Example 6.1 remain blue in Example 6.2. The extra edge creates two further blue K5s:
- `(13,16,17,21,22)`
- `(16,17,21,22,25)`

Both contain the additional edge `(21,22)`. The red K5 is `(0,1,2,22,23)`.

## Interpretation and limits

The exhaustive finite count conflicts with the Example 6.2 sentence in the paper (8 blue K5s). The most local explanation is that the two newly created blue K5s containing the newly recoloured edge `(21,22)` were omitted from the count. This is an example-level counting discrepancy, not a refutation of the paper's main theorem or its proof of Exoo's 42-vertex lower-bound construction.

The audit is a computational reproduction of a finite statement. Before describing it as an externally settled correction, preserve the raw JSON artifact and its SHA-256, compare the graph definition against the arXiv source line-by-line, and request independent review from a graph theorist or the paper's authors. No external expert review is claimed by this repository note.

## Reproducibility

Run:

```bash
python scripts/audit_ge_2022_example_6_2_bitset.py
python scripts/audit_ge_2022_example_6_2_matrix.py
pytest -q tests/test_ge_2022_example_6_2_bitset_audit.py tests/test_ge_2022_example_6_2_matrix_audit.py
```
