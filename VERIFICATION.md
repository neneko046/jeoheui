# Jeoheui verification

Initial Python 3 verification infrastructure. The original 12x12
construction is the reference; an 11x11 construction is not implemented.

Run from the repository root:

    python -m unittest discover -s tests -v

The graph extractor is independent of compiler.py and the generated
templates. Its input is text and a Config. A graph state contains a
coordinate and incoming momentum; edges retain actual outgoing velocity
and whether movement crossed a boundary. All potential normal/reversed
outcomes are explored, without simulating storage.

Comparison contracts comments and initial-ㅇ instructions, detects silent
divergence, and checks exact (initial, final) instruction labels and
branch outcomes by paired breadth-first traversal. Reserved non-ㅇ
initials are intentionally retained as labels (a conservative, stronger
requirement than semantic equivalence). A mismatch is an abstract
witness, not necessarily a feasible concrete execution. A match is
sufficient only when computational and storage semantics are shared.

The starting reference is the Korean Aheui specification:
https://aheui.readthedocs.io/ko/latest/specs.html

Config exposes experimental geometry choices: row vs rectangular
horizontal extents, column vs rectangular vertical extents, edge vs
modular overshoot, line splitting, and leading/trailing empty lines.
Missing interior positions are virtual comments; empty rows use the
global width for horizontal movement. Empty code spaces are rejected.
These choices are not yet validated named interpreter presets.

For each chosen source configuration, compare compiled output against
all supported target configurations, not just the identical one.
A source interpretation must be selected when source configurations
disagree; no single output can preserve incompatible interpretations.

validate.py independently checks reachable explicit movement, no
comments or designated filler, unit-speed computation, unit-speed
global wrapping, rectangle dimensions, and separation of computational
instructions. Internal tile seams may use speed two. Reverse-edge and
unique-entry checks are optional. Exact operation preservation is
checked by graph comparison, not by geometry checks alone.

Remaining work:
- Verify named interpreter configurations and add independent movement fixtures.
- Broaden ragged-grid, empty-row, overshoot and newline regression tests;
  fix discrepancies in the reference compiler rather than weakening the oracle.
- Have the compiler emit a designated filler mask and source provenance.
- Add local tile/port/seam/border contracts for a compositional proof.
- Add fuzzing, mutations, richer counterexample paths, and CI.
- Extract a construction interface before designing the compact 11x11 variant.

The initial graph checker verifies individual programs under modeled
semantics; it is not a proof for every possible input.
