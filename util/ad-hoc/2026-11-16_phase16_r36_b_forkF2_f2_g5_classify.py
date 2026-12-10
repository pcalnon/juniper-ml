#!/usr/bin/env python3
# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36B (adversarial on round 36's pre-launch pass and round 35's changes where they stand at b35c3e5e: the slip's paragraph, the gates clause, what was recorded and dropped, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing resume, the precedent and the budget, the recipe, the G5 account, C6 and O13, what lands next, whether round 35 got answered, and its record) (lane 'b').
# Its own probe, copied from the lane's scratch path 'forkF2/f2_g5_classify.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 (Lane 16P-R36B): classify the G5 markers from a ``git grep -n 'gate G5' <rev> -- util/ad-hoc`` listing.

A tool marker is a line, within a file's first 8 lines, that starts with
``# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:``;
a hand marker is a line, within its first 8 lines, that starts with ``# Edited `` and holds ``by hand for gate G5``.
Any other comment line within the first 8 lines that names gate G5 is printed as OTHER for inspection.
Prints per-round and per-lane counts, and the hand-marked files with their marker line numbers. Writes nothing.

Usage: f2_g5_classify.py <listing.txt>
"""
import re
import sys
from collections import Counter, defaultdict

TOOL = "# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py:"
RX = re.compile(r"^[0-9a-f]+:(util/ad-hoc/[^:]+):(\d+):(.*)$")


def round_lane(path):
    name = path.rsplit("/", 1)[-1]
    m = re.match(r"^\d{4}-\d{2}-\d{2}_phase16_r(\d+)_([a-z])_", name)
    if m:
        return f"r{int(m.group(1)):02d}", m.group(2)
    m = re.match(r"^(\d{4}-\d{2}-\d{2})_", name)
    return (m.group(1) if m else "?"), "-"


def main():
    tool, hand, other = {}, {}, defaultdict(list)
    with open(sys.argv[1], encoding="utf-8") as fh:
        for raw in fh:
            m = RX.match(raw.rstrip("\n"))
            if not m:
                continue
            path, ln, text = m.group(1), int(m.group(2)), m.group(3)
            if ln > 8:
                continue
            if text.startswith(TOOL):
                tool[path] = ln
            elif text.startswith("# Edited ") and "by hand for gate G5" in text:
                hand[path] = ln
            elif text.lstrip().startswith("#"):
                other[path].append(ln)
    both = set(tool) & set(hand)
    print(f"tool-marked files: {len(tool)}; hand-marked files: {len(hand)}; both: {len(both)}; union: {len(set(tool) | set(hand))}")
    ct, ch = Counter(), Counter()
    for p in tool:
        ct[round_lane(p)] += 1
    for p in hand:
        ch[round_lane(p)] += 1
    keys = sorted(set(ct) | set(ch))
    for k in keys:
        print(f"  {k[0]} lane {k[1]}: tool {ct.get(k, 0)}, hand {ch.get(k, 0)}")
    print("hand-marked files (marker line):")
    for p in sorted(hand):
        print(f"  {p} :{hand[p]}")
    if both:
        print("BOTH:", sorted(both))
    if other:
        print("OTHER comment lines naming gate G5 within the first 8 lines:")
        for p in sorted(other):
            print(f"  {p} {other[p]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
