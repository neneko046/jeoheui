# Anchor-free periodic supertile relaxation

The previous 17x17 and 16x16 experiments retained all 48 logical entry
anchors and 80 networks. For a strictly all-passive block, we can remove
these intermediate anchors: after an E1 operation the next executed
operation is in the adjacent logical cell; after an E2 operation it
is two logical cells away. Each reversed branch joins the corresponding
opposite-direction network. There are 32 operation sites and 32
two-root routing trees, rather than 80 networks.

The destination is a *lifted* coordinate, not a residue modulo the
period. This distinction matters especially for E2, whose next
executed operation has the same residue but is one period away.
All 64 operation-to-operation branch contracts must preserve the
correct translated destination. A direct consecutive operation
is prohibited. The 18x18 reference (four copies of the 9x9 tile)
passes all 64, using 312 cells; the earlier independently routed
18x18 witness passes as well, using 314.

This relaxation does NOT establish arbitrary four-instruction
composition or the existence of distinguishable intermediate entries
needed for ignored padding and other tile types. It is a search
screen for the all-passive case.

## Bounds

For fixed operations and their unit normal/reverse directions, every
network has two mandatory roots and a target operation. If paths
merge at x, their tree needs at least the sum of the distances from
both roots and the target to x. If paths meet only at the target, the
same expression with x=target applies. Count edges (equivalently
routing cells, since the target operation is excluded) and add all
32 operations. Different output networks cannot share routing cells,
since their next executed operations or lifted translations differ.
The unrestricted distance for unit/double axial strides is
ceil(abs(dr)/2)+ceil(abs(dc)/2), so minimizing separately by axis
gives the free bound. This discards obstacles and collisions.

To include fixed operations and mandatory roots, compute distances on
the lifted lattice with periodic forbidden cells. Given free minimum
L_j and global slack S=capacity-32-sum(L_j), any feasible network
uses at most L_j+S cells. Truncate BFS at that cap, and truncate any
stronger per-network bound to cap+1. If the total exceeds capacity,
the fixed terminal layout is ruled out. These capped scores are
rejection certificates, not exact minimum sizes beyond capacity.

## Results

Three 14-second variable-operation routing runs (seed 31, starts
derived from the first compressed 9x9 layout) yielded:

| Period | Best overlaps | Assignments | Free bound of routed candidate |
|---|---:|---:|---:|
| 16 | 29 | 278 | 264 |
| 17 | 25 | 306 | 286 |
| 18 | 1 | 310 | 295 |

The 16x16 overlap score improves the previous anchor-retaining
experiment (35), but the two models have different constraints.
The earlier 17x17 score of 19 remains better. The router search
confines operation sites to their respective quadrants and uses a
bounded routing corridor, so its failures are not exhaustive.

Two 10-second free-bound runs (seed 93) found minima of 224 for
16x16 and 232 for 17x17. Independently adding mandatory obstacles
raises both fixed layouts' capped rejection bounds to 305.
Obstacle-aware runs from these low-free-bound layouts found
rejection scores of 283 and 300, respectively. Starting instead
from the best routing candidates (seed 73, nine seconds) reached
257 for 16x16 and 290 for 17x17. Two further eight-second 17x17
runs (seeds 74 and 75) did not improve 290. None of those best
scored layouts fit; no universal impossibility claim follows.

The saved JSON includes both low-free-bound layouts, both near
capacity-rejection layouts, and the best relaxed 16x16 routing
assignment. The latter is conflicting, not a tile. The independent
Python checker recomputes the stored bounds and assignment counts.
The C++ utility consolidates the locally used routing, free-bound,
and obstacle-aware search modes; timed runs are not deterministic
in their number of iterations.

    python -m research.supertile_relaxed
    python -m unittest discover -s tests -p test_supertile_relaxed.py -v
    g++ -O3 -std=c++17 research/supertile_relaxed_route.cpp -o relaxed_route

To seed the search from a saved case, write its 32 operation pairs
as whitespace-separated lines (row-major index, unit direction
D/R/U/L = 0/1/2/3) to ops.txt, then run e.g.:

    ./relaxed_route 17 73 10 blocked < ops.txt

Future work: avoid the operation clustering induced by the free
bound alone, jointly optimize lifted routing and operation placement,
or retain separately replaceable regions for the four logical cells.
A smaller full compiler remains open. No existing backend is changed.
