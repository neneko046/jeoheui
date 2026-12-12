"""Exhaustive local contracts of the original 12x12 construction."""
import unittest
from itertools import product

import template
from graph import ABSOLUTE, decompose
from logical import (DIRECTIONS, Phase, PADDING, instruction_transition,
                     padding_transition, boundary_transition)

SIZE = 12
OFFSETS = {Phase.E1: 1, Phase.E2: 3, Phase.S2: 5}


def rotate(point, turns):
    r, c = point
    for _ in range(turns):
        r, c = c, SIZE - 1 - r
    return r, c


def entry(direction, phase):
    return rotate((0, OFFSETS[phase]), DIRECTIONS.index(direction))


def exit_point(direction, phase):
    return rotate((SIZE, OFFSETS[phase]), DIRECTIONS.index(direction))


def walk(grid, start, reversed=False):
    """Follow actual physical instructions, without wrapping at the seam."""
    height, width = len(grid), len(grid[0])
    r, c = start
    seen, ops, path = set(), [], []
    while 0 <= r < height and 0 <= c < width:
        assert (r, c) not in seen, ("local cycle", path)
        seen.add((r, c))
        path.append((r, c))
        ins = decompose(grid[r][c])
        assert ins is not None, ("reachable filler", r, c)
        initial, vowel, final = ins
        assert vowel in ABSOLUTE, ("implicit momentum", r, c)
        dr, dc = ABSOLUTE[vowel]
        if initial != 11:
            assert abs(dr) + abs(dc) == 1, ("non-unit operation", r, c)
            ops.append((initial, final))
            if reversed:
                dr, dc = -dr, -dc
            nr, nc = r + dr, c + dc
            assert 0 <= nr < height and 0 <= nc < width
            assert decompose(grid[nr][nc])[0] == 11, "operation not isolated"
        r, c = r + dr, c + dc
    return (r, c), (dr, dc), ops, path


class TemplateTests(unittest.TestCase):
    def test_all_vowels_and_ports(self):
        # Includes the ten passive vowels separately: 420 cases.
        for vowel, direction, phase in product(range(21), DIRECTIONS, Phase):
            outcomes = (False,) if phase == Phase.S2 else (False, True)
            for reversed in outcomes:
                with self.subTest(vowel=vowel, direction=direction,
                                  phase=phase, reversed=reversed):
                    d, p, executes = instruction_transition(
                        vowel, direction, phase, reversed)
                    dest, delta, ops, _ = walk(template.hangul_templates[vowel],
                                               entry(direction, phase), reversed)
                    self.assertEqual(dest, exit_point(d, p))
                    self.assertEqual(delta, d)
                    self.assertEqual(ops, [(14, 0)] if executes else [])

    def test_all_padding_ports(self):
        for kind, direction, phase in product(PADDING, DIRECTIONS, Phase):
            with self.subTest(kind=kind, direction=direction, phase=phase):
                d, p, _ = padding_transition(kind, direction, phase)
                dest, delta, ops, _ = walk(getattr(template, "template_" + kind),
                                           entry(direction, phase))
                self.assertEqual((dest, delta, ops), (exit_point(d, p), d, []))

    def test_seam_coordinates(self):
        # The current construction crosses internally at unit speed, but
        # this is not a required property of future constructions.
        for direction, phase in product(DIRECTIONS, Phase):
            r, c = exit_point(direction, phase)
            dr, dc = direction
            self.assertEqual((r - SIZE * dr, c - SIZE * dc),
                             entry(direction, phase))

    def test_borders(self):
        for naive, phase, direction in product(
                (False, True), Phase, DIRECTIONS):
            suffix = "_naive" if naive else ""
            p = boundary_transition(phase, naive)
            before, after = OFFSETS[phase], OFFSETS[p]
            dr, dc = direction
            if dr:
                grid = getattr(template, "template_border_top" + suffix)
                start = (0, before if dr > 0 else SIZE - 1 - before)
                expected = (dr, after if dr > 0 else SIZE - 1 - after)
            else:
                grid = getattr(template, "template_border_left" + suffix)
                start = (before if dc < 0 else SIZE - 1 - before, 0)
                expected = (after if dc < 0 else SIZE - 1 - after, dc)
            with self.subTest(naive=naive, phase=phase, direction=direction):
                dest, delta, ops, _ = walk(grid, start)
                self.assertEqual((dest, delta, ops), (expected, direction, []))

    def test_startup(self):
        for naive in (False, True):
            suffix = "_naive" if naive else ""
            grid = [template.template_border_intersection[0] +
                    getattr(template, "template_border_top" + suffix)[0]]
            dest, delta, ops, _ = walk(grid, (0, 0))
            self.assertEqual((dest, delta, ops), ((1, 2), (1, 0), []))


if __name__ == "__main__":
    unittest.main()
