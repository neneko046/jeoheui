# coding: utf-8
import io
import unittest
from itertools import product
from pathlib import Path

import compiler
import template
from graph import Config, Graph, compare


def compile_text(source, **kwargs):
    out = io.StringIO()
    compiler.compile(source, out, **kwargs)
    return out.getvalue()


class CompilerTests(unittest.TestCase):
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
                        self.assertEqual((target.height, target.width),
                                         (size*expected.height+guard,
                                          size*expected.width+guard))
                        result = compare(expected, target)
                        self.assertTrue(result.equivalent, result)
                        for state, node in target.nodes.items():
                            self.assertIsNotNone(node.instruction)
                            self.assertNotEqual(node.char, "ㅇ")
                            for edge in node.edges.values():
                                if edge.wrapped:
                                    self.assertEqual(sum(map(abs, edge.delta)), 1)

    def test_filler(self):
        source = "뷰\n박\nx"
        for size in (9, 12):
            expected = Graph(source)
            output = compile_text(source, construction=size, nop_character="하")
            self.assertTrue(compare(expected, Graph(output)).equivalent)

    def test_empty_compact(self):
        for source in ("", "\n", "\n\n"):
            graph = Graph(compile_text(source, construction=9))
            self.assertIsNone(graph.resolve(graph.entry)[0])


if __name__ == "__main__":
    unittest.main()
