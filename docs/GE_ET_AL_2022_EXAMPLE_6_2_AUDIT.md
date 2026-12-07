# Independent audit of Ge et al. (2022), Example 6.2

**Status:** reproducible discrepancy identified by exhaustive enumeration  
**Scope:** one explicitly defined 43-vertex edge-colouring; this is not a Ramsey-number determination.

## Finding

Ge, Jayasooriya, Qiu, Sun and Yuan, *Study of Exoo's Lower Bound for Ramsey number R(5,5)*, arXiv:2212.12630, Example 6.2, states that the described colouring has one red K5 and eight blue K5s (PDF v3, p. 21).

An independent exhaustive enumeration of all 962,598 five-vertex subsets gives:

| Construction | Red K5 | Blue K5 | Total |
|---|---:|---:|---:|
| Example 6.1: 16 changes, vertex 0 retained | 4 | 9 | 13 |
| Example 6.2: Example 6.1 plus edge (21,22) changed to blue | 1 | **11** | 12 |

The four red and nine blue tuples for Example 6.1 agree exactly with the tuples explicitly listed in the paper's Example 6.1. For Example 6.2, all nine blue K5s from Example 6.1 remain: none contains edge (21,22). The additional edge change creates two further blue K5s:

- (13, 16, 17, 21, 22)
- (16, 17, 21, 22, 25)

It also destroys three red K5s, leaving the single red K5 (0, 1, 2, 22, 23). Thus the stated eight-blue count appears inconsistent with the construction as written; the exhaustive count is eleven.

## Exact construction audited

Vertices are 0 through 42, with arithmetic modulo 43. In Cyclic(43), an edge is red exactly when its minor-arc distance is in {1,2,7,10,12,13,14,16,18,20,21}. All other lengths are blue. Then the following sixteen edges are changed from red to blue, exactly as in Ge et al., Definition 1.2:

- (4,5), (5,6), (6,7), (7,8)
- (13,14), (14,15), (15,16), (16,17)
- (23,24), (24,25)
- (30,31), (33,34)
- (39,40), (40,41), (41,42)
- (11,32)

Example 6.2 additionally changes (21,22) to blue. No vertex is deleted.

## Reproduction

Run:

~~~bash
python scripts/audit_ge_2022_example_6_2.py
python -m pytest tests/test_exoo_variations.py
~~~

The script checks every 5-subset and emits the complete tuple lists as JSON. Tests pin both the complete Example 6.1 lists printed in the paper and the Example 6.2 result. The enumeration is small enough to run locally without SAT solvers or external packages.

## Scientific interpretation

This is a correction of a finite counting statement in the 2022 Ge et al. exposition of Exoo's 1989 construction, not a correction to Exoo's original 1989 lower-bound theorem. It does not change the known Ramsey bounds and does not solve R(5,5).

The finding should be presented as an independently reproducible discrepancy, with the exact construction, full vertex tuples, source version, and code. Before journal submission, the authors should be given an opportunity to comment and the result should be independently rerun by a researcher not involved in this repository.

## Primary sources

- Ge, L.; Jayasooriya, Y.; Qiu, A.; Sun, M.; Yuan, V. (2022; arXiv v3, 25 March 2023), [Study of Exoo's Lower Bound for Ramsey number R(5,5)](https://arxiv.org/abs/2212.12630), especially Definition 1.1, Definition 1.2, Example 6.1 and Example 6.2.
- Exoo, G. (1989), [A lower bound for r(5,5)](https://doi.org/10.1002/jgt.3190130113), *Journal of Graph Theory* 13(1), 97–98.