# Compact 11 x 11 construction

The original 12 x 12 compiler remains the default. The compact construction
can be selected through the same API:

    python compiler.py --construction 11 input.aheui output.aheui

    compiler.compile(source, out_file, construction=11, naive_border=False)

The standalone module also supports its original CLI:

    python jeoheui_11x11_compact.py --verify
    python verify_jeoheui_11x11_compact.py

For nonempty source spaces, output has shape (11h+4) x (11w+4), where
h,w are the parsed height and maximum row width. The two guard cells
on each side intercept both entry depths and enforce unit-speed global
wrapping. E2 and B share a lane but enter at different depths. Startup
reaches local (0,1), global (2,3), with velocity (1,0).

The compact backend preserves the existing compiler options, including
the 3x3 padding pattern, naive_border, filler, and newline controls.
It fixes the bottom-extent classification and uses explicit filler
masks for tile and guard cells. Completely empty code spaces are outside
the coordinate oracle; the compact backend emits an inert carrier
with at least one logical column. Non-delimiter filler characters
must be single characters. The original compiler behavior is unchanged.

geometry.compile_for, check_pair and check_matrix accept construction=11.
The default remains 12. Tests exercise the same independent coordinate
Graph and structural validator for both constructions, and additionally
check synthetic padding configurations against the logical model.
The standalone differential audit is retained as an independent
implementation, not substituted for the repository oracle.

Local contracts establish exact destination and arrival velocity.
Bounded differential and structural tests are evidence, not a universal
proof for arbitrary source sizes or real-world interpreter dialects.
The earlier passive synthesis tools are retained as research history.
