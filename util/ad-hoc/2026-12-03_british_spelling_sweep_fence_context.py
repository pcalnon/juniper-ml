#!/usr/bin/env python3
"""
For each fence hit a British-spelling sweep review lists, show the fence it sits in: what precedes the fence, the
opener, and the hit line.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc — investigation (reads review.tsv and the documents it names)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (apply's review.tsv lists every fence hit);
         part 4 of the sweep (prompts/, juniper-ml#2762), which read its 25 fence hits this way

The rulings convert juniper-ml prose inside a fence and comments inside fenced code (the Overtoad, 2026-11-30), and
keep code, quoted tool output and file names. Which one a fence hit is depends on the fence: a handoff's goal block
under "## Goal", a bash block, a measured transcript. This prints, per hit, the nearest non-blank line before the
opener, the opener with its info string and how far into the fence the hit sits, and the hit line itself.

Usage:
    python3 util/ad-hoc/2026-12-03_british_spelling_sweep_fence_context.py REVIEW_TSV
Run from the checkout the review describes.
"""

from __future__ import annotations

import sys
from pathlib import Path

FENCE_MARKS = ("```", "~~~")


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
        return 2
    rows = [line.split("\t") for line in Path(argv[0]).read_text(encoding="utf-8").splitlines()[1:] if line]
    cache: dict[str, list[str]] = {}
    for row in rows:
        path, line_no, word, occurrence, context = row[0], int(row[1]), row[3], row[4], row[6]
        if context != "fence":
            continue
        lines = cache.setdefault(path, Path(path).read_text(encoding="utf-8").split("\n"))
        opener = next((i for i in range(line_no - 2, -1, -1) if lines[i].lstrip().startswith(FENCE_MARKS)), None)
        print(f"== {path}:{line_no} {word}#{occurrence}")
        if opener is not None:
            before = next((lines[j].strip() for j in range(opener - 1, -1, -1) if lines[j].strip()), "")
            print(f"   before the fence (line {opener}): {before[:170]}")
            print(f"   opener (line {opener + 1}): {lines[opener].strip()[:40]}  [{line_no - opener - 1} lines in]")
        print(f"   hit: {lines[line_no - 1].strip()[:170]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
