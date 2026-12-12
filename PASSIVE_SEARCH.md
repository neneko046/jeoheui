# Passive template synthesis

The compact construction bottleneck is a single passive tile. Its
three reflection variants use exactly the same routing: reverse the
operation placeholders associated with the affected logical directions.

The search has three shared symbolic port offsets, with rotationally
symmetric interfaces and six distinct lanes per side. Internal routing
is not required to be symmetric unless --symmetric-routing is given.

Each cell has a five-bit role, three-bit movement, and an unsigned rank.
Roles are filler, eight pre-operation states, eight operation states,
and twelve exit destinations. Pre-operation paths can reach only their
own operation; the two unit-speed operation successors lead to the
appropriate post-operation roles. Post-operation and bypass paths can
merge only when they have the same destination. Strictly decreasing
ranks on routing edges prevent cycles. Double-speed seam crossings from
the penultimate cell are allowed; jumps over the adjacent tile's first
row/column are not.

An independent walker checks all 20 entry/outcome traces, and derives
and checks the three reflection variants after every successful solve.
The solver does not enumerate port configurations externally.

Install and run:

    python -m pip install -r requirements-search.txt
    python passive_search.py --reference
    python passive_search.py --size 11 --border --timeout 60000
    python passive_search.py --size 11 --timeout 120000
    python passive_search.py --size 11 --symmetric-routing --timeout 60000

The --border switch restricts E1 to offset 1 and E2/S2 to offsets at
distance one or two, allowing a direct startup and a direct tangential
phase-reset hop on a one-cell perimeter. This is a sufficient geometric
candidate condition, not an exhaustive border synthesis or verification.
Both border variants still need to be assembled and checked.

Use --emit FILE to generate standalone SMT-LIB constraints without
installing the Python Z3 package (append a check-sat command in a
standalone SMT solver). --ports fixes the offsets for diagnostics.
Exit statuses: 0 SAT, 1 UNSAT, 2 UNKNOWN. An UNSAT result applies only
to the selected search restrictions; UNKNOWN is not an impossibility
result. There is not yet an unrestricted asymmetric-interface encoding.

Initial local experiment used the native Z3 library (Python z3-solver
was unavailable): the pinned original 12x12 passive tile was SAT and
the independent walker accepted it. The 11x11 search with --border,
symmetric variable ports and unrestricted internal routing returned
UNKNOWN after a 20-second timeout. No compact tile was found.
The Python wrapper and CI test are separate from that native-library
experiment and must be checked in CI or with z3-solver installed.

A found passive tile is not yet a full construction: the other twelve
tile types and both borders must fit its interface and pass independent
verification. Future work includes asymmetric port variables, stronger
routing propagation, joint border constraints, and alternative encodings.
