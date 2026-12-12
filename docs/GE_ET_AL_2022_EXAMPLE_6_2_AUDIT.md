# Independent audit of Ge et al. (2022), Examples 6.1–6.2

**Status:** Example 6.1 agrees with the publication; Example 6.2 has a reproducible count discrepancy under the literal published construction.
**Scope:** one explicitly defined 43-vertex edge-colouring; this is not a Ramsey-number determination.

## Source transcription check

Ge, Jayasooriya, Qiu, Sun and Yuan, *Study of Exoo's Lower Bound for Ramsey number R(5,5)*, arXiv:2212.12630v3, §6 (PDF p. 21), states:
- Example 6.1: exactly four red and nine blue K5s.
- Example 6.2: one red and eight blue K5s.

The repository certificate previously recorded the Example 6.1 published blue count as zero. That was a repository transcription error, not a paper error. The source text and its nine listed blue tuples agree with the existing exhaustive Example 6.1 enumeration.

## Independent recount

A second implementation, independent of `scripts/audit_ge_2022_example_6_2.py`, builds red-neighbour bitsets directly from the cyclic-distance rule and edge-flip list. It checks all C(43,5) = 962,598 five-vertex subsets by bit operations. The test is in `tests/test_ge_2022_example_6_2_independent.py`.

| Construction | Published count (red, blue) | Independent recount (red, blue) |
|---|---:|---:|
| Example 6.1: 16 changes, vertex 0 retained | (4, 9) | (4, 9) |
| Example 6.2: Example 6.1 plus edge (21,22) changed to blue | (1, 8) | (1, 11) |

For Example 6.2, the nine blue K5s listed in Example 6.1 do not contain edge (21,22), so all nine remain after this additional edge flip. The flip also creates two blue K5s:
- (13, 16, 17, 21, 22)
- (16, 17, 21, 22, 25)

The red K5 count falls from four to one, leaving (0, 1, 2, 22, 23). Thus the literal construction yields one red and eleven blue K5s, rather than the eight blue K5s stated in Example 6.2.

## Exact construction audited

Vertices are 0 through 42, with arithmetic modulo 43. In Cyclic(43), an edge is red exactly when its minor-arc distance is in {1,2,7,10,12,13,14,16,18,20,21}. All other lengths are blue. Then the following sixteen edges are changed from red to blue, exactly as in Definition 1.2:
- (4,5), (5,6), (6,7), (7,8)
- (13,14), (14,15), (15,16), (16,17)
- (23,24), (24,25)
- (30,31), (33,34)
- (39,40), (40,41), (41,42)
- (11,32)

Example 6.2 additionally changes (21,22) to blue. No vertex is deleted.

## Reproduction

```bash
python scripts/audit_ge_2022_example_6_2.py
python -m pytest tests/test_exoo_variations.py tests/test_ge_2022_example_6_2_independent.py
```

The original enumerator and the independent bitset test use different enumeration implementations. The test pins the expected counts and representative tuples. It requires no SAT solver or external package.

## Scientific interpretation and limits

This is a finite counting discrepancy in Example 6.2 of the 2022 exposition of Exoo's 1989 construction. It is not a correction to Exoo's original lower-bound theorem, does not alter the known Ramsey bounds, and does not solve R(5,5). Example 6.1 is correctly reported by the paper; the earlier repository JSON field claiming otherwise has been corrected.

Before describing this as a definitive paper erratum or submitting it, the authors should be invited to comment, and the construction should be independently rerun by a researcher not involved in this repository. Possible explanations such as a typographical error, an omitted construction detail, or a transcription mismatch should remain open until checked with the authors.

## Primary source

Ge, L.; Jayasooriya, Y.; Qiu, A.; Sun, M.; Yuan, V. (2022; arXiv v3, 25 March 2023), [Study of Exoo's Lower Bound for Ramsey number R(5,5)](https://arxiv.org/abs/2212.12630), §6, Examples 6.1–6.2 (PDF p. 21).