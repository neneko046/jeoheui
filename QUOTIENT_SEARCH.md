# Passive search: quarter-turn quotient

The original passive tile has 132 reachable physical positions, including
eight computational placeholders. Merely relocating every reachable
vertex into 11x11 is impossible: at least 11 positions must disappear,
or 12 in a quarter-turn symmetric tile with an unused center. This is
not a lower bound on other embeddings; routing may be shortened or
merged.

passive_quotient.py searches the narrower class of quarter-turn symmetric
tiles directly, rather than encoding all four rotated copies. An 11x11
tile has only 30 noncentral orbit representatives. Roles are factored
into a three-bit kind and a two-bit direction, with direction rotations
represented as modular additions. Each representative also has a
three-bit movement. Exactly two operation orbits are required. Optional
predecessor constraints remove gratuitous roots. All ports remain
symbolic unless --ports is given.

Default solving is rank-free: follow all 20 required traces, block each
reachable cycle using its selected cell kinds and movements, and solve
incrementally. The --ranks option uses decreasing ranks instead.
Every noncyclic result is independently verified with passive_search.py
and its three reflection derivatives. A successful result does not yet
establish feasibility of the remaining tiles or both border variants.

Run:

    python passive_quotient.py --reference
    python passive_quotient.py --reference --ranks
    python passive_quotient.py --size 11 --border --timeout 600000
    python passive_quotient.py --size 11 --ranks --timeout 600000

--guided 1 pins the speed-one operation directly at its entry, pointing
left in the canonical downward direction, as in the reference.
--guided 2 additionally pins the speed-two operation at row 2 of its
entry lane, also pointing left. These are optional topology hypotheses,
not necessary constraints. --no-predecessors disables predecessor
pruning. --seed changes the Z3 random seed. --border remains the same
sufficient heuristic as in the earlier search; it is not a joint border
solver.

Local experiments (native libz3, 15-second per-attempt budget; the
Python wrapper is checked separately by CI):

- Unfactored quarter-turn quotient with lazy cycles, border heuristic:
  UNKNOWN after 210 solver checks.
- Unfactored quotient without border heuristic: UNKNOWN after 259 checks.
- Factored quotient, lazy cycles, border heuristic: UNKNOWN after 246 checks.
- Factored quotient with ranks, with/without border heuristic: UNKNOWN.
- Factored quotient with reference-guided operation placements: UNKNOWN,
  with ranks and with lazy cycles.
- Factored quotient pinned to the original 12x12 tile: SAT, both modes
  (approximately 0.11 s ranked and 0.06 s rank-free locally).

These are bounded exploratory results, not benchmark-quality timing
comparisons. Several attempts ran concurrently. No 11x11 tile has
been found. A timeout says nothing about existence. Even UNSAT in
this quotient would exclude only the selected symmetric search class.

Next: stronger propagation at the per-role path/tree level, and
reference-topology contraction without preserving exact physical
vertex positions. An asymmetric interface remains to be implemented.
