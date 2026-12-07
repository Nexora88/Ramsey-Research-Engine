# Ge et al. (2022), Example 6.2 — independent enumeration audit

- Paper: Lachlan Ge, Yasiru Jayasooriya, Alex Qiu, Michael Sun, Victor Yuan, *Study of Exoo's Lower Bound for Ramsey number R(5,5)*.
- Source: [arXiv:2212.12630v3 PDF](https://arxiv.org/pdf/2212.12630), Example 6.2, printed page 21 (PDF page 20).
- Claim in Example 6.2: after the Cyclic(43) colouring and the 16 red-to-blue changes listed for Exoo(42), without deleting vertex 0, and additionally recolouring edge (21,22) blue, the resulting K43 has one red K5 and eight blue K5s.
- Independent exhaustive result: one red K5 and **eleven** blue K5s.

## Exact interpretation encoded

Cyclic(43) colours an edge blue iff its cyclic distance is one of
`{3,4,5,6,8,9,11,15,17,19}`; all other distances are red. Apply the sixteen red-to-blue changes
`(4,5),(5,6),(6,7),(7,8),(13,14),(14,15),(15,16),(16,17),(23,24),(24,25),(30,31),(33,34),(39,40),(40,41),(41,42),(11,32)`,
then additionally recolour `(21,22)` blue. Enumerate all `C(43,5)=962,598` vertex subsets and count those whose ten edges are all one colour.

## Extra blue K5s found

In addition to the nine blue K5s explicitly listed in Example 6.1 and retained under the stated red-to-blue change, exhaustive enumeration finds these two further blue K5s:

- `(13,16,17,21,22)`
- `(16,17,21,22,25)`

Both contain the newly recoloured edge `(21,22)`. The enumeration finds one red K5, `(0,1,2,22,23)`, consistent with the red count stated in Example 6.2.

## Interpretation and limits

Under the literal colouring definition printed in Example 6.2, the count is 1 red plus 11 blue K5s, not 1 red plus 8 blue K5s. This is a reproducible finite counting discrepancy in that example. It is not a disproof of the paper's main theorem, not a disproof of Exoo's lower-bound construction, and not a solution of R(5,5). Before making an author-level claim, independently cross-check the transcription and colour convention against the source PDF and a second implementation.

A second, structurally different implementation also confirms the count: it builds the blue and red adjacency bitsets independently, then recursively enumerates 5-cliques by intersecting common-neighbour bitsets. It returns the same 11 blue tuples and the same single red tuple. The nine blue tuples explicitly listed in Example 6.1 remain blue after the extra red-to-blue recolouring in Example 6.2; the new edge cannot destroy an existing blue clique. The two additional tuples above both use the newly blue edge (21,22).\n\nThe executable regression test added alongside this record is the machine-checkable specification of the interpretation above.
