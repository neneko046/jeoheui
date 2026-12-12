# Coordinate geometry differential testing

The generic padding table is more expressive than useful Aheui dialects.
The 512 effective synthetic configurations remain local-construction
consistency checks, not evidence of independent Aheui semantics.

geometry.py maps the eight ordinary coordinate-based configurations
(2 horizontal extents x 2 vertical extents x 2 overshoot policies) to
compiler flags. These mappings are hypotheses tested against Graph,
whose cursor movement is coordinate arithmetic and does not use the
phase model or compiler options. A source interpretation is selected
before compilation; each result is checked against all eight target
geometry configurations and the structural validator.

No real interpreter is required; no claim is made that all eight
candidate interpretations correspond to deployed interpreters.
The existing Graph convention for an empty row uses the global width;
empty code spaces are excluded. Source and target computational semantics
are assumed identical. Operation identities and possible branch outcomes
are conservatively preserved; concrete storage feasibility is not tested.

Run the full regression suite:

    python -m unittest discover -s tests -v

Run a reproducible larger search:

    python fuzz.py --seed 42 --count 1000

The CLI stops at the first failure and prints its source and target
configurations, seed/index, original text, a greedy reduced witness and
graph/structural diagnostics. Reduction preserves the failure class,
not necessarily the identical branch history or the globally smallest
program. No failures are intentionally suppressed.

The tests enumerate single-cell programs (all vowels with three
representative initials), two-cell horizontal and vertical programs
over an eight-character alphabet, targeted ragged/boundary fixtures,
and 100 seeded random programs. They exercise all 64 source/target
geometry pairs per program. This is bounded testing, not a universal
proof; more coverage and independently checked operation semantics are
still needed. The original 12x12 templates are unchanged.

compile_for removes the final output line delimiter so targets that
preserve trailing empty lines see the same rectangle. The legacy
compiler API retains its original serialization behavior.
