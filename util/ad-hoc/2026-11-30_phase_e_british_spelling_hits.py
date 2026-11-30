#!/usr/bin/env python3
"""
List the British spellings in named Markdown files (tracked or not), each with its line, word, American form and context.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- one-off (the Phase E backup runbook's American-spelling pass, before its round 3)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (the repository sweep; its word mapping is reused here);
    notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_BACKUP-PHASE-E-RUNBOOK.md (the document checked)

Why
---
The repository sweep scans tracked Markdown only, and the Phase E runbook is not tracked until its pull request lands.
This reads the same mapping (codespell's en-GB to en-US dictionary, plus the sweep's EXTRA_WORDS, review-only words and
overrides, through the sweep's own load_mapping) and reports every hit in the files named, so each can be decided by
the sweep's rule: juniper-ml's own prose converts; a verbatim quotation of code, of tool output, of another repository
or of an external source keeps its source's spelling.

Context classes: prose; code-span (inside `...` on the line); fence (inside a ``` or ~~~ block). A hit on a fenced line
that starts with "#" is reported as fence-comment, since the runbook's "#" lines are its own prose unless they quote
output. The classes are line-local hints, not the sweep's layout pass: a code span that wraps a line, a fence indented
inside a list item, a trailing "# ..." on a command line and a quotation are not recognized. So read every hit in
context before deciding it. Words are split on every non-letter, as the sweep splits them, so a possessive's stem is
checked too.

Usage
-----
    python3 util/ad-hoc/2026-11-30_phase_e_british_spelling_hits.py --gb-dict DICT FILE [FILE ...]

Exit: 0 no hit; 1 at least one hit; 2 usage or an unreadable input.
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from pathlib import Path

SWEEP = Path(__file__).resolve().parent / "2026-11-28_british_spelling_sweep.py"
WORD = re.compile(r"[A-Za-z]+")  # the sweep's WORD_RE: split on every non-letter, so "behaviour's" yields "behaviour"
FENCE = re.compile(r"^\s{0,3}(```|~~~)")


def _load_sweep():
    spec = importlib.util.spec_from_file_location("british_spelling_sweep", SWEEP)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load {SWEEP}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _code_spans(line: str) -> list[tuple[int, int]]:
    spans, i = [], 0
    while True:
        start = line.find("`", i)
        if start < 0:
            return spans
        run = len(line[start:]) - len(line[start:].lstrip("`"))
        end = line.find("`" * run, start + run)
        if end < 0:
            return spans
        spans.append((start, end + run))
        i = end + run


def _american(british: str, word: str) -> str:
    if word.isupper():
        return british.upper()
    if word[:1].isupper():
        return british[:1].upper() + british[1:]
    return british


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n", 1)[0])
    parser.add_argument("--gb-dict", required=True, type=Path, help="codespell's dictionary_en-GB_to_en-US.txt")
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args(argv)
    try:
        mapping = _load_sweep().load_mapping(args.gb_dict)
    except (OSError, ImportError, AttributeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    hits = 0
    for path in args.files:
        try:
            lines = path.read_text(encoding="utf-8").split("\n")
        except OSError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        in_fence = False
        for number, line in enumerate(lines, 1):
            if FENCE.match(line):
                in_fence = not in_fence
                continue
            spans = [] if in_fence else _code_spans(line)
            for match in WORD.finditer(line):
                word = match.group(0)
                american = mapping.get(word.lower())
                if american is None:
                    continue
                if in_fence:
                    context = "fence-comment" if line.lstrip().startswith("#") else "fence"
                elif any(a <= match.start() < b for a, b in spans):
                    context = "code-span"
                else:
                    context = "prose"
                hits += 1
                print(f"{path.name}:{number}:{match.start() + 1}\t{context}\t{word}\t{_american(american, word)}")
    print(f"hits: {hits}", file=sys.stderr)
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
