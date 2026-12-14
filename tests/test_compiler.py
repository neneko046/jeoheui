from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path

from graph import ABSOLUTE, NOP, Config, Graph, compare

from jeoheui import Construction, compile, template12

EXAMPLES = Path(__file__).resolve().parents[1] / 'examples'

CONSTRUCTIONS: dict[Construction, tuple[int, int]] = {
    '12x12': (12, 1),
    '9x9': (9, 4),
}


class CompilerTests(unittest.TestCase):
    def assert_output_grid(
        self,
        graph: Graph,
        shape: tuple[int, int] | None = None,
        filler_mask: set[tuple[int, int]] | None = None,
    ) -> None:
        self.assertTrue(
            all(len(row) == graph.width for row in graph.rows),
            'output must be rectangular',
        )
        if shape is not None:
            self.assertEqual((graph.height, graph.width), shape)
        for state, node in graph.nodes.items():
            self.assertNotEqual(node.char, 'ㅇ', ('reachable filler', state))
            if filler_mask is not None:
                self.assertNotIn(
                    (state.row, state.col), filler_mask, ('reachable filler', state)
                )
            self.assertIsNotNone(node.instruction, ('executed comment', state))
            assert node.instruction is not None
            initial, vowel, _ = node.instruction
            self.assertIn(vowel, ABSOLUTE, ('implicit direction', state))
            if initial != NOP:
                self.assertIn(vowel, (0, 4, 8, 13), ('non-unit computation', state))
            for edge in node.edges.values():
                if edge.wrapped:
                    self.assertEqual(
                        sum(map(abs, edge.delta)), 1, ('non-unit wrap', state)
                    )
                if initial != NOP:
                    self.assertIsNone(
                        graph.nodes[edge.target].label,
                        ('consecutive operations', state),
                    )

    def test_invalid_output_grids(self) -> None:
        cases = [
            ('하\n하하', 'rectangular'),
            ('ㅇ', 'reachable filler'),
            ('x', 'executed comment'),
            ('희', 'implicit direction'),
            ('햐', 'non-unit computation'),
            ('유', 'non-unit wrap'),
            ('박하', 'consecutive operations'),
        ]
        for src, reason in cases:
            with self.subTest(src=src), self.assertRaisesRegex(AssertionError, reason):
                self.assert_output_grid(Graph(src))

    def test_bottom_comment(self) -> None:
        rows = compile('x', construction='12x12').splitlines()
        self.assertEqual([row[1:] for row in rows[1:]], template12.template_nop)

    def test_default(self) -> None:
        self.assertEqual(compile('하'), compile('하', construction='9x9'))

    def test_examples(self) -> None:
        source = (EXAMPLES / 'hello.aheui').read_text(encoding='utf-8')
        for construction in CONSTRUCTIONS:
            with self.subTest(construction=construction):
                expected = EXAMPLES / f'hello.{construction}.aheui'
                self.assertEqual(
                    expected.read_text(encoding='utf-8'),
                    compile(source, construction=construction),
                )

    def test_geometry(self) -> None:
        fixtures = [
            '하',
            'x',
            '뷰\n박\nx',
            '\n뷰하',
            '유\n\n하',
            '뱌x차\n차\nx야하아\n우x',
            '아차야\n하',
            '아우\n차\n하희',
            '아빠\nx\n하하\nx',
        ]
        fixtures.extend(
            chr(0xAC00 + 588 * i + 28 * v) for i, v in product((11, 14, 18), range(21))
        )
        for a, b in product('아야우유희차박x', repeat=2):
            fixtures.extend((a + b, a + '\n' + b))
        fixtures.append((EXAMPLES / 'hello.aheui').read_text(encoding='utf-8'))
        for h, v, modulo in product((False, True), repeat=3):
            config = Config(
                horizontal='rectangular' if h else 'row',
                vertical='rectangular' if v else 'column',
                overshoot='modulo' if modulo else 'edge',
            )
            for construction, (size, guard) in CONSTRUCTIONS.items():
                for source in fixtures:
                    with self.subTest(
                        construction=construction, config=config, source=source
                    ):
                        expected = Graph(source, config)
                        output = compile(
                            source,
                            construction=construction,
                            horizontal=config.horizontal,
                            vertical=config.vertical,
                            overshoot=config.overshoot,
                        )
                        target = Graph(
                            output,
                            Config(horizontal='rectangular', vertical='rectangular'),
                        )
                        self.assert_output_grid(
                            target,
                            (
                                size * expected.height + guard,
                                size * expected.width + guard,
                            ),
                        )
                        result = compare(expected, target)
                        self.assertTrue(result.equivalent, result)

    def test_filler(self) -> None:
        source = '뷰\n박\nx'
        for construction in CONSTRUCTIONS:
            expected = Graph(source)
            default = compile(source, construction=construction)
            mask = {
                (r, c)
                for r, row in enumerate(default.splitlines())
                for c, ch in enumerate(row)
                if ch == 'ㅇ'
            }
            self.assertTrue(mask)
            for filler in ('하', '아', 'x'):
                output = compile(source, construction=construction, filler=filler)
                target = Graph(output)
                self.assert_output_grid(target, filler_mask=mask)
                self.assertTrue(compare(expected, target).equivalent)

    def test_empty(self) -> None:
        for construction, source in product(CONSTRUCTIONS, ('', '\n', '\n\n')):
            graph = Graph(compile(source, construction=construction))
            self.assert_output_grid(graph)
            self.assertIsNone(graph.resolve(graph.entry)[0])

    def test_newlines(self) -> None:
        expected = compile('뷰\n박\nx')
        for source in ('뷰\n박\nx\n', '뷰\r\n박\r\nx\r\n', '뷰\r박\rx\r'):
            self.assertEqual(compile(source), expected)

    def test_cli(self) -> None:
        command = [sys.executable, '-m', 'jeoheui']
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'input.aheui'
            output = Path(directory) / 'output.aheui'
            source.write_text('뷰\n박\nx', encoding='utf-8')
            subprocess.run(
                command + [str(source), str(output), '--construction', '12x12'],
                check=True,
            )
            self.assertEqual(
                output.read_text(encoding='utf-8'),
                compile('뷰\n박\nx', construction='12x12'),
            )

    def test_cli_utf8_streams(self) -> None:
        source = '뷰\n박\nx'
        result = subprocess.run(
            [sys.executable, '-m', 'jeoheui', '-'],
            input=source.encode('utf-8'),
            capture_output=True,
            check=True,
            env={**os.environ, 'PYTHONIOENCODING': 'ascii'},
        )
        self.assertEqual(result.stdout, compile(source).encode('utf-8'))


if __name__ == '__main__':
    unittest.main()
