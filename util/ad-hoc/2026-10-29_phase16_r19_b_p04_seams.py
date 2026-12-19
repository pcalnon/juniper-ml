#!/usr/bin/env python3
# Archived 2026-10-29: Phase 16 review, round 19, Lane 16P-R19B (adversarial on round 18's changes: the f039 relaunch's bar, the apply bar's reach, the canopy log's readers, f008 in a step list, the email-free reads of #2360's request, the menu, the G5 totals and the PR body draft's exception) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p04_seams.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R19B probe 4: short lines at the seams of round 18's rewrapped windows.

For each hunk of a zero-context diff (git diff -U0 8471c092 7b300397 -- <files>), take the hunk's last added line and
the unchanged line after it in the file at 7b300397 (given as <file>=<extracted copy> pairs). Report the seam when the
added line is shorter than the width by more than the next line's first word plus a space, and the next line continues
the same paragraph (not blank, not a list start, heading, table or block line).
Usage: p04_seams.py <u0.diff> <width> <repo-path>=<local copy> [...]
"""
import re
import sys
from pathlib import Path


def main() -> int:
    diff = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    width = int(sys.argv[2])
    copies = dict(a.split("=", 1) for a in sys.argv[3:])
    texts = {k: Path(v).read_text(encoding="utf-8").splitlines() for k, v in copies.items()}
    cur = None
    hunks = []
    for ln in diff:
        if ln.startswith("+++ b/"):
            cur = ln[6:]
        elif ln.startswith("@@") and cur in texts:
            m = re.search(r"\+(\d+)(?:,(\d+))?", ln)
            start, cnt = int(m.group(1)), int(m.group(2) or "1")
            if cnt:
                hunks.append((cur, start, cnt))
    for f, start, cnt in hunks:
        lines = texts[f]
        last = start + cnt - 1
        if last >= len(lines):
            continue
        a, b = lines[last - 1], lines[last]
        bs = b.strip()
        if not bs or re.match(r"^([-*]|\d+\.)\s", bs) or bs.startswith(("#", "|", ">", "```")):
            continue
        first = bs.split(" ", 1)[0]
        if len(a) + 1 + len(first) <= width:
            print(f"{f}:{last} len={len(a)} then :{last + 1} begins {first!r} ({len(first)}): {a.strip()[:70]!r}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
