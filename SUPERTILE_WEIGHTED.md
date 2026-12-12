# Congestion-priced fixed-layout certificates

The 17x17 anchor-free passive relaxation still has no valid witness.
This round improved the *independent* obstacle-aware bound below capacity
and then rejected both fixed layouts with congestion prices.

## Local experiments

Two concurrent 12-second runs of the obstacle-aware layout search,
starting with near17, route17, free17 from the previous saved cases:

| Seed | Trials | Valid terminals | Bound evaluations | Free bound | Obstacle-aware bound |
|---|---:|---:|---:|---:|---:|
| 101 | 3549 | 2268 | 2268 | 280 | 285 |
| 102 | 4278 | 2766 | 2747 | 278 | 279 |

The search uses a dynamic total cutoff and exact lifted BFS distances
within the implied per-network budget. It ranks an elite pool of 40
layouts by the obstacle-aware sum, not only the free bound. Both new
layouts have theoretical slack under the 289-cell capacity.

Independent trees can overlap. Adding a nonnegative price to each
physical routing cell penalizes such competition. For a fixed layout
let w(x)=scale+price(x), with a price constant on each periodic residue.
For network j take the minimum weighted tree cost L_j, relaxed to
allow inter-network overlap. For any feasible disjoint routing with
at most 289 cells, its scaled cell count is at least

    32*scale + sum(L_j) - sum(price(x) for non-operation cells x).

This follows because each non-operation residue is used at most once
in the physical periodic block. Dijkstra distances charge source cells
on forward edges and predecessor cells on reversed edges; minimizing
the sum of two root-to-merge distances and one merge-to-target
distance is a lower bound on the cost of a valid merge tree. The
target operation is excluded from routing cost. All feasible trees
are included in a lifted box of radius twice the network's free lower
bound plus global slack (the radius is 2*(low+slack)). The box is
a capacity-conditioned relaxation, not a claim about larger solutions.

A local floating-point price update used four iterations after the
zero-price initial state to find rejection prices for both layouts.
Rounding to thousandths and independently recomputing in Python with
integer Dijkstra arithmetic gives:

| Seed | Zero-price bound | Congestion certificate | Capacity |
|---|---:|---:|---:|
| 101 | 285 | 289.368 | 289 |
| 102 | 279 | 289.395 | 289 |

Thus neither fixed layout can fit. This does not exclude other 17x17
layouts. The price vector is a checkable certificate, not a claim
that the unrestricted 17x17 problem has been solved. The exact
checker and prices were run locally. No mixed-instruction construction
or new compiler backend has been produced.

## Reproduce

    python -m research.supertile_weighted
    python -m unittest discover -s tests -p test_supertile_weighted.py -v
    g++ -O3 -std=c++17 research/supertile_bound_search.cpp -o bound_search

Generate the initial operation pairs from the previous saved data:

    python -c 'import json; d=json.load(open("research/supertile_relaxed_cases.json")); [print(*p) for k in ("near17","route17","free17") for p in d[k]["ops"]]' > ops.txt
    ./bound_search 101 12 < ops.txt
    ./bound_search 102 12 < ops.txt

Time-bounded searches may explore different numbers of layouts.
The price optimization prototype is not required to reproduce the
certificates; its output (the integer prices) is saved in JSON.
Next steps: incorporate congestion-aware ranking into the terminal
search and retain independently replaceable regions or anchors
needed for arbitrary mixed instructions. The anchor-free relaxation
is not sufficient to establish compiler correctness.
