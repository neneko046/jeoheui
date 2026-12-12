# Passive topology routing

For quarter-turn symmetry, the entire passive tile is represented by
five canonical networks: two pre-operation paths, two post-operation
trees (each with two roots), and one bypass path. The roots of a
post-operation tree are the normal successor of the canonical operation
and the half-turn rotation of its reversed successor. All networks
must occupy disjoint cell orbits, except merging at the same physical
vertex within a network. The two operation orbits are reserved.

passive_topology.py implements dependency-free negotiated congestion
routing (shortest paths, rip-up/reroute, accumulated conflict penalties)
and bounded path/tree enumeration followed by mask packing. The
latter deduplicates candidates by their orbit occupancy: the physical
shape of a net cannot affect another net once their occupied orbits
are disjoint. Individual minimum sizes give a capacity lower bound
and a maximum size for each net. Exhausting all such sizes is a
fixed-terminal UNSAT result, not a global impossibility result.
Time and minimum-size caps return UNKNOWN; limiting slack also
returns UNKNOWN unless the full capacity range was covered.
Successful results use the existing independent verifier.

Try:

    python passive_topology.py --seed 0 --seconds 30
    python passive_topology.py --seed 4 --jitter .7 --seconds 30
    python passive_topology.py --ports 1 4 3 --ops 2 0 0 2 4 1 --seconds 60

Operation moves are 0 down, 1 left, 2 up, 3 right.
The heuristic samples only the earlier border-friendly port subset
and favors near-edge operation positions. Neither is mandatory for
the underlying passive contract.

Local prototype experiments (not the exact refactored CLI):
- Seeds 0-3, 15 seconds each: 2056 accepted terminal layouts total.
- Seeds 4-7, 14 seconds each, with random path jitter: 1256 layouts.
- All eight runs reached a candidate with 29 orbit assignments and
  one duplicate orbit, using ports (1,4,3). No valid tile found.
- Two recurring placements: ((0,1),left) or ((2,0),down) for E1;
  ((2,4),left) for E2. Fixed-terminal ranked and lazy SMT attempts
  (14 seconds each) returned UNKNOWN.
- For the second placement, the prototype packing search found
  individual minima [2,1,10,7,6]. With 28 routing orbit slots
  (30 minus the two operations), total spare capacity was 2.
  Exhaustive pools within the corresponding capacity bounds had
  [13,5,161,193,62] distinct masks; no disjoint packing existed.
  This excludes that particular symmetric terminal layout, not the
  first placement or other port/operation assignments.
- The first placement's packing attempt reached its time limit.

Next: use near-solution candidates as hints for an asymmetric
local repair search, rather than requiring a conflict to be repaired
in all four rotated copies simultaneously. Full border synthesis,
other tiles, and integration remain unimplemented.
