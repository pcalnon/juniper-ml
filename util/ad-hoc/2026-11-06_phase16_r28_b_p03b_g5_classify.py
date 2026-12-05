#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28B (adversarial on round 27's changes: O13 and C6 with the owner's answer of 2026-11-06, round 26's record as corrected, item 29's .sha time, the G5 account at 97, the banners, the records, the pre-freeze HEAD move and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03b_g5_classify.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28B probe p03b: classify G5 marker lines in an extracted util/ad-hoc/ tree (from `git archive`).

TOOL = the rewrite tool's MARKER as line 1, or line 2 after a shebang.
HAND = a file among the given name list (the files a hand edit is recorded for) whose top lines carry a
       comment naming G5 that is not the tool's marker.
Prints counts by round/lane, and every file that mentions 'gate G5' in its first five lines.

Usage: python3 -I p03b_g5_classify.py <extracted util/ad-hoc dir>
"""
import re
import sys
from pathlib import Path

TOOL = ("# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"
        " its home-directory path constants derive from Path.home(); --reverse restores the archived text.")


def key_of(name):
    if name.startswith("2026-10-10_phase12_"):
        return "2026-10-10"
    m = re.search(r"_phase16_(r\d+)_([a-z]+)_", name)
    if m:
        return m.group(1) + "_" + m.group(2)
    return "other:" + name


def main():
    d = Path(sys.argv[1])
    tool, top5 = [], []
    for f in sorted(d.iterdir()):
        if not f.is_file() or f.suffix != ".py":
            continue
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        idx = 1 if lines and lines[0].startswith("#!") else 0
        first = lines[idx] if len(lines) > idx else ""
        if first == TOOL:
            tool.append(f.name)
        elif any(("G5" in ln) for ln in lines[:5]):
            hit = next(ln for ln in lines[:5] if "G5" in ln)
            top5.append((f.name, hit[:170]))
    by = {}
    for n in tool:
        k = key_of(n)
        by[k] = by.get(k, 0) + 1
    print("TOOL markers:", len(tool))
    print("  by round/lane:", dict(sorted(by.items())))
    print("Other files naming G5 in their first five lines:", len(top5))
    for n, h in top5:
        print("  ", key_of(n), n, "|", h)


if __name__ == "__main__":
    main()
