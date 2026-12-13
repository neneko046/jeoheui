"""Spatial normalization of Aheui programs."""

from . import template9, template12
from ._types import Construction, Horizontal, Overshoot, Vertical


def compile(
    source: str,
    *,
    construction: Construction = "9x9",
    horizontal: Horizontal = "row",
    vertical: Vertical = "column",
    overshoot: Overshoot = "edge",
    filler: str = "ㅇ",
) -> str:
    """Normalize Aheui source using the selected source grid semantics.

    Horizontal bounds are row-local or rectangular; vertical bounds are
    column-local or rectangular. Overshoot wraps to the opposite edge
    or preserves the excess distance modulo the extent.
    """
    if construction not in ("9x9", "12x12"):
        raise ValueError("construction must be 9x9 or 12x12")
    if horizontal not in ("row", "rectangular"):
        raise ValueError("horizontal must be row or rectangular")
    if vertical not in ("column", "rectangular"):
        raise ValueError("vertical must be column or rectangular")
    if overshoot not in ("edge", "modulo"):
        raise ValueError("overshoot must be edge or modulo")
    if len(filler) != 1 or filler in "\r\n":
        raise ValueError("filler must be one non-newline character")

    templates = template9 if construction == "9x9" else template12
    rows = (
        source.replace("\r\n", "\n").replace("\r", "\n").removesuffix("\n").split("\n")
    )
    width = max(map(len, rows))
    empty = width == 0
    width = max(1, width)
    top, bottom = [len(rows)] * width, [-1] * width
    for r, row in enumerate(rows):
        for c in range(len(row)):
            top[c] = min(top[c], r)
            bottom[c] = r

    padding = {
        (True, True): templates.template_nop,
        (False, True): templates.template_nop_ignored_h,
        (True, False): templates.template_nop_ignored_v,
        (False, False): templates.template_nop_ignored,
    }
    marker = {ord("ㅇ"): ord(filler)}
    border = templates.borders[overshoot]
    output = [
        (a + b * width + c).translate(marker)
        for a, b, c in zip(border.top_left, border.top, border.top_right)
    ]

    for r, row in enumerate(rows):
        tiles: list[list[str]] = []
        for c in range(width):
            if c < len(row) and 0xAC00 <= ord(row[c]) <= 0xD7A3:
                code = ord(row[c])
                vowel = (code - 0xAC00) // 28 % 21
                consonants = code - vowel * 28
                translation = dict(marker)
                translation.update(
                    {
                        ord("차"): consonants,
                        ord("처"): consonants + 4 * 28,
                        ord("초"): consonants + 8 * 28,
                        ord("추"): consonants + 13 * 28,
                    }
                )
                tile = templates.hangul_templates[vowel]
            else:
                translation = marker
                counted_h = not empty and (horizontal == "rectangular" or c < len(row))
                counted_v = not empty and (
                    vertical == "rectangular" or top[c] <= r <= bottom[c]
                )
                tile = padding[counted_h, counted_v]
            tiles.append([line.translate(translation) for line in tile])
        for i, parts in enumerate(zip(*tiles)):
            output.append(
                border.left[i].translate(marker)
                + "".join(parts)
                + border.right[i].translate(marker)
            )

    output.extend(
        (a + b * width + c).translate(marker)
        for a, b, c in zip(border.bottom_left, border.bottom, border.bottom_right)
    )
    return "\n".join(output) + "\n"
