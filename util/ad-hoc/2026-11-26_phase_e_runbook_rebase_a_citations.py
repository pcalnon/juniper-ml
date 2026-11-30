"""
Re-base a document's [A:n] line citations from one version of the cited file to another, matching lines by content.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-26
Status: ad-hoc — one-off (the Phase E backup runbook's [A] citations, after the same PR edits [A])
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_BACKUP-PHASE-E-RUNBOOK.md (the citing document);
    notes/JUNIPER_2026-10-03_JUNIPER-ECOSYSTEM_BACKUP-SYSTEM-STATE-ASSESSMENT-AND-RECOVERY-PLAN.md ([A], the cited file)

A citation is the key (default "A") then ":" then a line number or a range "n-m", wherever the key is not preceded by a
letter, digit or underscore (so "[A:605]", "[A:379; A:416;" and a line-initial "A:26]" all count, and "RD:493" does not).
Each cited line of OLD is mapped to NEW through difflib's matching blocks (lines in an equal run keep their content). A
cited line that OLD and NEW do not share (an edited or deleted line) is reported as UNMAPPED and left as it is, and the
run exits 1 without writing unless --allow-unmapped. The document is never modified in place: the result goes to --out.

Usage:
    python3 util/ad-hoc/2026-11-26_phase_e_runbook_rebase_a_citations.py --doc IN.md --old A_OLD.md --new A_NEW.md --out OUT.md
        [--key A] [--allow-unmapped]

Exit: 0 written; 1 an unmapped citation (nothing written); 2 usage or an unreadable input.
"""

from __future__ import annotations

import argparse
import difflib
import re
import sys
from pathlib import Path


def line_map(old_lines: list[str], new_lines: list[str]) -> dict[int, int]:
    """1-based old line -> 1-based new line, for lines in difflib's equal blocks only."""
    matcher = difflib.SequenceMatcher(a=old_lines, b=new_lines, autojunk=False)
    mapping: dict[int, int] = {}
    for block in matcher.get_matching_blocks():
        for k in range(block.size):
            mapping[block.a + k + 1] = block.b + k + 1
    return mapping


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n", 1)[0])
    parser.add_argument("--doc", required=True)
    parser.add_argument("--old", required=True, help="the cited file at the version the citations were written against")
    parser.add_argument("--new", required=True, help="the cited file at the version to re-base onto")
    parser.add_argument("--out", required=True)
    parser.add_argument("--key", default="A")
    parser.add_argument("--allow-unmapped", action="store_true")
    args = parser.parse_args(argv)

    try:
        doc = Path(args.doc).read_text(encoding="utf-8")
        old_lines = Path(args.old).read_text(encoding="utf-8").splitlines()
        new_lines = Path(args.new).read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if Path(args.doc).resolve() == Path(args.out).resolve():
        print("refused: --out must differ from --doc", file=sys.stderr)
        return 2

    mapping = line_map(old_lines, new_lines)
    pattern = re.compile(rf"(?<![A-Za-z0-9_]){re.escape(args.key)}:(\d+)(?:-(\d+))?")
    changed, kept, unmapped = [], 0, []

    def repl(match: re.Match[str]) -> str:
        nonlocal kept
        first = int(match.group(1))
        last = int(match.group(2)) if match.group(2) else None
        new_first = mapping.get(first)
        new_last = mapping.get(last) if last is not None else None
        if new_first is None or (last is not None and new_last is None):
            unmapped.append(match.group(0))
            return match.group(0)
        text = f"{args.key}:{new_first}" + (f"-{new_last}" if last is not None else "")
        if text == match.group(0):
            kept += 1
        else:
            changed.append(f"{match.group(0)} -> {text}")
        return text

    result = pattern.sub(repl, doc)
    for item in changed:
        print(f"moved     {item}")
    for item in unmapped:
        print(f"UNMAPPED  {item}")
    print(f"summary: {len(changed)} moved, {kept} unchanged, {len(unmapped)} unmapped")
    if unmapped and not args.allow_unmapped:
        print("nothing written", file=sys.stderr)
        return 1
    Path(args.out).write_text(result, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
