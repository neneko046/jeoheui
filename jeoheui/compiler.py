"""Spatial normalization of Aheui programs."""

from . import template12, template9


def _borders(templates, width, modulo):
    if templates is template9:
        suffix = "_naive" if modulo else ""
        first = getattr(templates, "border_first" + suffix)
        repeat = getattr(templates, "border_repeat" + suffix)
        left = getattr(templates, "border_left" + suffix)
        right = getattr(templates, "border_right" + suffix)
        border = [a + b * (width - 1) + "ㅇㅇ"
                  for a, b in zip(first, repeat)]
        return border[:2], border[2:], left, right

    top = templates.template_border_top_naive if modulo else templates.template_border_top
    left = templates.template_border_left_naive if modulo else templates.template_border_left
    top = [a + b * width for a, b in zip(templates.template_border_intersection, top)]
    return top, [], left, [""] * len(left)


def normalize(source: str, *, tile_size: int = 9,
              horizontal: str = "row", vertical: str = "column",
              overshoot: str = "edge", filler: str = "ㅇ") -> str:
    """Normalize Aheui source using the selected source grid semantics.

    Horizontal bounds are row-local or rectangular; vertical bounds are
    column-local or rectangular. Overshoot wraps to the opposite edge
    or preserves the excess distance modulo the extent.
    """
    if tile_size not in (9, 12):
        raise ValueError("tile_size must be 9 or 12")
    if horizontal not in ("row", "rectangular"):
        raise ValueError("horizontal must be row or rectangular")
    if vertical not in ("column", "rectangular"):
        raise ValueError("vertical must be column or rectangular")
    if overshoot not in ("edge", "modulo"):
        raise ValueError("overshoot must be edge or modulo")
    if len(filler) != 1 or filler in "\r\n":
        raise ValueError("filler must be one non-newline character")

    templates = template9 if tile_size == 9 else template12
    rows = source.replace("\r\n", "\n").replace("\r", "\n").removesuffix("\n").split("\n")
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
    border_top, border_bottom, left, right = _borders(
        templates, width, overshoot == "modulo")
    output = [row.translate(marker) for row in border_top]

    for r, row in enumerate(rows):
        tiles = []
        for c in range(width):
            if c < len(row) and 0xAC00 <= ord(row[c]) <= 0xD7A3:
                code = ord(row[c])
                vowel = (code - 0xAC00) // 28 % 21
                consonants = code - vowel * 28
                translation = dict(marker)
                translation.update({
                    ord("차"): consonants,
                    ord("처"): consonants + 4 * 28,
                    ord("초"): consonants + 8 * 28,
                    ord("추"): consonants + 13 * 28,
                })
                tile = templates.hangul_templates[vowel]
            else:
                translation = marker
                counted_h = not empty and (horizontal == "rectangular" or c < len(row))
                counted_v = not empty and (vertical == "rectangular" or top[c] <= r <= bottom[c])
                tile = padding[counted_h, counted_v]
            tiles.append([line.translate(translation) for line in tile])
        for i, parts in enumerate(zip(*tiles)):
            output.append(left[i].translate(marker) + "".join(parts) + right[i].translate(marker))

    output.extend(row.translate(marker) for row in border_bottom)
    return "\n".join(output) + "\n"
