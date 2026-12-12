# Analytic passive-tile lower bound

This result is independent of fixed-terminal path enumeration. It
excludes 8x8 for **any uniform lane/depth interface** described below,
not just the standard E1 singleton and E2/B shared lane. It does not
exclude every possible compiler architecture.

## Assumptions

* Each tile is a rectangle of height h and width w (both at least two).
* Every direction has three distinct entry coordinates, one per phase
  E1, E2, B, at depth zero or one from the corresponding entry side.
  Lanes and depths may be arbitrary, with two or three spatial lanes.
* All tiles use the same interface. A departure crosses the appropriate
  orthogonal seam to the next tile's corresponding entry, so a normal
  E1 path preserves lane and depth; E2 and B exchange lane and depth.
* Every reachable cell sets its physical momentum explicitly.
  Routing is axis-aligned with strides one or two; the computation
  uses unit stride, with its normal and reverse outcomes opposite.
* Each passive E1/E2 path executes exactly one copied operation;
  each B path executes none. Reversal preserves the phase transition
  and exchanges the logical direction. Every path exits.
  Direct seam exits do not invalidate the argument.
* Each cell visited by a normal path is counted once, including its
  final departure instruction. Distinct normal paths cannot share
  cells: choosing the normal outcome at every operation, their suffix
  would be identical, contradicting their distinct exits.

## Normal E1 paths

Along a travel dimension of length n, the net axial displacement
from entry to the corresponding next-tile entry is exactly n.
One unit-stride operation and other strides of at most two imply
at least ceil((n+1)/2) visited cells. If that bound is met, the path
is straight along its lane and its operation points forward. A
transverse excursion needs at least two transverse moves, and a
backward unit operation also cannot achieve the bound.

## Normal E2/B pairs

Fix one logical direction. The two paths exchange their entry
coordinates. Let their entry depths be a,b in {0,1}. Their axial
displacements are n-a+b and n-b+a.

If depths differ, their combined minimum number of axial moves is
n+1 for even n and n for odd n.

If lanes differ, each path must change lanes, adding at least two
transverse moves in total.

If lanes coincide, depths must differ. For even n the axial count
already exceeds the n cells in the lane. For odd n, staying in the
lane also forces the E2 computation to be axial and unit-stride,
increasing the combined count to at least n+1. Thus in either case
at least one path must leave and return to the lane. That contributes
two transverse moves in addition to the unrestricted axial count.

It remains to consider equal depths and different lanes. For odd n
the combined axial count is n+1, and the two lane changes add two.
For even n the naive lower bound is n+2. Equality would require both
paths to make exactly n/2 forward axial moves of stride two and one
transverse move each. Both visit every axial depth in the same
parity class within the tile; each uses only the two original lanes.
At a depth where either changes lanes, it occupies both cells, while
the other path visits at least one. This contradicts disjointness.
Hence at least n+3 cells are required for even n.

All cases give the following universal lower bound on the pair:
n+3 for even n, n+2 for odd n.

## E1 reversal cost

For an opposite-direction E1 pair, either one of its normal paths
exceeds the minimum above, contributing at least one extra cell,
or both are minimum-length straight paths. In the second case their
lanes must differ: two minimum-length paths would occupy more than
n cells on a common lane. Each reversed unit step stays on its own
normal path's lane, not the opposite normal path's lane. It cannot
directly exit at the opposite logical E1 port, which is on a different
lane, or enter any normal path with a different exit. It must therefore
use a cell outside all normal paths (and cannot execute another copied
operation). The two reversal outputs are distinct, so these additional
routing cells cannot be shared. In particular, at least one extra
cell is required per opposite-direction pair, whether the normal paths
are both minimum or not.

The horizontal and vertical E1 reversal costs are disjoint: their
extra cells either belong to distinct normal paths or to routes with
distinct exits. Add two to the normal lower bound.

## Formula and implications

Let A(n)=ceil((n+1)/2), B(n)=n+3 for even n, n+2 for odd n.
Then a passive tile needs at least

    2*(A(h)+B(h)+A(w)+B(w)) + 2

distinct cells. In particular A(8)=5, B(8)=11 and the 8x8 lower
bound is 66 > 64. The conclusion does not depend on the placements
or directions of the eight operations, rotational symmetry, the
assignment of phases to lanes, or physical unit vs double arrival
at a depth-zero coordinate.

The argument also excludes other dimensions whenever their capacity
is below the formula; it is a necessary condition, not sufficient.
A nonuniform alternating interface (different entry and exit lane
or depth on a tile), a fundamentally different phase representation,
or some other change to the assumptions remains open. Simply
changing the phase pair sharing a lane cannot evade the bound.

## Search evidence from the same round

Two corrected minimum-cost two-root routing runs per size returned
best (excess assignments, total assignments) of (13,76) for 8x8,
(5,76) for 8x9 and (2,80) for 8x10. The 8x8 score is not an
improvement over the earlier (13,74). An initial implementation
had an infinity-handling bug; its scores were discarded.

Four 12-second capacity-first axial-biased 8x8 runs evaluated
160662, 162068, 151816, 154578 valid terminal layouts (including
repetitions, before a geometric prefilter); their minimum finite
independent-network bounds were 74, 73, 76, 75. Subsequent attempts
biased toward depth-one E1 interfaces did not produce a feasible
routing witness. The analytic result supersedes these heuristic
failures for uniform 8x8 interfaces.

Run python small_grid_geometric.py for numerical bounds. The
regression suite traces the actual passive templates and checks
that their normal-path counts and reachable-cell counts satisfy
the bounds. The earlier exact packing tests passed both CI jobs.
No compiler backend is changed.
