# Continued sub-9x9 search

The 9x9 backend remains the smallest valid compiler. No new backend
is added by this commit.

Two alternating-interface experiments were tried: alternating
orthogonal mirrors by row/column parity, and alternating half-turns
on a checkerboard. Their best sampled 8x8 capacity-relaxation bounds
were 74 and 77 cells respectively. Allowing a computation to branch
directly over a seam into a non-operation entry also did not improve
the previous 72-cell sampled bound. These are heuristic experiments,
not general impossibility results. Alternating tiles would additionally
need parity-dependent guards and seam composition tests.

Two 15-second seeded 8x10 searches improved the conflict score from
(3,78) to (2,80), with the same terminal layout in both runs. Two 8x9
runs remained at (5,76). Scores count excess assignments and total
assignments, including eight operations. The 8x8 best remains (13,74).

## Exact packing

small_grid_exact.py enumerates routing cell masks for each fixed
terminal network and checks disjointness with bitset filtering.
It permits either one- or two-step physical arrival at depth zero
and requires two steps at depth one. It does not permit direct
operation exits. Every successful witness is independently traced
for all 20 passive transitions.

The sum of independent minimum path/tree lengths gives a capacity
bound. With slack S, no network can use more than its independent
minimum plus S cells in a valid packing. Enumerate simple paths up
to that bound, allowing the two roots of an output network to merge
or use separate exits. A mask represents at least one concrete
routing tree; retaining one tree for each mask is sufficient because
different networks cannot share any cell. Exact disjoint packing
uses the remaining cell budget and a smallest-domain-first search.

Results for small_grid_terminals.json:
- reference9, capacity 78: SAT, all 20 independently traced contracts pass.
- first8x10: UNSAT packing, relaxed minimum 77, slack 3.
- second8x10: UNSAT packing, relaxed minimum 78, slack 2.
- third8x10: UNSAT packing, relaxed minimum 77, slack 3.

The 8x10 UNSAT statements hold for these fixed terminals and operation
directions only. A variable-operation-position SMT encoding, with
radius 1 or 2 around the 8x10 and 8x9 incumbents, timed out in all
four 15-second runs. This does not imply UNSAT.

Reproduce using:

    python -m unittest discover -s tests -p test_small_grid_exact.py -v

Or save one named terminal layout from small_grid_terminals.json
to a separate JSON file and run:

    python small_grid_exact.py layout.json 8 10 --seconds 30

The 9x9 positive control uses an intentionally tighter capacity
(78 rather than 81) to reduce enumeration time. The full capacity
enumeration timed out in a short run, rather than establishing a
different result. A timeout never means UNSAT.
