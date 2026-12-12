"""Compare ordinary coordinate semantics directly to physical output."""
import unittest
from itertools import product

from fuzz import programs, syllable, minimize, minimize_failure
from geometry import (geometry_configs, compiler_options, compile_for,
                      check_matrix, check_pair)
from graph import Config, Graph, compare


class GeometryTests(unittest.TestCase):
    def check_program(self, text, configs=None):
        failure = next(check_matrix(text, configs), None)
        if failure is not None:
            s, t, result, violations = failure
            reduced = minimize_failure(text, s, t, result, violations)
            reduced_result, reduced_violations = check_pair(reduced, s, t)
            self.fail("source=%r target=%r input=%r reduced=%r\n%r\n%r"
                      % (s, t, text, reduced, reduced_result, reduced_violations))

    def test_mapping(self):
        configs = geometry_configs()
        self.assertEqual(len(configs), 8)
        self.assertEqual(len({(compiler_options(c)["nop_pattern"],
                               compiler_options(c)["naive_border"])
                              for c in configs}), 8)
        for config in configs:
            flags = compiler_options(config)
            self.assertEqual(flags["nop_pattern"][1][1], "nop")
            self.assertEqual(flags["naive_border"], config.overshoot == "modulo")
        self.assertEqual(compiler_options(Config(horizontal="rectangular",
                                                vertical="rectangular"))["nop_pattern"],
                         (("nop",) * 3,) * 3)
        self.assertEqual(compiler_options(Config())["nop_pattern"],
                         (("nop_ignored", "nop_ignored_v", "nop_ignored"),
                          ("nop_ignored_h", "nop", "nop_ignored_h"),
                          ("nop_ignored", "nop_ignored_v", "nop_ignored")))

    def test_exhaustive_single_cell(self):
        for initial, vowel in product((11, 14, 18), range(21)):
            self.check_program(syllable(initial, vowel))

    def test_exhaustive_two_cells(self):
        # Distinct marker operations, reflections, both speeds and a comment.
        alphabet = "아야우유희차박x"
        for a, b in product(alphabet, repeat=2):
            self.check_program(a + b)
            self.check_program(a + "\n" + b)

    def test_boundary_and_padding_fixtures(self):
        for text in ("뱌x차\n차\nx야하아\n우x",
                     "아차야\n하", "유x\n\n하",
                     "\n뷰하", "유\nx\n", "아우\n차\n하희",
                     "아뱌\n차\n하하", "아야\n차\n차하",
                     "아빠\nx\n하하\nx", "유\n\n\n하"):
            self.check_program(text)

    def test_randomized_programs(self):
        for text in programs(20261212, 100):
            self.check_program(text)

    def test_reducer(self):
        self.assertEqual(minimize("아x하\n우", lambda p: "하" in p, Config()), "하")

    def test_serialization_and_parse_flags(self):
        for newline, text in (("universal", "\r\n박하\r\n\r\n"),
                              ("lf", "\n박하\n\n"),
                              ("crlf", "\r\n박하\r\n\r\n")):
            for leading, trailing in product(("keep", "one", "all"), repeat=2):
                config = Config(horizontal="rectangular", vertical="rectangular",
                                newline=newline, leading=leading, trailing=trailing)
                source = Graph(text, config)
                output = compile_for(text, config)
                for target in (Config(), Config(trailing="keep")):
                    physical = Graph(output, target)
                    self.assertEqual((physical.height, physical.width),
                                     (source.height * 12 + 1, source.width * 12 + 1))
                    self.assertTrue(compare(source, physical).equivalent)


if __name__ == "__main__":
    unittest.main()
