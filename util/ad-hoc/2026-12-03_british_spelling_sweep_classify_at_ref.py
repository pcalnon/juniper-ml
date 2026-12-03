#!/usr/bin/env python3
"""
Show how the British-spelling sweep classifies and decides each hit on one line of a file as it read at a git ref.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc — investigation (read-only: one git show)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (classify_lines, rule_decision); part 4 of the sweep
         (prompts/, juniper-ml#2762): its misses review found two code spans quoting a plan's tree comment, which
         this showed the tool converts in the plan at db60f1c15 (tree-comment) and keeps in the quotation (code)

A quotation's source may since have changed or gone. This lays the source file out as it read at REF, the way the
sweep lays out any document, and prints each mapped word on LINE with its context and the rule's decision, so a
reader can compare the quotation with its source as the sweep would have read it. No decisions file is applied.

Usage:
    python3 util/ad-hoc/2026-12-03_british_spelling_sweep_classify_at_ref.py GB_DICT REF PATH LINE
Run from the juniper-ml checkout. Exit 0 when LINE holds a mapped word, 1 when it holds none.
"""

from __future__ import annotations

import importlib.util
import subprocess  # nosec B404 - git show only
import sys
from pathlib import Path

TOOL = Path(__file__).resolve().parent / "2026-11-28_british_spelling_sweep.py"


def main(argv: list[str]) -> int:
    if len(argv) != 4 or not argv[3].isdigit():
        print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
        return 2
    gb_dict, ref, path, line_no = argv[0], argv[1], argv[2], int(argv[3])
    spec = importlib.util.spec_from_file_location("british_spelling_sweep", TOOL)
    sweep = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sweep)
    shown = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, check=True)  # nosec B603 B607
    lines = shown.stdout.decode("utf-8").split("\n")
    if not 1 <= line_no <= len(lines):
        print(f"{path} at {ref} has {len(lines)} lines", file=sys.stderr)
        return 2
    print(f"{path} at {ref}, line {line_no}: {lines[line_no - 1][:200]}")
    found = 0
    for hit in sweep.classify_lines(lines, sweep.load_mapping(Path(gb_dict))):
        if hit.idx == line_no - 1:
            found += 1
            decision, reason = sweep.rule_decision(hit.ctx, hit.word, lines[hit.idx], hit.start, hit.para, hit.para_start)
            print(f"  {hit.word} -> {hit.american}: context {hit.ctx}; rule: {decision} ({reason})")
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
