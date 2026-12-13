"""Build the original 12x12 templates from rotated 6x6 quadrants."""

from ._types import Overshoot


def _rotate(grid: list[str], turns: int = 1) -> list[str]:
    mapping = (13, 1, 17, 3, 8, 5, 12, 7, 0, 9, 10, 11, 2, 4, 14, 15, 16, 6, 20, 19, 18)

    def rotate_char(char: str) -> str:
        code = ord(char)
        if 0xAC00 <= code <= 0xD7A3:
            vowel = (code - 0xAC00) // 28 % 21
            return chr(code + 28 * (mapping[vowel] - vowel))
        return char

    for _ in range(turns):
        grid = ["".join(map(rotate_char, column)) for column in zip(*grid[::-1])]
    return grid


def _join(left: list[str], right: list[str]) -> list[str]:
    return [a + b for a, b in zip(left, right)]


def _combine(*parts: list[str]) -> list[str]:
    a, b, c, d = (_rotate(part, i) for i, part in enumerate(parts))
    return _join(a, b) + _join(d, c)


branch = [
    "ㅇ야ㅇ아유유",
    "ㅇㅇㅇㅇ야ㅇ",
    "ㅇㅇㅇ유유여",
    "어ㅇ여어요여",
    "ㅇㅇㅇ유아우",
    "ㅇ우어처요여",
]

speed_one = [
    "ㅇ야ㅇ아유유",
    "어어ㅇ여ㅇ여",
    "ㅇㅇㅇ유유여",
    "어요여어ㅇ여",
    "ㅇㅇㅇ유아우",
    "ㅇ요ㅇㅇㅇ우",
]

speed_two = [
    "ㅇ야ㅇ아유유",
    "ㅇ유ㅇ여ㅇ여",
    "ㅇㅇㅇ유유여",
    "어유여어ㅇ여",
    "ㅇㅇㅇ유아우",
    "어어ㅇㅇㅇ우",
]

pass_ = [
    "유처우유ㅇ유",
    "어어야여야여",
    "아유유처야유",
    "어요여유여여",
    "ㅇ유아유ㅇ유",
    "어요여어요어",
]

nop = [
    "ㅇ유ㅇ유ㅇ유",
    "어어ㅇ여ㅇ여",
    "ㅇ유ㅇ유ㅇ유",
    "어유여여ㅇ여",
    "ㅇ유ㅇ유ㅇ유",
    "어어요어ㅇ여",
]

nop_ignored = [
    "ㅇ유ㅇ유ㅇ유",
    "어어ㅇ여ㅇ여",
    "ㅇ유ㅇ유ㅇ유",
    "어어ㅇ여ㅇ여",
    "ㅇ유ㅇ유ㅇ유",
    "어어ㅇ여ㅇ여",
]

reflect = [row.replace("처", "차") for row in pass_]

template_a = _combine(speed_one, speed_one, speed_one, branch)
template_ya = _combine(speed_two, speed_two, speed_two, branch)
template_eo = _combine(speed_one, branch, speed_one, speed_one)
template_yeo = _combine(speed_two, branch, speed_two, speed_two)
template_o = _combine(speed_one, speed_one, branch, speed_one)
template_yo = _combine(speed_two, speed_two, branch, speed_two)
template_u = _combine(branch, speed_one, speed_one, speed_one)
template_yu = _combine(branch, speed_two, speed_two, speed_two)
template_eu = _combine(reflect, pass_, reflect, pass_)
template_ui = _combine(reflect, reflect, reflect, reflect)
template_i = _combine(pass_, reflect, pass_, reflect)
template_default = _combine(pass_, pass_, pass_, pass_)
template_nop = _combine(nop, nop, nop, nop)
template_nop_ignored_h = _combine(nop_ignored, nop, nop_ignored, nop)
template_nop_ignored_v = _combine(nop, nop_ignored, nop, nop_ignored)
template_nop_ignored = _combine(nop_ignored, nop_ignored, nop_ignored, nop_ignored)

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

template_border_intersection = ["아"]
border = ["아우ㅇ우ㅇ여"]
border_naive = ["아우ㅇ우ㅇ우"]
template_border_top = _join(border, _rotate(border, 2))
template_border_left = _rotate(template_border_top)
template_border_top_naive = _join(border_naive, _rotate(border_naive, 2))
template_border_left_naive = _rotate(template_border_top_naive)


def borders(
    width: int, overshoot: Overshoot
) -> tuple[list[str], list[str], list[str], list[str]]:
    if overshoot == "modulo":
        top, left = template_border_top_naive, template_border_left_naive
    else:
        top, left = template_border_top, template_border_left

    top = [a + b * width for a, b in zip(template_border_intersection, top)]
    return top, [], left, [""] * len(left)
