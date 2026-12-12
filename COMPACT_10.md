# 10 x 10 construction

The 10x10 backend uses the existing two-depth interface (one lane for E1
and a shared E2/B lane). All eight operation placeholders are at executing
entry cells. The passive tile occupies 91 cells; reflection variants
are derived by reversing operation vowels. All unused cells are explicit
filler. All 16 tile classes and both source wrapping policies are supported.

The port pairs (E1,E2) are D=(1,7), U=(2,5), R=(7,4), L=(6,3).
Routing was synthesized by negotiated congestion over 12 exit networks;
the normal/reverse operation successors may merge only for equal exits.
Every physical seam has exact position and velocity contracts.

The guard is asymmetric: two rows above and below, two columns on the
right and three on the left. The output is (10h+4) x (10w+5). A four-row
isolated strip for the modular horizontal border at these lane positions
was UNSAT in the restricted local guard model; other interfaces may
support a smaller border. This is not a general lower bound.
Startup arrives at global (2,4) with physical velocity (1,0).

    python compiler.py --construction 10 input.aheui output.aheui
    python jeoheui_11x11_compact.py --construction 10 --verify
    python verify_jeoheui_11x11_compact.py --construction 10

The 10 and 11 backends share parsing, classification, rendering,
assembly and the local verifier. The 12 backend remains the default.

Local experiments passed 288 tile, 12 seam, 624 border and 24 startup
contracts; the independent standalone differential audit passed 18,712
comparisons (2,339 inputs x eight source geometry policies) and 40
executable-filler cases, with no double-speed global wrapping observed.
The repository tests exercise both compact backends with the existing
coordinate Graph, structural validator and synthetic padding oracle.

No claim of optimality: the 9x9 problem is open. The search used fixed
boundary operation locations, two-depth entries, and isolated guard strips.
No universal proof follows from bounded tests alone.
