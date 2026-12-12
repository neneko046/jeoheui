# Logical contracts for the original construction

The phase model walks a rectangular lattice one logical position at a
time. Each state consists of coordinates, a cardinal direction and phase:
E1 (execute at speed one), E2 (execute at speed two), S2 (skip at speed
two). Counting a cell toggles E2/S2; ignoring it preserves the phase.
An executing Hangul cell applies its vowel before the operation outcome;
a skipped Hangul cell changes neither direction nor logical speed.
A non-naive border converts S2 to E2; a naive border preserves phase.
These are synthetic semantics and need not match any real interpreter.

The oracle in logical.py shares the graph data representation, character
decomposition and operation-outcome classification with graph.py, but
does not import the compiler, template tables, or physical movement rules.
It models padding by counted/uncounted cells, independently of routing.
The physical walker in tests/test_templates.py follows explicit vowels
and checks the actual exit coordinate, not just the operation count.

Local verification covers 420 vowel/port/outcome cases (including every
passive vowel separately), 48 padding cases, 24 border cases, 12 seam
coordinates and two startup cases. Every local trace must avoid filler,
execute the expected instruction sequence and leave by the expected port.
The unit-speed seam rule is checked for the reference construction only,
not imposed on future compact constructions.

For the current left-aligned compiler, only four entries of nop_pattern
are effective: center, top-right, middle-right and bottom-right. The
left column cannot occur, and a position inside its row must also be
inside its column extent. Hence there are 4^4 = 256 effective patterns,
or 512 including both border policies. tests/test_configs.py enumerates
all of them on one ragged fixture against two target interpretations,
plus additional degenerate/irregular cases. This is finite coverage of
the policy space, not exhaustive coverage of input programs or proof
that each region is reached for each policy. The remaining five matrix
entries are redundant under the current alignment assumptions.

Run: python -m unittest discover -s tests -v

Limitations: the oracle's phase model is a proposed independent
specification of synthetic source semantics; it is not an official
interpreter preset. Parsing and operation reversal classifications still
need independent spec fixtures. Empty code spaces remain out of scope.
No compact construction has been implemented. Fuzzing, source provenance,
a complete seam/border composition proof, and all-program equivalence
are still pending.
