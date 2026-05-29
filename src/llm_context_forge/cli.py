from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .packer import DEFAULT_EXCLUDES, PackOptions, pack_paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="context-forge",
        description="Pack project files into a redacted, token-aware context bundle for LLMs.",
    )
    parser.add_argument("paths", nargs="*", help="Files or directories to pack. Defaults to '.'.")
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=8_000,
        help="Maximum estimated tokens to include. Default: 8000.",
    )
    parser.add_argument(
        "--include",
        action="append",
        default=[],
        metavar="PATTERN",
        help="Only include files matching this glob. Can be used multiple times.",
    )
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="PATTERN",
        help="Exclude files matching this glob in addition to defaults.",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format. Default: markdown.",
    )
    parser.add_argument("--output", metavar="PATH", help="Write output to a file.")
    parser.add_argument(
        "--no-redact",
        action="store_true",
        help="Disable secret redaction. Only use for trusted local outputs.",
    )
    parser.add_argument(
        "--show-skipped",
        action="store_true",
        help="Include skipped files and reasons in the output.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.max_tokens < 1:
        parser.error("--max-tokens must be greater than zero")

    options = PackOptions(
        max_tokens=args.max_tokens,
        include=tuple(args.include),
        exclude=DEFAULT_EXCLUDES + tuple(args.exclude),
        redact=not args.no_redact,
        show_skipped=args.show_skipped,
    )
    result = pack_paths(args.paths or ["."], options)

    if args.format == "json":
        output = result.to_json(show_skipped=args.show_skipped)
    else:
        output = result.to_markdown(show_skipped=args.show_skipped)

    if args.output:
        Path(args.output).write_text(output, encoding="utf-8")
    else:
        sys.stdout.write(output)

    return 0

