from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import compile
from ._types import Construction, Horizontal, Overshoot, Vertical


class Arguments(argparse.Namespace):
    input: str
    output: str
    construction: Construction
    horizontal: Horizontal
    vertical: Vertical
    overshoot: Overshoot
    filler: str


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description='Compile Aheui source into Aheui.')
    parser.add_argument('input', help='input file, or - for stdin')
    parser.add_argument(
        'output', nargs='?', default='-', help='output file (default: stdout)'
    )
    parser.add_argument('--construction', choices=('9x9', '12x12'), default='9x9')
    parser.add_argument('--horizontal', choices=('row', 'rectangular'), default='row')
    parser.add_argument(
        '--vertical', choices=('column', 'rectangular'), default='column'
    )
    parser.add_argument('--overshoot', choices=('edge', 'modulo'), default='edge')
    parser.add_argument('--filler', default='ㅇ')
    args = Arguments()
    parser.parse_args(argv, namespace=args)

    try:
        source = (
            sys.stdin.buffer.read().decode('utf-8')
            if args.input == '-'
            else Path(args.input).read_text(encoding='utf-8')
        )
        output = compile(
            source,
            construction=args.construction,
            horizontal=args.horizontal,
            vertical=args.vertical,
            overshoot=args.overshoot,
            filler=args.filler,
        )
        if args.output == '-':
            sys.stdout.buffer.write(output.encode('utf-8'))
        else:
            Path(args.output).write_text(output, encoding='utf-8')
    except (OSError, ValueError) as exc:
        parser.exit(1, f'jeoheui: {exc}\n')
