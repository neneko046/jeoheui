"""9x9 tiles with a shared operation for absolute directions."""

from ._types import Border, Overshoot

template_default = [
    "유처오유처아요우어",
    "야여차야유야요야추",
    "유아요야ㅇ유요어우",
    "유요여여유여요여어",
    "유요오여여유여요여",
    "여여추여유여요여초",
    "아유야요야유야요우",
    "야야요야유야요야야",
    "ㅇ우차요유어차요ㅇ",
]

# All executing entries converge at (4, 2); the four skip lanes
# bypass the operation. The normal and reversed outcomes leave through
# (5, 2) and (3, 2), in either order.
_absolute_core = [
    "야아야ㅇ유ㅇㅇㅇㅇ",
    "오ㅇㅇㅇ유ㅇ요ㅇ우",
    "ㅇㅇㅇㅇ유ㅇ여ㅇ여",
    "ㅇㅇㅇㅇ유ㅇ요ㅇㅇ",
    "ㅇㅇㅇㅇ여ㅇ요ㅇㅇ",
    "ㅇ여ㅇ여유여요여우",
    "ㅇㅇ요ㅇㅇㅇ요ㅇ여",
    "야야오야유야요야ㅇ",
    "ㅇㅇ오ㅇㅇㅇ요ㅇㅇ",
]

_moves = dict(
    zip(
        "아야어여오요우유",
        ((0, 1), (0, 2), (0, -1), (0, -2), (-1, 0), (-2, 0), (1, 0), (2, 0)),
    )
)


def _absolute_pair(operation: str, down: str, up: str) -> tuple[list[str], list[str]]:
    grid = [list(row) for row in _absolute_core]
    for r, path in ((5, down), (3, up)):
        c = 2
        for char in path:
            grid[r][c] = char
            dr, dc = _moves[char]
            r, c = r + dr, c + dc

    # Reversing the operation swaps the two logical output directions.
    grid[4][2] = operation
    forward = ["".join(row) for row in grid]
    grid[4][2] = {"추": "초", "초": "추"}[operation]
    return forward, ["".join(row) for row in grid]


template_u, template_o = _absolute_pair("추", "여우아유우", "요요")
template_yu, template_yo = _absolute_pair("추", "여우아야아유유", "요아오야아요")
template_a, template_eo = _absolute_pair("추", "여요아야요야야야", "요어여")
template_ya, template_yeo = _absolute_pair("초", "여여", "아야야우유유아오야")

# A counted no-op has the same normal routes as a passive operation.
template_nop = [
    row.translate(str.maketrans("차처초추", "아어오우")) for row in template_default
]
template_nop[0] = template_nop[0][:5] + "ㅇ요ㅇㅇ"  # Reverse-only cells.

template_nop_ignored = [
    "유어유어유여요여어",
    "유여요야유야요야오",
    "유오어유유여요여어",
    "아야요요아우요어오",
    "유우오여우유요오ㅇ",
    "여여여어유여오여요",
    "유야요아야유야요우",
    "야오아야유야요야야",
    "아우요ㅇ유어아요ㅇ",
]

template_nop_ignored_h = [
    "야유아야유야요우ㅇ",
    "오여요ㅇ유ㅇ요야유",
    "유어오ㅇ유ㅇ요ㅇㅇ",
    "ㅇ요ㅇ여유여요여어",
    "유우요여유여요여어",
    "여여여어유여요여오",
    "유야요야유야요아우",
    "야오아야유야요야야",
    "아우요ㅇ유ㅇ요ㅇㅇ",
]

template_nop_ignored_v = [
    "야유아야유야요우ㅇ",
    "오여요우어아요야우",
    "ㅇ유오유유오요우어",
    "야요야여야여야여우",
    "오유요유유요요ㅇ유",
    "여여여여여여여여여",
    "요유요유우요요ㅇ우",
    "오야ㅇ야유야오야야",
    "ㅇ우요아유요어ㅇㅇ",
]


def _reflect(positions: tuple[tuple[int, int], ...]) -> list[str]:
    grid = [list(row) for row in template_default]
    reverse = str.maketrans("차처초추", "처차추초")
    for r, c in positions:
        grid[r][c] = grid[r][c].translate(reverse)
    return ["".join(row) for row in grid]


_vertical = ((0, 1), (0, 4), (8, 2), (8, 6))
_horizontal = ((1, 2), (5, 2), (1, 8), (5, 8))
template_eu = _reflect(_vertical)
template_i = _reflect(_horizontal)
template_ui = _reflect(_vertical + _horizontal)

hangul_templates = [
    template_a,
    template_default,
    template_ya,
    template_default,
    template_eo,
    template_default,
    template_yeo,
    template_default,
    template_o,
    template_default,
    template_default,
    template_default,
    template_yo,
    template_u,
    template_default,
    template_default,
    template_default,
    template_yu,
    template_eu,
    template_ui,
    template_i,
]

# Startup joins the first repeated strip at its downward entry.
border_prefix = ["아야", "ㅇㅇ", "ㅇㅇ", "ㅇㅇ"]

border_repeat = [
    "ㅇ유오ㅇ유ㅇ오ㅇㅇ",
    "ㅇㅇ오ㅇㅇㅇ오ㅇㅇ",
    "ㅇ우ㅇㅇ우ㅇㅇㅇㅇ",
    "ㅇ우요ㅇ우ㅇ요ㅇㅇ",
]

border_left = [
    "ㅇㅇ",
    "야유",
    "오ㅇ",
    "어어",
    "ㅇㅇ",
    "어어",
    "ㅇㅇ",
    "야ㅇ",
    "ㅇㅇ",
]

border_right = [
    "ㅇㅇ",
    "우여",
    "아아",
    "ㅇ요",
    "ㅇㅇ",
    "ㅇ여",
    "ㅇㅇ",
    "아아",
    "ㅇㅇ",
]

border_repeat_naive = [
    "ㅇ유오우유어야오오",
    "ㅇㅇ오아유ㅇ아오ㅇ",
    "ㅇ우ㅇㅇ아우요ㅇ여",
    "ㅇ우요우어우요어오",
]

border_left_naive = [
    "어어",
    "야오",
    "오ㅇ",
    "어ㅇ",
    "어어",
    "요오",
    "아우",
    "야야",
    "오ㅇ",
]

border_right_naive = [
    "ㅇ우",
    "우여",
    "아아",
    "유어",
    "ㅇ우",
    "여여",
    "ㅇ아",
    "우오",
    "아아",
]


def _border(repeat: list[str], left: list[str], right: list[str]) -> Border:
    return Border(
        top_left=border_prefix[:2],
        top=repeat[:2],
        top_right=["ㅇㅇ", "ㅇㅇ"],
        left=left,
        right=right,
        bottom_left=border_prefix[2:],
        bottom=repeat[2:],
        bottom_right=["ㅇㅇ", "ㅇㅇ"],
    )


borders: dict[Overshoot, Border] = {
    "edge": _border(border_repeat, border_left, border_right),
    "modulo": _border(border_repeat_naive, border_left_naive, border_right_naive),
}
