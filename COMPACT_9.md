# 9 x 9 compact construction

The 9x9 backend has two guard cells on every side:
(9h+4) x (9w+4). The original 12 backend remains the default.

    python compiler.py --construction 9 input.aheui output.aheui
    python jeoheui_11x11_compact.py --construction 9 --verify
    python verify_jeoheui_11x11_compact.py --construction 9

All 16 tile classes use the ordinary two-depth interface. As with the
9x10 backend, a depth-zero entry accepts physical speed one or two;
depth-one requires speed two. Actual global wraps use unit speed.
Startup reaches global (2,3) with velocity (1,0).

The passive witness occupies 78 of 81 cells, including eight operation
placeholders. Two operations for rightward input lie two cells inward
after the clockwise rotation of the original search result. Reflections
flip the relevant operation positions. All unreachable cells are masked.
Other tile types occupy 59 to 78 cells.

Search method: use independent negotiated-congestion routing for
operation entry paths and output networks. Keep the best 30 distinct
terminal layouts instead of only the incumbent, mutate ports, operation
depths/lateral offsets, operation directions, and the E2/B depth choice.
Four 12-second seeded runs yielded best (conflicts, assignments)
(2,78), (0,78), (1,77), (1,78). The successful unrotated interface
was D=(1,5), R=(7,4), U=(1,7), L=(6,2), all standard phase depths.
Rotate clockwise to make both startup guard variants fit, relabeling
absolute directions and horizontal/vertical reflection and padding roles.

The final lanes (E1,E2) are D=(1,4), R=(1,7), U=(2,6), L=(1,5).
All six guard variants fit into two-cell strips on each side.
Local prototype verification passed 288 tile contracts, 12 seams,
624 guard contracts and 24 startup checks. The independent coordinate
audit passed 18,712 comparisons and 40 executable filler checks.
No non-unit global wrap was observed. The repository test suite
exercises the new backend through the existing public API.

This is a verified construction, not a lower bound on possible area.
The search allows interior operations and variable port placements,
but is heuristic rather than exhaustive. Smaller grids remain open.
