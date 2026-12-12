#!/usr/bin/env python3
"""Session 8: apply the version census's PRESENT edits to the L1 and L4 notes (v1.3 to v1.4). The census's section of
statements "made stale by the rulings of 2026-12-11T22:32:51Z" is NOT applied here: they describe the catalog as part
5's review edited it, true until line L1's catalog re-edit, whose note version (v0.13) takes them.

The census is the drafter's tmp/reeval/v1_4/version_mentions.txt, or lane V14's patched copy of it. Entries are read
from its sections "PRESENT -- the new text for each" and "Not version mentions, but made false ..."; an entry starts
with "<path>:<line>" and holds one or more "  old: " / "  new: " pairs, a literal "\\n" standing for a newline. Only
entries for the two notes below are applied: the README, the L2 and L3 notes and the plan have their own editors
(tmp/reeval/s8/readme_edits.py, note_pin_edits.py, apply_plan_v0_10.py). Fill-ins: {V1_4_SHA256}, {DATE},
{V1_4_RECORD}. Each old must occur exactly once in its file as edited so far, or nothing is written. Usage (from the
checkout root):
    python3 -B tmp/reeval/s8/version_mentions_apply.py CENSUS DATE V1_4_SHA256 [--dry-run]
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
L1 = "notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-AND-EQUITIES-FORECASTING-LITERATURE-REVIEW.md"
L4 = "notes/JUNIPER_2026-12-07_JUNIPER-RECURRENCE_LMU-KNOWN-GOOD-IMPLEMENTATION-COMPARISON.md"
TARGETS = (L1, L4)
RECORD = "reports/2026-12-03_lmu-skill-reevaluation/validation/prereg_v1_4_record.md"
SECTIONS = ("PRESENT -- the new text for each", "Not version mentions, but made false")
ENTRY = re.compile(r"^((?:notes|reports)/\S+?):(\d+)")


def parse(census: str) -> list[tuple[str, str, str]]:
    """(path, old, new) in census order, from the two sections only."""
    out: list[tuple[str, str, str]] = []
    lines = census.splitlines()
    # a section heading is the paragraph that ends just above a line of dashes; its title is the paragraph's first line
    titles: dict[int, str] = {}
    for j, line in enumerate(lines):
        if line.startswith("-----") and j > 0 and lines[j - 1].strip():
            start = j - 1
            while start > 0 and lines[start - 1].strip():
                start -= 1
            titles[j] = lines[start]
    active = False
    path = None
    old = None
    for i, line in enumerate(lines):
        if i in titles:
            active = titles[i].startswith(SECTIONS)
            path = None
            continue
        if not active:
            continue
        m = ENTRY.match(line)
        if m:
            path, old = m.group(1), None
            continue
        if path is None:
            continue
        if line.startswith("  old: "):
            old = line[len("  old: "):]
        elif line.startswith("  new: ") and old is not None:
            out.append((path, old, line[len("  new: "):]))
            old = None
    return out


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv[1:]
    if len(args) != 3 or len(args[2]) != 64:
        sys.exit(__doc__)
    census, date, v14 = Path(args[0]).read_text(encoding="utf-8"), args[1], args[2]
    fill = {"{V1_4_SHA256}": v14, "{DATE}": date, "{V1_4_RECORD}": RECORD}
    texts = {p: (ROOT / p).read_text(encoding="utf-8") for p in TARGETS}
    applied = {p: 0 for p in TARGETS}
    for path, old, new in parse(census):
        if path not in texts:
            continue
        old = old.replace("\\n", "\n")
        new = new.replace("\\n", "\n")
        for key, value in fill.items():
            new = new.replace(key, value)
        if re.search(r"\{[A-Z0-9_]+\}", new):
            sys.exit(f"{path}: an unfilled fill-in is left in {new[:90]!r}")
        k = texts[path].count(old)
        if k != 1:
            sys.exit(f"{path}: {k} occurrences of {old[:90]!r}")
        texts[path] = texts[path].replace(old, new)
        applied[path] += 1
    for path in TARGETS:
        before = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
        after = hashlib.sha256(texts[path].encode("utf-8")).hexdigest()
        print(f"{path}: {applied[path]} edits, {before[:16]} -> {after[:16]}")
        if not dry:
            (ROOT / path).write_text(texts[path], encoding="utf-8")
    print("dry run" if dry else "written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
