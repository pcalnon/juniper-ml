#!/usr/bin/env python3
"""Session 9: append the L1 note's "Landing edits, DATE (session 9)" subsection (sessions 3, 5, 7 and 8's precedent).

Third run (2026-12-13): replaces tmp/reeval/s9/l1_note_landing_entry.py, which still held session 8's entry text. The
entry's words are the v1.5 drafter's proposal as the fidelity review left it: the block of the census (lane V15's
patched copy of tmp/reeval/v1_5/version_mentions.txt, or the drafter's own where the review changed none) that starts
at the line "### Landing edits, {DATE} (session 9)" and ends before the census's "Every mention, by file" heading.
{DATE} is filled with the landing date. Run after the census's PRESENT and stale entries have been applied to the note
(tmp/reeval/s9c/version_mentions_apply.py): it refuses while the note still says l1_common "holds v1.4's since the pull
request that lands v1.4)". Usage (from the checkout root):
    python3 -B tmp/reeval/s9c/l1_note_landing_entry.py CENSUS DATE [--dry-run]
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
NOTE = ROOT / "notes" / "JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md"
START = "### Landing edits, {DATE} (session 9)"
END = "Every mention, by file"


def entry_from(census: str, date: str) -> str:
    lines = census.splitlines()
    starts = [i for i, line in enumerate(lines) if line == START]
    if len(starts) != 1:
        sys.exit(f"{len(starts)} lines equal {START!r} in the census")
    ends = [i for i in range(starts[0], len(lines)) if lines[i].startswith(END)]
    if not ends:
        sys.exit(f"no {END!r} heading after the entry")
    block = lines[starts[0]:ends[0]]
    while block and not block[-1].strip():
        block.pop()
    text = "\n".join(block).replace("{DATE}", date)
    if re.search(r"\{[A-Z0-9_]+\}", text):
        sys.exit("an unfilled fill-in is left in the entry")
    return "\n" + text + "\n"


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv[1:]
    if len(args) != 2 or not re.fullmatch(r"2026-12-(1[3-9]|2\d|3[01])", args[1]):
        sys.exit(__doc__)
    entry = entry_from(Path(args[0]).read_text(encoding="utf-8"), args[1])
    text = NOTE.read_text(encoding="utf-8")
    if "and holds v1.4's since the pull request that lands v1.4)" in text:
        sys.exit("the note still says l1_common holds v1.4's: apply the census first")
    if entry.splitlines()[1] in text:
        sys.exit("the subsection exists already")
    if not text.endswith("\n"):
        sys.exit("no final newline")
    new = text + entry
    print(f"{NOTE.relative_to(ROOT)} {hashlib.sha256(text.encode()).hexdigest()[:16]} -> {hashlib.sha256(new.encode()).hexdigest()[:16]}"
          f" ({len(entry.splitlines()) - 1} lines appended)")
    if not dry:
        NOTE.write_text(new, encoding="utf-8")
    print("dry run" if dry else "written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
