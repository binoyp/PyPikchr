"""Command-line interface: ``python -m pypikchr`` or the ``pypikchr`` script.

Reads a Pikchr source file (or stdin) and writes the rendered SVG.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import PikchrError, __version__, pikchr_version, render


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pypikchr",
        description="Render a Pikchr source file to SVG.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        help="Path to a .pikchr source file. Reads from stdin if omitted.",
    )
    parser.add_argument(
        "-o", "--output",
        help="Output SVG file. Writes to stdout if omitted.",
    )
    parser.add_argument(
        "--dark-mode",
        action="store_true",
        help="Render with inverted colors for dark backgrounds.",
    )
    parser.add_argument(
        "--class",
        dest="css_class",
        help='Set the class="..." attribute on the root <svg>.',
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"pypikchr {__version__} (pikchr {pikchr_version()})",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)

    if args.input is None or args.input == "-":
        source = sys.stdin.read()
    else:
        source = Path(args.input).read_text(encoding="utf-8")

    try:
        result = render(
            source,
            css_class=args.css_class,
            dark_mode=args.dark_mode,
        )
    except PikchrError as e:
        print(f"pikchr: {e.message}", file=sys.stderr)
        return 1

    if args.output is None or args.output == "-":
        sys.stdout.write(result.svg)
    else:
        Path(args.output).write_text(result.svg, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
