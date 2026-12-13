import io
import unittest
from itertools import product
from pathlib import Path

import compiler
import template
from graph import Config, Graph, State, compare
from validate import Policy, validate, verify_matrix


def compile_text(text, **kwargs):
    out = io.StringIO()
    compiler.compile(text, out, **kwargs)
    return out.getvalue()


class VerificationTests(unittest.TestCase):
    def test_bottom_comment_is_not_padding(self):
        lines = compile_text("x").splitlines()
        self.assertEqual([row[1:13] for row in lines[1:]],
                         template.template_nop)

    def test_wrap_policies(self):
        edge = Graph("아아야", Config(overshoot="edge"))
        modulo = Graph("아아야", Config(overshoot="modulo"))
        self.assertEqual(edge.nodes[State(0, 2, 0, 1)].edges["normal"].target.col, 0)
        self.assertEqual(modulo.nodes[State(0, 2, 0, 1)].edges["normal"].target.col, 1)

    def test_contraction_and_reversal(self):
        self.assertTrue(compare(Graph("차하"), Graph("차아하")).equivalent)
        self.assertFalse(compare(Graph("차하"), Graph("차아박하")).equivalent)

    def test_divergence(self):
        self.assertTrue(compare(Graph("아"), Graph("아아")).equivalent)
        self.assertFalse(compare(Graph("아"), Graph("하")).equivalent)

    def test_mutated_operation(self):
        result = compare(Graph("박하"), Graph("박아반하"))
        self.assertFalse(result.equivalent)
        self.assertEqual(result.outcomes, ("normal",))

    def test_structural_failure(self):
        self.assertTrue(validate(Graph("뱌하")))
        self.assertTrue(validate(Graph("ㅇ")))
        self.assertTrue(validate(Graph("아하"), filler_mask={(0, 1)}))
        self.assertFalse(validate(Graph("박아하"),
                                  Policy(isolated_computation=False)))

    def test_reference_hello_matrix(self):
        source = (Path(__file__).resolve().parents[1] /
                  "hello.in.aheui").read_text(encoding="utf-8")
        output = compile_text(source)
        targets = [Config(horizontal=h, vertical=v, overshoot=o)
                   for h, v, o in product(("row", "rectangular"),
                                         ("column", "rectangular"),
                                         ("edge", "modulo"))]
        results = verify_matrix(source, output, Config(), targets,
                                expected_shape=(97, 97))
        for config, (comparison, violations) in results.items():
            with self.subTest(config=config):
                self.assertTrue(comparison.equivalent, comparison)
                self.assertEqual(violations, [])


if __name__ == "__main__":
    unittest.main()
