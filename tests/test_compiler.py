from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path

from graph import ABSOLUTE, NOP, Config, Graph, compare, decompose

from jeoheui import Construction, compile, template9, template12

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"

CONSTRUCTIONS: dict[Construction, tuple[int, int]] = {
    "12x12": (12, 1),
    "9x9": (9, 4),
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
            "output must be rectangular",
        )
        if shape is not None:
            self.assertEqual((graph.height, graph.width), shape)
        for state, node in graph.nodes.items():
            self.assertNotEqual(node.char, "ㅇ", ("reachable filler", state))
            if filler_mask is not None:
                self.assertNotIn(
                    (state.row, state.col), filler_mask, ("reachable filler", state)
                )
            self.assertIsNotNone(node.instruction, ("executed comment", state))
            assert node.instruction is not None
            initial, vowel, _ = node.instruction
            self.assertIn(vowel, ABSOLUTE, ("implicit direction", state))
            if initial != NOP:
                self.assertIn(vowel, (0, 4, 8, 13), ("non-unit computation", state))
            for edge in node.edges.values():
                if edge.wrapped:
                    self.assertEqual(
                        sum(map(abs, edge.delta)), 1, ("non-unit wrap", state)
                    )
                if initial != NOP:
                    self.assertIsNone(
                        graph.nodes[edge.target].label,
                        ("consecutive operations", state),
                    )

    def test_invalid_output_grids(self) -> None:
        cases = [
            ("하\n하하", "rectangular"),
            ("ㅇ", "reachable filler"),
            ("x", "executed comment"),
            ("희", "implicit direction"),
            ("햐", "non-unit computation"),
            ("유", "non-unit wrap"),
            ("박하", "consecutive operations"),
        ]
        for src, reason in cases:
            with self.subTest(src=src), self.assertRaisesRegex(AssertionError, reason):
                self.assert_output_grid(Graph(src))

    def test_9x9_tile_ports(self) -> None:
        directions = ((1, 0), (0, 1), (-1, 0), (0, -1))
        lanes = ((1, 4), (1, 7), (2, 6), (1, 5))

        def entry(direction: int, phase: int) -> tuple[int, int]:
            lane = lanes[direction][phase != 0]
            depth = int(phase == 2)
            return ((depth, lane), (lane, depth), (8 - depth, lane), (lane, 8 - depth))[
                direction
            ]

        cases: list[
            tuple[list[str], int | None, int | None, tuple[int, ...] | None]
        ] = [
            (tile, direction, phase, None)
            for direction, pair in enumerate(
                (
                    (template9.template_u, template9.template_yu),
                    (template9.template_a, template9.template_ya),
                    (template9.template_o, template9.template_yo),
                    (template9.template_eo, template9.template_yeo),
                )
            )
            for tile, phase in zip(pair, (0, 2))
        ]
        cases.extend(
            (tile, None, None, ignored)
            for tile, ignored in (
                (template9.template_nop, ()),
                (template9.template_nop_ignored_h, (1, 3)),
                (template9.template_nop_ignored_v, (0, 2)),
                (template9.template_nop_ignored, (0, 1, 2, 3)),
            )
        )
        for tile, forced, speed, ignored in cases:
            reached: set[tuple[int, int]] = set()
            for direction, phase in product(range(4), range(3)):
                executes = forced is not None and phase != 2
                for reverse in (False, True) if executes else (False,):
                    with self.subTest(
                        forced=forced,
                        speed=speed,
                        ignored=ignored,
                        direction=direction,
                        phase=phase,
                        reverse=reverse,
                    ):
                        r, c = entry(direction, phase)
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
                        reached.update(seen)
                        if executes:
                            assert forced is not None and speed is not None
                            out_direction = (forced + 2 * reverse) % 4
                            out_phase = speed
                        else:
                            out_direction = direction
                            out_phase = (
                                3 - phase
                                if phase
                                and (ignored is None or direction not in ignored)
                                else phase
                            )
                        er, ec = entry(out_direction, out_phase)
                        vr, vc = directions[out_direction]
                        self.assertEqual((r, c), (er + 9 * vr, ec + 9 * vc))
                        self.assertIn((dr, dc), [(vr, vc), (2 * vr, 2 * vc)])
                        if out_phase == 2:
                            self.assertEqual((dr, dc), (2 * vr, 2 * vc))
                        self.assertEqual(operations, int(executes))
            self.assertEqual(
                reached,
                {
                    (r, c)
                    for r, row in enumerate(tile)
                    for c, char in enumerate(row)
                    if char != "ㅇ"
                },
            )

    def test_bottom_comment(self) -> None:
        rows = compile("x", construction="12x12").splitlines()
        self.assertEqual([row[1:] for row in rows[1:]], template12.template_nop)

    def test_default(self) -> None:
        self.assertEqual(compile("하"), compile("하", construction="9x9"))

    def test_examples(self) -> None:
        source = (EXAMPLES / "hello.aheui").read_text(encoding="utf-8")
        for construction in CONSTRUCTIONS:
            with self.subTest(construction=construction):
                expected = EXAMPLES / f"hello.{construction}.aheui"
                self.assertEqual(
                    expected.read_text(encoding="utf-8"),
                    compile(source, construction=construction),
                )

    def test_geometry(self) -> None:
        fixtures = [
            "하",
            "x",
            "뷰\n박\nx",
            "\n뷰하",
            "유\n\n하",
            "뱌x차\n차\nx야하아\n우x",
            "아차야\n하",
            "아우\n차\n하희",
            "아빠\nx\n하하\nx",
        ]
        fixtures.extend(
            chr(0xAC00 + 588 * i + 28 * v) for i, v in product((11, 14, 18), range(21))
        )
        for a, b in product("아야우유희차박x", repeat=2):
            fixtures.extend((a + b, a + "\n" + b))
        fixtures.append((EXAMPLES / "hello.aheui").read_text(encoding="utf-8"))
        for h, v, modulo in product((False, True), repeat=3):
            config = Config(
                horizontal="rectangular" if h else "row",
                vertical="rectangular" if v else "column",
                overshoot="modulo" if modulo else "edge",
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
                            Config(horizontal="rectangular", vertical="rectangular"),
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
        source = "뷰\n박\nx"
        for construction in CONSTRUCTIONS:
            expected = Graph(source)
            default = compile(source, construction=construction)
            mask = {
                (r, c)
                for r, row in enumerate(default.splitlines())
                for c, ch in enumerate(row)
                if ch == "ㅇ"
            }
            self.assertTrue(mask)
            for filler in ("하", "아", "x"):
                output = compile(source, construction=construction, filler=filler)
                target = Graph(output)
                self.assert_output_grid(target, filler_mask=mask)
                self.assertTrue(compare(expected, target).equivalent)

    def test_empty(self) -> None:
        for construction, source in product(CONSTRUCTIONS, ("", "\n", "\n\n")):
            graph = Graph(compile(source, construction=construction))
            self.assert_output_grid(graph)
            self.assertIsNone(graph.resolve(graph.entry)[0])

    def test_newlines(self) -> None:
        expected = compile("뷰\n박\nx")
        for source in ("뷰\n박\nx\n", "뷰\r\n박\r\nx\r\n", "뷰\r박\rx\r"):
            self.assertEqual(compile(source), expected)

    def test_cli(self) -> None:
        command = [sys.executable, "-m", "jeoheui"]
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.aheui"
            output = Path(directory) / "output.aheui"
            source.write_text("뷰\n박\nx", encoding="utf-8")
            subprocess.run(
                command + [str(source), str(output), "--construction", "12x12"],
                check=True,
            )
            self.assertEqual(
                output.read_text(encoding="utf-8"),
                compile("뷰\n박\nx", construction="12x12"),
            )
        result = subprocess.run(
            command + ["-"],
            input="하",
            text=True,
            encoding="utf-8",
            capture_output=True,
            check=True,
        )
        self.assertEqual(result.stdout, compile("하"))


if __name__ == "__main__":
    unittest.main()
