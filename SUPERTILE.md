# Periodic 2x2 supertile experiments

The uniform 8x8 lower bound does not apply to four logical cells routed
jointly in a 16x16 or 17x17 macroblock. The internal quadrant boundaries
need not be interface boundaries. 17x17 has 72.25 cells per logical cell;
16x16 has 64. The current 9x9 backend has 81.

## Experiments

Start with four copies of the verified 9x9 passive template, considered
as an 18x18 periodic macroblock. Simple whole-row/column deletion,
contracting deleted routing instructions and requiring all surviving
edges to have legal movement, gave:

| Period | Cut combinations | Minimum failed checks |
|---|---:|---:|
| 18 | 1 | 0 |
| 17 | 80 | 15 |
| 16 | 1260 | 24 |

The checks include unit and opposite operation moves; multiple failed
checks can involve one operation. This is not a lower bound on arbitrary
rerouting.

Joint routing instead preserves compressed entry anchors and operation
locations, while allowing each network to use cells anywhere in the
period. There are 32 operation sites and 80 networks (48 outgoing trees,
32 pre-operation paths). Reject cuts that delete a terminal or produce
incompatible mandatory roots. The remaining 17x17 and 16x16 terminal
layout counts are 16 and 22. The negotiated-congestion router uses
periodic coordinates and does not enforce winding during search; the
independent verifier checks lifted coordinates and operation identity
after obtaining a conflict-free candidate.

Local runs (seed 1, 2 seconds for 18, 12 seconds each for 17 and 16):

| Period | Overlapping assignments | Total assignments |
|---|---:|---:|
| 18 | 0 | 314 |
| 17 | 19 | 303 |
| 16 | 35 | 287 |

The 18x18 positive control passed all 80 passive entry/outcome contracts
including exact translation to the next logical entry. The smaller
results are conflicting candidates, not valid templates. They do not
prove impossibility. The router needs freely optimized terminals and
possibly a different macroblock topology rather than just contracting
the current 9x9 template.

## Reproduce

    python research/supertile.py
    g++ -O3 -std=c++17 research/supertile_route.cpp -o route
    python research/supertile.py --generate 18 --path terminals.txt
    ./route 18 1 2 < terminals.txt
    python research/supertile.py --verify 18 --path witness18.txt

Repeat for 17 and 16 with a longer time budget. Time-limited heuristic
searches need not reproduce the same score. The periodic seam is an
interior repetition model, NOT the actual runtime global wrap.

A complete compiler still requires arbitrary combinations of the four
source cells, all source padding and wrap policies, unit-speed global
wrapping, startup, executable filler safety, and independent graph
equivalence. No smaller compiler backend is added.
