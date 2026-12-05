#!/usr/bin/env python3
"""
Prove a TSV's diff against a base is nothing but mapped respellings, all inside one named column.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc — investigation (read-only; prints a report)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-28_british_spelling_sweep.py (load_mapping, match_case, WORD_RE; its `verify` reads only
         .md, .markdown and .txt files); the Overtoad's ruling of 2026-12-04 that the agent-written notes column of
         reports/e2e/<run>/statuses.tsv converts, applied by the sweep's follow-up PR

The sweep reads a --plain-text TSV as Markdown, so nothing in its layout keeps a conversion out of the row_id, status or
screenshots columns. This check compares each named TSV with its blob at BASE, line by line: the line count and the
header must be unchanged, and a changed line must have the same number of tab-separated fields, every field but
COLUMN byte-identical, and COLUMN differing only where a British word became its mapped American form with the same
case (the same pairing `verify` applies to Markdown).

It proves placement and form, not context: a respelling inside a quoted UI string, an element id or quoted output
within COLUMN passes, so a reader still reads each one. And it checks only the TSVs it is given: name every changed
document TSV (`git diff --name-only BASE -- '*.tsv'`, less the sweep's own decisions and pinned lists).

Usage:
    python3 util/ad-hoc/2026-12-04_british_spelling_sweep_tsv_column_check.py --gb-dict PATH [--base REF]
        [--column NAME] TSV [TSV ...]
Exit 0 when every change is explained; 1 when any is not; 2 on a usage error.
"""

from __future__ import annotations

import argparse
import collections
import importlib.util
import re
import subprocess  # nosec B404 - git show only
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TOOL = REPO / "util" / "ad-hoc" / "2026-11-28_british_spelling_sweep.py"


def load_tool():
    spec = importlib.util.spec_from_file_location("british_spelling_sweep", TOOL)
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    return tool


def field_respellings(tool, mapping: dict[str, str], old: str, new: str) -> list[tuple[str, str]] | None:
    """The (British, American) pairs that turn OLD into NEW, or None when anything else changed."""
    old_words, new_words = tool.WORD_RE.findall(old), tool.WORD_RE.findall(new)
    if len(old_words) != len(new_words) or re.sub(r"[A-Za-z]+", "", old) != re.sub(r"[A-Za-z]+", "", new):
        return None
    pairs = []
    for ow, nw in zip(old_words, new_words):
        if ow == nw:
            continue
        if ow.lower() not in mapping or nw != tool.match_case(ow, mapping[ow.lower()]):
            return None
        pairs.append((ow, nw))
    return pairs


def check_file(tool, mapping: dict[str, str], base: str, name: str, column: str, pairs: collections.Counter) -> tuple[int, list[str]]:
    """(respellings found, problems) for one TSV."""
    shown = subprocess.run(["git", "-C", str(REPO), "show", f"{base}:{name}"], capture_output=True, check=False)  # nosec B603 B607
    if shown.returncode != 0:
        return 0, [f"{name}: not in {base}"]
    old_lines = shown.stdout.decode("utf-8").split("\n")
    with (REPO / name).open(encoding="utf-8", newline="") as fh:
        new_lines = fh.read().split("\n")
    if len(old_lines) != len(new_lines):
        return 0, [f"{name}: {len(old_lines)} lines at {base}, {len(new_lines)} now"]
    if old_lines[0] != new_lines[0]:
        return 0, [f"{name}: the header changed"]
    header = old_lines[0].split("\t")
    if column not in header:
        return 0, [f"{name}: no {column!r} column in the header {header}"]
    col = header.index(column)
    found, problems = 0, []
    for number, (old, new) in enumerate(zip(old_lines, new_lines), 1):
        if old == new:
            continue
        old_fields, new_fields = old.split("\t"), new.split("\t")
        if len(old_fields) != len(new_fields):
            problems.append(f"{name}:{number}: {len(old_fields)} fields at {base}, {len(new_fields)} now")
            continue
        moved = [header[i] if i < len(header) else str(i + 1) for i, (a, b) in enumerate(zip(old_fields, new_fields)) if a != b and i != col]
        if moved:
            problems.append(f"{name}:{number}: changed outside {column}: {moved}")
            continue
        respelled = field_respellings(tool, mapping, old_fields[col], new_fields[col])
        if respelled is None:
            problems.append(f"{name}:{number}: {column} changed by more than mapped respellings")
            continue
        pairs.update(respelled)
        found += len(respelled)
    return found, problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--gb-dict", type=Path, required=True, help="codespell's dictionary_en-GB_to_en-US.txt")
    parser.add_argument("--base", default="HEAD", help="what each TSV is compared with (default: HEAD)")
    parser.add_argument("--column", default="notes", help="the one column a conversion may touch (default: notes)")
    parser.add_argument("tsv", nargs="+", help="tracked TSV files, relative to the repository root")
    args = parser.parse_args(argv)
    tool = load_tool()
    mapping = tool.load_mapping(args.gb_dict)
    pairs: collections.Counter = collections.Counter()
    total, failures = 0, []
    for name in args.tsv:
        found, problems = check_file(tool, mapping, args.base, name, args.column, pairs)
        total += found
        failures += problems
        print(f"{name}: {found} respelling(s) in {args.column}{'; ' + str(len(problems)) + ' problem(s)' if problems else ''}")
    print(f"total: {total} respelling(s) in {len(args.tsv)} file(s), {len(pairs)} distinct pair(s): {', '.join(f'{b}->{a} {n}' for (b, a), n in sorted(pairs.items()))}")
    for problem in failures:
        print(f"  UNEXPLAINED {problem}")
    print(f"unexplained changes: {len(failures)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
