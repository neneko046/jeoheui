from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import normalize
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
    parser = argparse.ArgumentParser(description="Normalize Aheui source.")
    parser.add_argument("input", help="input file, or - for stdin")
    parser.add_argument(
        "output", nargs="?", default="-", help="output file (default: stdout)"
    )
    parser.add_argument(
        "--construction", choices=("compact", "original"), default="compact"
    )
    parser.add_argument("--horizontal", choices=("row", "rectangular"), default="row")
    parser.add_argument(
        "--vertical", choices=("column", "rectangular"), default="column"
    )
    parser.add_argument("--overshoot", choices=("edge", "modulo"), default="edge")
    parser.add_argument("--filler", default="ㅇ")
    args = Arguments()
    parser.parse_args(argv, namespace=args)

    try:
        source = (
            sys.stdin.read()
            if args.input == "-"
            else Path(args.input).read_text(encoding="utf-8")
        )
        output = normalize(
            source,
            construction=args.construction,
            horizontal=args.horizontal,
            vertical=args.vertical,
            overshoot=args.overshoot,
            filler=args.filler,
        )
        if args.output == "-":
            sys.stdout.write(output)
        else:
            Path(args.output).write_text(output, encoding="utf-8")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"jeoheui: {exc}\n")
