#!/usr/bin/env python3
# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/email_shape_where.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For a file and line, print booleans only: whether the line holds an email shape, whether that shape is GitHub's
ssh target (git + '@' + github.com), the nearest preceding '##'/'###'/bold-lead heading, and nearby bold labels.
Never prints the line's text."""
import re
import sys

path, line_no = sys.argv[1], int(sys.argv[2])
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+")
TARGET = "git" + "@" + "github.com"
with open(path, encoding="utf-8") as fh:
    lines = fh.read().split("\n")
ln = lines[line_no - 1]
shapes = EMAIL.findall(ln)
print(f"line {line_no}: email shapes {len(shapes)}; all are GitHub's ssh target: {all(s.startswith(TARGET) for s in shapes)}")
for i in range(line_no - 1, 0, -1):
    t = lines[i - 1]
    if t.startswith("## ") or t.startswith("### "):
        print(f"nearest heading above: line {i}: {t[:90]}")
        break
for i in range(line_no - 1, max(0, line_no - 15), -1):
    m = re.match(r"\s*[-*]?\s*\*\*([^*]{1,40})\*\*", lines[i - 1])
    if m:
        print(f"nearest bold label above: line {i}: {m.group(1)}")
        break
# every line of the file holding an email shape
allhits = [i for i, t in enumerate(lines, 1) if EMAIL.search(t)]
print(f"all lines with an email shape: {allhits}")
