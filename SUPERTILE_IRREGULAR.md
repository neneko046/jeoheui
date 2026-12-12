# Irregular independently owned periodic regions

The 48 logical entry anchors are retained. Each logical cell owns an
irregular region, possibly crossing quadrant boundaries. There are
32 operation sites and 80 networks. A network stops on its next lifted
logical anchor, and physical residues are disjoint across networks.

The best fixed 17x17 terminal layout has a 277-cell free and
obstacle-aware independent lower bound. The independent checker uses
a capacity-derived distance cap, rather than the search corridor.
No valid 17x17 route has been found. The best route of this experiment
had 24 overlapping assignments and 298 total assignments; the earlier
19-overlap result remains better. This round retains the terminal
layouts but not the conflicting route (its copied encoding failed
the packaging score check).

Local heuristic experiments:
- Seed 402, 12 seconds: bound 277, 33,613 valid layouts.
- Seed 405, 12 seconds: bound remained 277.
- Seed 403, 12 seconds: routing score (29,305).
- Seed 406, 12 seconds: routing score (24,298).
- Seed 404, 10 seconds on 18x18: conflict-free 314-cell witness.

The 18x18 witness passes all 80 lifted passive contracts. The regions
contain 78,79,80,77 cells. Allocating ten unused residues yields
80,80,84,80 cells. In those masks, variant synthesis succeeded for
all 32 absolute-direction cases, 4 ordinary padding cases, 4
horizontally ignored padding cases, and 2 vertically ignored padding
cases. All 42 grids and their 760 contracts are retained. Before
allocating the unused cells, 35 variants succeeded.

The six missing cases are region 0 and 3 vertically ignored padding
and all four fully ignored padding cases. Five-second fixed-mask
SMT attempts returned unknown, not UNSAT.

The passive witness uses row-major physical glyph/owner strings.
Variant strings index sorted lifted region coordinates. Digits 0..7
are D,R,U,L,D2,R2,U2,L2; 8..b are unit computational placeholders;
dot is unused. No existing compiler backend is changed. The missing
padding and reflection variants, outer guards, startup, and full
equivalence remain open. The exploratory search programs are not
included in this commit; the saved witnesses and bounds are checkable.

    python -m research.supertile_irregular
    python -m unittest discover -s tests -p test_supertile_irregular.py -v

The preceding round's CI passed both Python versions.
