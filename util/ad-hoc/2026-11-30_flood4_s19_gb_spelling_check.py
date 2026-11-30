#!/usr/bin/env python3
"""
Report British spellings in the lines a change ADDS, against codespell's en-GB -> en-US dictionary.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 19)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- a pre-open check for the session's pull requests (the Overtoad's American-spelling ruling of 2026-11-29)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (the repository-wide sweep, which converts what is already there)

Why
---
The sweep converts the British spellings a file already holds; it cannot stop a new pull request from adding one.
Ruling 50's round-2 validator found two the session's own hand edits had added ("honoured"). This lists every such
word in added lines only, so text that ``main`` already carries is not reported here (the sweep owns that).

What it does
------------
Each positional argument is ``NEW`` or ``BASE:NEW``. For ``BASE:NEW`` the added lines are those of NEW that a
``difflib`` comparison does not match in BASE; for a bare ``NEW`` (a new file, a PR text) every line counts. Each word
of those lines is looked up, lowercased, in ``--dict`` (codespell's ``dictionary_en-GB_to_en-US.txt``). A word inside
a URL or a code span is still reported: decide those by hand. Prints ``path:line: word -> suggestion`` per hit and a
count; exit 0 when there is none, 1 otherwise.

Usage
-----
    python3 util/ad-hoc/2026-11-30_flood4_s19_gb_spelling_check.py --dict FILE [BASE:]NEW [[BASE:]NEW ...]
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path

WORD = re.compile(r"[A-Za-z]+")


def load(path: Path) -> dict[str, str]:
    table = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "->" in line:
            gb, us = line.split("->", 1)
            table[gb.strip().lower()] = us.strip()
    return table


def added_lines(base: Path | None, new: Path) -> list[tuple[int, str]]:
    new_lines = new.read_text(encoding="utf-8", errors="replace").splitlines()
    if base is None:
        return list(enumerate(new_lines, 1))
    base_lines = base.read_text(encoding="utf-8", errors="replace").splitlines()
    out = []
    for tag, _i1, _i2, j1, j2 in difflib.SequenceMatcher(a=base_lines, b=new_lines, autojunk=False).get_opcodes():
        if tag in ("replace", "insert"):
            out.extend((j + 1, new_lines[j]) for j in range(j1, j2))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--dict", required=True, type=Path)
    ap.add_argument("files", nargs="+")
    args = ap.parse_args()
    table = load(args.dict)
    hits = 0
    for spec in args.files:
        base, new = (spec.split(":", 1) if ":" in spec else (None, spec))
        for line_num, text in added_lines(Path(base) if base else None, Path(new)):
            for word in WORD.findall(text):
                if word.lower() in table:
                    hits += 1
                    print(f"{new}:{line_num}: {word} -> {table[word.lower()]}")
    print(f"{hits} British spelling(s) in added lines across {len(args.files)} file(s)")
    return 0 if hits == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
