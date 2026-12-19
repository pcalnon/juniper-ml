#!/usr/bin/env python3
# =============================================================================
# Project:       Juniper
# Sub-Project:   juniper-ml
# Application:   util/ad-hoc (single-use)
# File:          2026-12-05_terraform_primer_wrap_long_lines.py
# Author:        Paul Calnon
# Version:       0.1.0
# License:       MIT License
# Description:   Split prose lines longer than markdownlint's 512-character limit
#                at sentence boundaries, without changing the rendered document.
# =============================================================================
"""Wrap overlong prose lines of a Markdown file at sentence boundaries.

Only prose is touched: fenced code blocks, table rows, headings and HTML comments
are left alone. A list item's continuation lines are indented to its content
column, so they stay inside the item. A split happens only at whitespace that
follows ``.``, ``!``, ``?`` or ``)`` and precedes an uppercase letter, a backtick,
a double quote, an opening parenthesis or ``**``, and only where the backticks
before it are balanced, so no inline code span is cut. Each rewritten line is
checked: its pieces, joined with single spaces, must equal the original.

Usage:
    python3 util/ad-hoc/2026-12-05_terraform_primer_wrap_long_lines.py FILE [--limit 512] [--target 400] [--check]

``--check`` reports what would change and exits 1 if anything would.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

BOUNDARY = re.compile(r"(?<=[.!?)])\s+(?=[A-Z`\"(]|\*\*)")
LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])(\s+)")
FENCE = re.compile(r"^\s*(```|~~~)")


def split_points(text: str) -> list[int]:
    """Return whitespace-run start offsets where a sentence may be split."""
    points = []
    for match in BOUNDARY.finditer(text):
        if text[: match.start()].count("`") % 2 == 0:
            points.append(match.start())
    return points


def wrap_line(line: str, limit: int, target: int) -> list[str]:
    """Return the pieces of one overlong prose line (a single piece if it cannot split)."""
    item = LIST_ITEM.match(line)
    indent = " " * len(item.group(0)) if item else re.match(r"^\s*", line).group(0)
    pieces: list[str] = []
    rest = line
    first = True
    while len(rest) > limit:
        prefix_len = 0 if first else len(indent)
        candidates = [p for p in split_points(rest) if p > prefix_len]
        fitting = [p for p in candidates if p <= target] or [p for p in candidates if p <= limit]
        if not fitting:
            break
        cut = fitting[-1]
        pieces.append(rest[:cut].rstrip())
        rest = indent + rest[cut:].lstrip()
        first = False
    pieces.append(rest)
    joined = " ".join(p.strip() for p in pieces)
    if joined != line.strip():
        raise SystemExit(f"internal error: wrapping changed the text of: {line[:80]}")
    return pieces


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", type=Path)
    parser.add_argument("--limit", type=int, default=512)
    parser.add_argument("--target", type=int, default=400)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    lines = args.file.read_text(encoding="utf-8").split("\n")
    out: list[str] = []
    in_fence = False
    changed = unsplittable = 0
    for number, line in enumerate(lines, 1):
        if FENCE.match(line):
            in_fence = not in_fence
            out.append(line)
            continue
        stripped = line.lstrip()
        prose = not in_fence and not stripped.startswith(("|", "#", "<!--", ">"))
        if prose and len(line) > args.limit:
            pieces = wrap_line(line, args.limit, args.target)
            if len(pieces) == 1:
                unsplittable += 1
                print(f"line {number}: {len(line)} chars, no sentence boundary to split at", file=sys.stderr)
            else:
                changed += 1
                print(f"line {number}: {len(line)} chars -> {len(pieces)} lines ({', '.join(str(len(p)) for p in pieces)})")
            out.extend(pieces)
        else:
            out.append(line)
    if in_fence:
        raise SystemExit("unbalanced code fence; nothing written")
    print(f"{changed} line(s) wrapped, {unsplittable} left as they were")
    if args.check:
        return 1 if changed else 0
    if changed:
        args.file.write_text("\n".join(out), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
