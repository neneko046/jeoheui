# 9 x 10 compact construction

The 9x10 backend uses two-cell guards on every side:
(9h+4) x (10w+4). It supports all 16 tile classes, the existing padding
and newline options, and both source wrap policies. The original 12
backend remains the default.

    python compiler.py --construction 9x10 input.aheui output.aheui
    python jeoheui_11x11_compact.py --construction 9x10 --verify
    python verify_jeoheui_11x11_compact.py --construction 9x10

The interface uses ordinary two-depth entry phases in every direction.
Depth-zero entries accept physical speed one or two, while depth-one
entries require speed two. Startup is at (2,4) with velocity (1,0).
Global wraps are unit-speed.

The search relaxed computational placement: an operation can be reached
through an internal pre-operation route rather than being the entry cell.
Both downward operations in the passive witness are at row 2.
Reflections reverse the explicit operation positions, not entry positions.
The two successful seeded passive witnesses occupy 85 and 86 cells; the
smaller is used here. Its eight operations and 77 routing cells leave
five explicit filler cells. Other tile classes use 67 to 77 cells.

Local prototype experiments passed 288 tile, 12 seam, 624 border and 24
startup contracts, followed by 18,712 independent coordinate comparisons
(2,339 programs x eight source geometry configurations) and 40 executable
filler cases. Repository regression tests also cover the new backend.

The 8x11 search improved to one conflict with 83 assignments (82 distinct
cells); 8x12 remains at one conflict and 88 assignments. The 9x9 search
reached five conflicts and 79 assignments. These are heuristic search
results, not impossibility proofs. No claim of optimality.
