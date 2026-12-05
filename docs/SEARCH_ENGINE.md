# Exact Search Engine (Milestone 3)

## Model

For fixed order n, RRE colors every edge of K_n red or blue. The resulting
simple graph stores red edges; its complement stores blue edges. A candidate
is accepted only if the independent exact verifier finds neither a red nor a
blue K5.

## Search

The search assigns edges in lexicographic order and uses depth-first
backtracking. Immediately after assigning (u,v), it checks whether that edge
completed a monochromatic K5. Because of the assignment order, every other
edge in such a newly completed K5 is already assigned and its first three
vertices are below u. The check reduces to finding a triangle among the
common same-color neighbors of u and v below u.

The stronger optional symmetry break uses two exact group actions. First,
global color swap chooses the orientation in which vertex 0 has at least as
many red incident edges as blue, so at least ceil((n-1)/2) of those edges are
red. Second, because the remaining vertices may be permuted arbitrarily while
vertex 0 stays fixed, their labels are chosen so all red edges from vertex 0
precede all blue edges. This selects at least one representative from every orbit
under color swap and the stabilizer S_(n-1) of vertex 0; permutations within
the red-neighbor and blue-neighbor classes may remain. The rule is enforced
during branching, not as a post-hoc filter. It is not full graph-isomorphism
canonicalization and makes no claim to remove symmetries outside this subgroup.

## Outcomes and proof discipline

- found: a candidate was found and must still pass the standard verifier.
- exhausted: every coloring not removed by the documented color-swap
  symmetry was explored. For this fixed n, that is a finite exhaustive result.
- budget_exhausted: inconclusive; never an UNSAT or Ramsey-bound claim.

The node limit counts attempted color assignments. Search order and tie
breaking are deterministic. The root-row branching first constructs one of
(n-1) possible red-degree cutoffs from ceil((n-1)/2) through n-1, then
continues with the remaining lexicographic edges. A certificate records the algorithm name,
parameters, and search counters. Search does not claim to solve R(5,5), and
this first implementation is a correctness-oriented baseline, not yet a
large-order solver.

## CLI

    rre search --vertices 20 --node-limit 100000 --output candidate.json --json
    rre verify candidate.json --json

A found candidate is written as a standard RRE certificate. A budget-limited
run writes no graph certificate. Exit code 3 denotes an inconclusive budget
stop; exit code 2 denotes exhaustive failure to find a candidate at that
order. Only the latter, with the exact search contract and symmetry argument,
supports a finite-order exhaustive statement.
