# Ge et al. (2022), Example 6.2 — independent enumeration audit

- Paper: Lachlan Ge, Yasiru Jayasooriya, Alex Qiu, Michael Sun, Victor Yuan, *Study of Exoo's Lower Bound for Ramsey number R(5,5)*.
- Source: [arXiv:2212.12630v3 PDF](https://arxiv.org/pdf/2212.12630), Example 6.2, printed page 21 (PDF page 20).
- Claim in Example 6.2: the stated K43 colouring has one red K5 and eight blue K5s.
- Independent exhaustive result: one red K5 and **eleven** blue K5s.

## Exact interpretation encoded

Cyclic(43) colours an edge blue iff its cyclic distance is one of
`{3,4,5,6,8,9,11,15,17,19}`; all other distances are red. Apply the sixteen red-to-blue changes
`(4,5),(5,6),(6,7),(7,8),(13,14),(14,15),(15,16),(16,17),(23,24),(24,25),(30,31),(33,34),(39,40),(40,41),(41,42),(11,32)`,
then additionally recolour `(21,22)` blue. Enumerate all `C(43,5)=962,598` vertex subsets and count those whose ten edges are all one colour.

## Extra blue K5s found

The nine blue K5s listed in Example 6.1 remain present. The extra blue edge (21,22) creates these two additional blue K5s:

- `(13,16,17,21,22)`
- `(16,17,21,22,25)`

The enumeration finds one red K5, `(0,1,2,22,23)`, consistent with the paper's red count.

## Independent checks and interpretation

The repository regression test exhaustively enumerates all 962,598 five-vertex subsets and asserts the full count and the two additional witnesses. A separate bitset-based enumeration performed during this audit independently returned the same one red and eleven blue K5 tuples.

Under the literal colouring definition printed in Example 6.2, the count is 1 red plus 11 blue K5s, not 1 red plus 8 blue K5s. This is a reproducible finite counting discrepancy in that example. It is not a disproof of the paper's main theorem, not a disproof of Exoo's lower-bound construction, and not a solution of R(5,5). The construction transcription and colour convention are included above so that the finite claim can be independently reproduced.
