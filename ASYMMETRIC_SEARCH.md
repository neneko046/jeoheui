# Asymmetric passive routing

Keep the symmetric seam interface but represent all 20 routing networks
independently. The eight operation locations and directions may differ
between quadrants. The center cell is available. Conflicts are now
counted per physical cell rather than per rotation orbit.

passive_asymmetric.py supports negotiated congestion routing seeded with
the previous promising operation layouts. It can also expand the actual
five-network witness produced by passive_topology.py, then rip up and
reroute its rotated copies independently. Every zero-conflict result
must pass the passive and all three reflection contracts.

Exact local repair uses the original unrestricted physical-cell encoding.
Freeze the role and movement of every cell outside a Manhattan-radius
neighborhood of the conflicts, including filler. Inside the neighborhood
the solver may change routing or operations. UNSAT applies only to the
frozen constraints; widening a neighborhood is a different problem.

    python passive_asymmetric.py --seed 0 --seconds 60 > candidate.json
    python passive_asymmetric.py --repair candidate.json --radius 4 --timeout 60000

To start from the previous search's actual five-network witness:

    python passive_topology.py --seed 0 --seconds 30 > quotient.json
    python passive_asymmetric.py --initial quotient.json --seconds 60

Local exploratory runs of the equivalent routing prototype (12 seconds
per seed, four concurrent processes) all reached two conflicts. Trials:
107, 104, 106, 109. Three reached 118 cell assignments including operations;
the fourth reached 120. These runs used the two recurring terminal
placements as starting hypotheses, not the saved quotient paths.

For the three 118-assignment candidates, the conflicts were (4,1) and
(6,9). For the 120-assignment candidate they were (7,1) and (6,9);
that candidate used the center. Exact native-Z3 local repair of all four
candidates at radius 3 returned UNSAT (under one second each).
At radius 4 one was UNSAT (6.3 s) and three timed out (12 s).
No compact tile found. The committed Python wrapper has separate
regression tests; the timed runs used a local native-Z3 prototype.

These experiments do not rule out other terminal layouts, asymmetric
ports, alternative seam interfaces, or larger repair neighborhoods.
