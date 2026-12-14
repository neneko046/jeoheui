import unittest
from itertools import product

from graph import ABSOLUTE, NOP, decompose

from jeoheui import template9

DIRECTIONS = ((1, 0), (0, 1), (-1, 0), (0, -1))
LANES = ((1, 4), (1, 7), (2, 6), (1, 5))

# Ports are (direction, phase): unit, double execute, or double skip.
Port = tuple[int, int]


def entry(port: Port) -> tuple[int, int]:
    direction, phase = port
    lane = LANES[direction][phase != 0]
    depth = int(phase == 2)
    return ((depth, lane), (lane, depth), (8 - depth, lane), (lane, 8 - depth))[
        direction
    ]


class Template9Tests(unittest.TestCase):
    def assert_route(
        self,
        tile: list[str],
        incoming: Port,
        outgoing: Port,
        *,
        executes: bool,
        reverse: bool = False,
    ) -> set[tuple[int, int]]:
        r, c = entry(incoming)
        seen: set[tuple[int, int]] = set()
        operations = 0
        dr, dc = 0, 0
        while 0 <= r < 9 and 0 <= c < 9:
            self.assertNotIn((r, c), seen)
            seen.add((r, c))
            ins = decompose(tile[r][c])
            self.assertIsNotNone(ins)
            assert ins is not None
            initial, vowel, _ = ins
            dr, dc = ABSOLUTE[vowel]
            if initial != NOP:
                operations += 1
                self.assertEqual(abs(dr) + abs(dc), 1)
                if reverse:
                    dr, dc = -dr, -dc
            r, c = r + dr, c + dc

        er, ec = entry(outgoing)
        direction, phase = outgoing
        vr, vc = DIRECTIONS[direction]
        self.assertEqual((r, c), (er + 9 * vr, ec + 9 * vc))
        self.assertIn((dr, dc), [(vr, vc), (2 * vr, 2 * vc)])
        if phase == 2:
            self.assertEqual((dr, dc), (2 * vr, 2 * vc))
        self.assertEqual(operations, int(executes))
        return seen

    def assert_coverage(self, tile: list[str], reached: set[tuple[int, int]]) -> None:
        self.assertEqual(
            reached,
            {
                (r, c)
                for r, row in enumerate(tile)
                for c, char in enumerate(row)
                if char != 'ㅇ'
            },
        )

    def test_absolute_tiles(self) -> None:
        pairs = (
            (template9.template_u, template9.template_yu),
            (template9.template_a, template9.template_ya),
            (template9.template_o, template9.template_yo),
            (template9.template_eo, template9.template_yeo),
        )
        for forced, pair in enumerate(pairs):
            for tile, speed in zip(pair, (0, 2)):
                reached: set[tuple[int, int]] = set()
                for direction, phase in product(range(4), range(3)):
                    executes = phase != 2
                    for reverse in (False, True) if executes else (False,):
                        incoming = (direction, phase)
                        outgoing = (
                            ((forced + 2 * reverse) % 4, speed)
                            if executes
                            else (direction, 1)
                        )
                        with self.subTest(
                            forced=forced,
                            speed=speed,
                            incoming=incoming,
                            reverse=reverse,
                        ):
                            reached.update(
                                self.assert_route(
                                    tile,
                                    incoming,
                                    outgoing,
                                    executes=executes,
                                    reverse=reverse,
                                )
                            )
                self.assert_coverage(tile, reached)

    def test_padding_tiles(self) -> None:
        cases = (
            (template9.template_nop, ()),
            (template9.template_nop_ignored_h, (1, 3)),
            (template9.template_nop_ignored_v, (0, 2)),
            (template9.template_nop_ignored, (0, 1, 2, 3)),
        )
        for tile, ignored in cases:
            reached: set[tuple[int, int]] = set()
            for direction, phase in product(range(4), range(3)):
                incoming = (direction, phase)
                out_phase = 3 - phase if phase and direction not in ignored else phase
                with self.subTest(ignored=ignored, incoming=incoming):
                    reached.update(
                        self.assert_route(
                            tile, incoming, (direction, out_phase), executes=False
                        )
                    )
            self.assert_coverage(tile, reached)
