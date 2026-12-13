# coding: utf-8
import io
import unittest
from itertools import product
from pathlib import Path

import compiler
import template
from graph import ABSOLUTE, NOP, Config, Graph, compare


def compile_text(source, **kwargs):
    out = io.StringIO()
    compiler.compile(source, out, **kwargs)
    return out.getvalue()


class CompilerTests(unittest.TestCase):
    def assert_output_grid(self, graph, shape=None, filler_mask=None):
        self.assertTrue(all(len(row) == graph.width for row in graph.rows),
                        "output must be rectangular")
        if shape is not None:
            self.assertEqual((graph.height, graph.width), shape)
        for state, node in graph.nodes.items():
            self.assertNotEqual(node.char, "ㅇ", ("reachable filler", state))
            if filler_mask is not None:
                self.assertNotIn((state.row, state.col), filler_mask,
                                 ("reachable filler", state))
            self.assertIsNotNone(node.instruction, ("executed comment", state))
            initial, vowel, _ = node.instruction
            self.assertIn(vowel, ABSOLUTE, ("implicit direction", state))
            if initial != NOP:
                self.assertIn(vowel, (0, 4, 8, 13),
                              ("non-unit computation", state))
            for edge in node.edges.values():
                if edge.wrapped:
                    self.assertEqual(sum(map(abs, edge.delta)), 1,
                                     ("non-unit wrap", state))
                if initial != NOP:
                    self.assertIsNone(graph.nodes[edge.target].label,
                                      ("consecutive operations", state))

    def test_invalid_output_grids(self):
        cases = [
            ("하\n하하", "rectangular"),
            ("ㅇ", "reachable filler"),
            ("x", "executed comment"),
            ("희", "implicit direction"),
            ("햐", "non-unit computation"),
            ("유", "non-unit wrap"),
            ("박하", "consecutive operations"),
        ]
        for source, reason in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(AssertionError, reason):
                    self.assert_output_grid(Graph(source))

    def test_bottom_comment(self):
        rows = compile_text("x").splitlines()
        self.assertEqual([row[1:] for row in rows[1:]], template.template_nop)

    def test_default(self):
        self.assertEqual(compile_text("하"), compile_text("하", construction=12))

    def test_geometry(self):
        fixtures = ["하", "x", "뷰\n박\nx", "\n뷰하", "유\n\n하",
                    "뱌x차\n차\nx야하아\n우x", "아차야\n하",
                    "아우\n차\n하희", "아빠\nx\n하하\nx"]
        fixtures.extend(chr(0xAC00 + 588*i + 28*v)
                        for i, v in product((11, 14, 18), range(21)))
        for a, b in product("아야우유희차박x", repeat=2):
            fixtures.extend((a+b, a+"\n"+b))
        fixtures.append((Path(__file__).resolve().parents[1] /
                         "hello.in.aheui").read_text(encoding="utf-8"))
        kinds = {(True, True): "nop", (False, True): "nop_ignored_h",
                 (True, False): "nop_ignored_v", (False, False): "nop_ignored"}
        for h, v, modulo in product((False, True), repeat=3):
            config = Config(horizontal="rectangular" if h else "row",
                            vertical="rectangular" if v else "column",
                            overshoot="modulo" if modulo else "edge")
            pattern = tuple(tuple(kinds[h or c == 1, v or r == 1]
                                  for c in range(3)) for r in range(3))
            for size, guard in ((12, 1), (9, 4)):
                for source in fixtures:
                    with self.subTest(size=size, config=config, source=source):
                        expected = Graph(source, config)
                        output = compile_text(source, construction=size,
                                              naive_border=modulo,
                                              nop_pattern=pattern)
                        target = Graph(output, Config(horizontal="rectangular",
                                                      vertical="rectangular"))
                        self.assert_output_grid(
                            target, (size*expected.height+guard,
                                     size*expected.width+guard))
                        result = compare(expected, target)
                        self.assertTrue(result.equivalent, result)

    def test_filler(self):
        source = "뷰\n박\nx"
        for size in (9, 12):
            expected = Graph(source)
            default = compile_text(source, construction=size)
            mask = {(r, c) for r, row in enumerate(default.splitlines())
                    for c, ch in enumerate(row) if ch == "ㅇ"}
            self.assertTrue(mask)
            for filler in ("하", "아", "x"):
                output = compile_text(source, construction=size,
                                      nop_character=filler)
                target = Graph(output)
                self.assert_output_grid(target, filler_mask=mask)
                self.assertTrue(compare(expected, target).equivalent)

    def test_empty_compact(self):
        for source in ("", "\n", "\n\n"):
            graph = Graph(compile_text(source, construction=9))
            self.assert_output_grid(graph)
            self.assertIsNone(graph.resolve(graph.entry)[0])


if __name__ == "__main__":
    unittest.main()
