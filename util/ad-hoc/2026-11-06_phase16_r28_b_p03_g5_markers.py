#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28B (adversarial on round 27's changes: O13 and C6 with the owner's answer of 2026-11-06, round 26's record as corrected, item 29's .sha time, the G5 account at 97, the banners, the records, the pre-freeze HEAD move and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_g5_markers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28B probe p03: classify G5 marker lines in the freeze's util/ad-hoc/ files.

Reads file contents produced by `git show <rev>:<path>` into a directory (one file per path, '/' -> '__'),
so it never reads the working tree. A TOOL marker is the rewrite tool's MARKER as line 1, or line 2 after a
shebang; a HAND marker is any other line-1/line-2 comment that mentions gate G5; everything else that mentions
the marker text is a MENTION (a string or doc that quotes it).

Usage: python3 -I p03_g5_markers.py <dir-of-extracted-files>
"""
import sys
from pathlib import Path

TOOL = ("# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"
        " its home-directory path constants derive from Path.home(); --reverse restores the archived text.")


def main():
    d = Path(sys.argv[1])
    tool, hand, mention = [], [], []
    for f in sorted(d.iterdir()):
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        top = lines[:3]
        idx = 1 if top and top[0].startswith("#!") else 0
        first = lines[idx] if len(lines) > idx else ""
        name = f.name.replace("__", "/")
        if first == TOOL:
            tool.append(name)
        elif first.startswith("#") and "G5" in first:
            hand.append((name, first[:160]))
        elif any("G5" in ln and ln.lstrip().startswith("#") and ("Rewritten" in ln or "rewritten" in ln) for ln in lines[:12]):
            hand.append((name, "near-top: " + next(ln for ln in lines[:12] if "G5" in ln)[:150]))
        else:
            mention.append(name)
    print("TOOL", len(tool))
    print("HAND", len(hand))
    for n, l in hand:
        print("  HAND", n, "|", l)
    print("MENTION", len(mention))
    for n in mention:
        print("  MENTION", n)
    # per-round breakdown of tool markers
    rounds = {}
    for n in tool:
        base = n.split("/")[-1]
        key = base[:10] + ("_" + base.split("_")[2] if base.startswith("2026-10-10") is False and "_phase16_r" in base else "")
        if "_phase16_r" in base:
            key = base.split("_phase16_")[1].split("_")[0] + "_" + base.split("_phase16_")[1].split("_")[1]
        elif base.startswith("2026-10-10_phase12_"):
            key = "2026-10-10"
        rounds[key] = rounds.get(key, 0) + 1
    print("tool markers by round/lane:", dict(sorted(rounds.items())))


if __name__ == "__main__":
    main()
