# Continued 17x17 search: round two

No smaller compiler is established. The previous weighted-certificate
CI passed on both Python versions.

Four 12-second independent bound searches (elite pool 80, cutoff
min(300,best+5)) starting from the earlier 101/102, near17, route17,
and free17 layouts produced:

| Seed | Valid terminal layouts | Free bound | Obstacle-aware bound | Integer congestion certificate |
|---|---:|---:|---:|---:|
| 201 | 6502 | 271 | 275 | 289.469558 |
| 202 | 7186 | 275 | 276 | 289.202681 |
| 203 | 6477 | 275 | 276 | 289.551122 |
| 204 | 7210 | 272 | 274 | 289.018241 |

Counts include repeats. Each certificate exceeds capacity 289 and was
recomputed with scale 1,000,000. The 204 layout and price vector are
retained in supertile_weighted_round2.json. The others are local
experimental results, not all stored in this commit. The best
unweighted bound is now 274, down from 279; these are still not valid
routings. A merge-tree rip-up/reroute prototype gave best scores
(31,282), (33,287), (38,289), (43,284) for the four layouts. It had
many restarts due to repeated lifted residues. None improves the
earlier anchor-retaining 19-overlap result. These are heuristic
scores, not impossibility proofs.

A fixed-price search used each rejected layout's price vector to
rank new terminal positions. Four 12-second runs did not find a
layout surviving freshly optimized prices. One new layout (priced203)
had fixed-price objective 278.724094399, free bound 271, independent
obstacle-aware bound 276, and newly optimized integer certificate
289.439930. Its certificate is saved too. A single old price field
is not a reliable objective for different terminal layouts.

## Independently replaceable rectangular regions

A 17x17 period can be partitioned into four regions with dimensions
8x8, 8x9, 9x8, 9x9. Assign every region independent incoming
two-lane ports. Each outgoing direction uses the adjacent region's
ports, allowing asymmetric interfaces. Each region has eight operation
sites, with optional pre-operation paths. The search does not share
physical routing cells across region boundaries.

A corrected four-seed 12-second layout search found two layouts
with valid finite terminals. Seed 312 had best per-region bounds:

| Region | Capacity | Independent bound |
|---|---:|---:|
| 8x8 | 64 | 74 |
| 8x9 | 72 | 73 |
| 9x8 | 72 | 72 |
| 9x9 | 81 | 79 |

The sum is 298 and the sum of per-region capacity excesses is 11.
The saved case and independent Python bound checker reproduce
these numbers. They reject only this fixed partition's terminal
layout. The initial search mistakenly rewarded unreachable
networks; its scores were discarded. The later routing search also
had a compile-time include issue, fixed before the reported runs.

The alternating bound model is useful because distinct independently
replaceable regions could support a full compiler if feasible. A
general irregular partition remains open, as does the anchor-free
all-passive model. No claim that 17x17 is impossible follows.

## Reproduce saved evidence

    python -m research.supertile_alternating_bound
    python -m unittest discover -s tests -p test_supertile_round2.py -v
    g++ -O3 -std=c++17 research/supertile_elite_search.cpp -o elite_search

The retained search program accepts the same input as the prior bound
search and additionally exports its elite pool. The price optimization,
fixed-price placement, and alternating search prototypes were local
experiments; this commit retains the checkable representative results
rather than their full implementation. No existing compiler is modified.
