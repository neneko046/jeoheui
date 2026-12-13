"""Asymmetric 9x9 routing patterns and their reflected variants."""

# The absolute-direction and padding patterns have independent routes.
# Only the operation direction changes for the three reflection vowels.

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

template_u = [
    "유처오어차아유유어",
    "야ㅇ추ㅇ유ㅇ요ㅇ추",
    "유ㅇ유요ㅇ여야여유",
    "ㅇㅇㅇㅇ유ㅇ요ㅇㅇ",
    "유ㅇ여ㅇ여요여아여",
    "야여초여유여요여초",
    "아유야ㅇ야요어요여",
    "요야ㅇ야유야요야ㅇ",
    "ㅇ우처야ㅇ요차요ㅇ",
]

template_yu = [
    "유차아유처아요유어",
    "야ㅇ초ㅇ유ㅇ요ㅇ초",
    "야ㅇ야유야여요여여",
    "ㅇㅇㅇㅇ유ㅇ요ㅇㅇ",
    "야ㅇ요아유아요요어",
    "야여추여유여요여초",
    "요ㅇ야ㅇ유요요요여",
    "요야ㅇ야유야요야ㅇ",
    "요어차아유요차요ㅇ",
]

template_a = [
    "유차아유처아유우어",
    "야여초ㅇ유ㅇ요야초",
    "야오어야여야여오여",
    "ㅇㅇㅇㅇ유ㅇ요ㅇㅇ",
    "ㅇ요요ㅇ아야요요어",
    "ㅇ여추여유여요여초",
    "ㅇ요야ㅇ요아요요여",
    "야야요야유야요야ㅇ",
    "ㅇ요차아요요차요ㅇ",
]

template_ya = [
    "유차아유처유어ㅇ여",
    "야ㅇ초ㅇ유ㅇ요ㅇ추",
    "유ㅇ야유유어ㅇ유어",
    "ㅇㅇㅇㅇ유ㅇ요ㅇㅇ",
    "우ㅇ여유여ㅇㅇ유요",
    "여여추여유여요여초",
    "요ㅇ아야요야여유여",
    "야야요야유야요야야",
    "요어차요요어차아오",
]

template_o = [
    "유차오어처아유ㅇ여",
    "야ㅇ초ㅇ유ㅇ요ㅇ추",
    "아유유요ㅇㅇ유ㅇ유",
    "ㅇㅇㅇㅇ유ㅇ요ㅇㅇ",
    "ㅇ유어요여여여여어",
    "야여추여유여요여초",
    "ㅇ유아요야ㅇ요요여",
    "요야ㅇ야유야요야ㅇ",
    "ㅇ우차요요어차요ㅇ",
]

template_yo = [
    "유차아유처유요여어",
    "야ㅇ초ㅇ유ㅇ요ㅇ추",
    "야ㅇ유아야유요ㅇ유",
    "ㅇㅇㅇㅇ유ㅇ요ㅇㅇ",
    "ㅇ아야요유어ㅇ유어",
    "ㅇ여추여유여요여초",
    "ㅇ요아요유여여여여",
    "야야요야유야요야ㅇ",
    "ㅇ요차요유어차요ㅇ",
]

template_eo = [
    "유처아우차유ㅇ우어",
    "야여추야유야요야추",
    "아오아여ㅇ여ㅇ여어",
    "ㅇㅇㅇ요유ㅇ요ㅇㅇ",
    "요야아오ㅇ여ㅇ요요",
    "ㅇ여추여유여요여초",
    "요요여어ㅇ요어요여",
    "야야요야유야요야ㅇ",
    "ㅇ요차요ㅇ요차요ㅇ",
]

template_yeo = [
    "유차아유처아유ㅇ여",
    "야ㅇ초ㅇ유ㅇ요ㅇ추",
    "야ㅇ유우유여여여유",
    "유ㅇ여어유ㅇ요ㅇㅇ",
    "ㅇ아야요유ㅇㅇ요어",
    "여여추여유여요여초",
    "ㅇ요아요야ㅇ야요우",
    "야야요야유야요야야",
    "ㅇ요차요요어차요ㅇ",
]

template_nop = [
    "ㅇ유오ㅇ아유요어ㅇ",
    "야여아야유야요야유",
    "ㅇ유요ㅇㅇ유ㅇ요ㅇ",
    "ㅇ요오여유여요여어",
    "우유여ㅇ여유여요여",
    "여여요여유여요여오",
    "야유아유유어아요ㅇ",
    "오야요야유야요야야",
    "ㅇ우오야유야요아오",
]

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

def _reflect(positions):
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

border_first = [
    "야ㅇ아우오ㅇ유ㅇ오ㅇㅇ",
    "ㅇㅇㅇ우오ㅇㅇㅇ오ㅇㅇ",
    "ㅇㅇㅇ우ㅇㅇ우ㅇㅇㅇㅇ",
    "ㅇㅇㅇ우요ㅇ우ㅇ요ㅇㅇ",
]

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

border_first_naive = [
    "야ㅇ아우오아유우아오오",
    "ㅇㅇㅇ우오ㅇ유어야ㅇ오",
    "ㅇㅇㅇ우ㅇ우어ㅇ요어ㅇ",
    "ㅇㅇㅇ우요우아우요오여",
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

