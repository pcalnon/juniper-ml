#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14B (adversarial on round 13's changes: the G-TMP step's signed path through a DIRTY #2360, the log copies, the trio's run directory per command and 8211, canopy#776) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_trio_wording.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14B probe p07: is the trio's stop-or-restart procedure worded the same in the ledger and h1025?

Extracts, from the freeze's copies in ``c5/``, the span from "--down` and `--up` on its default ports, whose port
kills" to "never by" + "`util/kill_all_pythons.bash`" in the ledger's item 29 and in h1025's kill-rule bullet,
normalises whitespace, and prints a word-level diff (only the differing runs). Also prints whether key clauses
appear in the parent's O13 and the PR body draft.
"""

import difflib
import re
import sys
from pathlib import Path

C5 = Path(__file__).resolve().parent / "c5"


def norm(text):
    return re.sub(r"\s+", " ", text)


def span(text, start, end):
    i = text.index(start)
    j = text.index(end, i)
    return text[i:j]


def main():
    start = "`--up` on its default ports, whose port kills reach only"
    end = "never by `util/kill_all_pythons.bash`"
    ledger = norm((C5 / "ledger.md").read_text(encoding="utf-8"))
    h1025 = norm((C5 / "h1025.md").read_text(encoding="utf-8"))
    i37 = ledger.index("The one exception is the owner's own stop or restart")
    a = span(ledger[i37:], start, end).split(" ")
    b = span(h1025, start, end).split(" ")
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    print(f"ledger span {len(a)} words, h1025 span {len(b)} words, ratio {sm.ratio():.4f}")
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != "equal":
            print(f"  {tag}: ledger [{' '.join(a[i1:i2])}] | h1025 [{' '.join(b[j1:j2])}]")
    parent = (C5 / "parent.md").read_text(encoding="utf-8")
    pr = (C5 / "pr_body.md").read_text(encoding="utf-8")
    o13 = parent[parent.index("O13 who may stop or restart") : parent.index("O14 X8 release")]
    for name, t in (("O13", o13), ("PR body", pr)):
        tt = re.sub(r"\s+", " ", t)
        for clause in ("JUNIPER_E2E_RECURRENCE_PORT", ":8211` first", "set on each command", "never exported", "TMPDIR", "cmp -s", "/proc/<pid>/fd", "on its default ports", "stays held"):
            print(f"  {name}: {clause!r} {'present' if clause in tt else 'ABSENT'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
