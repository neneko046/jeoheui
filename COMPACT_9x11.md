# Rectangular 9 x 11 construction

The search now varies height and width independently. The 9x11 backend
uses 99 cells per tile and exactly two guard cells on each side:
(9h+4) x (11w+4). It is optional; the original 12 remains the default.

    python compiler.py --construction 9x11 input.aheui output.aheui
    python jeoheui_11x11_compact.py --construction 9x11 --verify
    python verify_jeoheui_11x11_compact.py --construction 9x11

Vertical phase depths are unchanged. Horizontal E2 enters at depth one
and B at depth zero. For each direction the depth-zero entry may receive
speed one or two; all first instructions have explicit momentum, so this
does not change the logical transition. The depth-one entry requires speed
two. The startup contract remains strict: (2,4), velocity (1,0).

All 16 tile classes use the same interface; the passive tile occupies
87 of 99 cells including eight operation placeholders. Reflections flip
the corresponding operation directions. All unused cells are filler.
Local checks cover 288 tile contracts, 12 seams, 624 guard contracts and
24 startup cases. The independent coordinate audit passed 18,712
comparisons and 40 executable-filler cases with no nonunit global wrap.
The shared compiler and verifier have independent height/width parameters.
The repository regression suite includes the new backend.

Search history (short seeded experiments, not lower bounds):
- 9x10: best one conflict, 83 assignments.
- 8x11: best one conflict, 87 assignments.
- 8x12: best one conflict, 88 assignments.
- 9x9: best five conflicts, 79 assignments.
- 9x11: two conflict-free passive witnesses (87 and 90 assignments).

The successful witness used lanes D=(2,5), R=(6,3), U=(3,7), L=(7,1),
with horizontal E2/B depth inversion. The 8x11 one-conflict candidate
used lanes D=(2,5), R=(6,3), U=(3,7), L=(5,1), standard phase depths;
its conflict was at (2,4). Local exact repair at radius 3 was UNSAT;
radius 5, 7 and unrestricted routing with those fixed operation positions
timed out at 12 seconds. Other interfaces remain possible.

This is a complete rectangular candidate, not a claim of global
optimality. In particular, source aspect ratio and guard overhead can
make 10x10 smaller for some shapes despite its larger tile area.
