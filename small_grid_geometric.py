"""Analytic cell-count bounds for a uniform passive interface.

See SMALL_GRID_GEOMETRIC.md for the proof and exact assumptions.
No heuristic terminal search or solver is required.
"""


def e1_min(length):
    """Normal E1 path: displacement length, one unit-speed operation."""
    if length < 2:
        raise ValueError("tile dimensions must be at least two")
    return (length + 2) // 2


def speed2_pair_min(length):
    """Disjoint normal E2/B paths exchanging their entry lane/depth."""
    if length < 2:
        raise ValueError("tile dimensions must be at least two")
    return length + (3 if length % 2 == 0 else 2)


def normal_min(height, width):
    return 2 * sum(e1_min(n) + speed2_pair_min(n) for n in (height, width))


def passive_min(height, width):
    """At least one extra E1/reversal cell per opposite-direction pair."""
    return normal_min(height, width) + 2


def excluded(height, width):
    return passive_min(height, width) > height * width


if __name__ == "__main__":
    print("shape capacity lower-bound slack")
    for h, w in ((8,8), (7,9), (7,10), (8,9), (8,10),
                 (9,9), (9,10), (9,11), (10,10), (11,11), (12,12)):
        bound = passive_min(h,w)
        print("%dx%d %d %d %+d" % (h,w,h*w,bound,h*w-bound))
