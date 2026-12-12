"""Synthetic source policies tested independently of real interpreters."""
import io
import unittest
from itertools import product

import compiler
from graph import Config, Graph, compare
from logical import DEFAULT_PATTERN, LogicalGraph, PADDING, Phase
from validate import validate


def compile_text(text, pattern, naive, filler="ㅇ"):
    out = io.StringIO()
    compiler.compile(text, out, nop_pattern=pattern, naive_border=naive,
                     nop_character=filler)
    return out.getvalue()


def effective_patterns():
    # There are four reachable regions, not six: positions inside a row
    # necessarily also lie inside their column's vertical extent.
    for center, top_right, middle_right, bottom_right in product(PADDING, repeat=4):
        yield (
            ("nop", "nop", top_right),
            ("nop", center, middle_right),
            ("nop", "nop", bottom_right),
        )


class ConfigurationTests(unittest.TestCase):
    def check_case(self, text, pattern, naive, filler="ㅇ"):
        oracle = LogicalGraph(text, pattern, naive)
        output = compile_text(text, pattern, naive, filler)
        # Rectangular output should be insensitive to row/column extent.
        # Exercise both overshoot policies and opposite geometry settings.
        targets = (
            Config(horizontal="row", vertical="column", overshoot="edge"),
            Config(horizontal="rectangular", vertical="rectangular",
                   overshoot="modulo"),
        )
        for config in targets:
            actual = Graph(output, config)
            result = compare(oracle, actual)
            self.assertTrue(result.equivalent, (text, pattern, naive, config, result))
            self.assertEqual(validate(actual, filler_char=filler,
                                      expected_shape=(12 * oracle.height + 1,
                                                      12 * oracle.width + 1)), [])

    def test_effective_configuration_space(self):
        # All 256 effective patterns x both borders x two target geometries.
        # This fixture contains every possible non-Hangul region; not every
        # region is necessarily reached under every branch/configuration.
        text = "뱌x차\n차\nx야하아\n우x"
        self.assertEqual(len(list(effective_patterns())), 256)
        oracle = LogicalGraph(text)
        self.assertEqual({oracle.region(r, c)
                          for r in range(oracle.height)
                          for c in range(oracle.width)
                          if c >= len(oracle.rows[r]) or oracle.rows[r][c] == "x"},
                         {(1, 1), (0, 2), (1, 2), (2, 2)})
        for pattern, naive in product(effective_patterns(), (False, True)):
            with self.subTest(pattern=pattern, naive=naive):
                self.check_case(text, pattern, naive)

    def test_degenerate_and_irregular_fixtures(self):
        for text, naive in product(("하", "야", "차", "x", "뱌하",
                                    "뷰\n하", "뷰\n\n하", "\n뷰하",
                                    "뱌x\n차\n하야", "아차야\n하"),
                                   (False, True)):
            with self.subTest(text=text, naive=naive):
                self.check_case(text, DEFAULT_PATTERN, naive)

    def test_executable_filler(self):
        # Marker is distinguishable from actual operations in this fixture.
        self.check_case("뱌x차\n하", DEFAULT_PATTERN, False, filler="흐")


if __name__ == "__main__":
    unittest.main()
