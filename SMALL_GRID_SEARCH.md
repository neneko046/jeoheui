# Sub-9x9 passive search

No smaller backend is added. The 9x9 compiler passed Python 3.9 and
3.12 CI. The search with independent port locations, interior operations,
one- and two-step physical movement, and relaxed lane assignments found:

| Shape | Capacity | Excess assignments | Total assignments |
|---|---:|---:|---:|
| 8x8 | 64 | 13 | 74 |
| 8x9 | 72 | 5 | 76 |
| 8x10 | 80 | 3 | 78 |

Assignments include eight operations and count repeated cells separately.
These are conflicting candidates, not valid templates.

The fixed-terminal independent-network relaxation adds the shortest
single-root paths and two-root merge-tree bounds. It permits overlap
between different networks, but excludes other networks' mandatory
roots and operation cells. For the best candidates above the relaxed
bounds were 74, 74, and 77 respectively. The first two fixed terminal
layouts are therefore over capacity even before conflict resolution.

Four 12-second capacity-first 8x8 runs evaluated 213,758 valid terminal
layouts (including repetitions); their lowest relaxed bounds were
73, 72, 72 and 79. None reached the 64-cell capacity.
This is a sampled minimum, not a general lower bound or impossibility
proof. Searches also tried arbitrary pairs of phases sharing a lane and
optional third lanes. A new interface or more efficient routing
topology is still worth exploring.

Best 8x8 witness: directions D,R,U,L; E1/E2 lanes (1,4),(6,3),
(2,6),(5,2); B enters one cell deeper than E2. Operations in row-major
coordinates with movement indices D,R,U,L are listed in
small_grid_candidate.json. Network routes use D,R,U,L,D2,R2,U2,L2.
The candidate is retained for analysis only.
