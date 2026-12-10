#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'ci_unittest_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R33B probe: classify ci.yml's `python3 -m unittest` lines: single-suite lines, and the others with their
job, and whether the suites the others run are among the single-suite lines.

Usage: python3 ci_unittest_lines.py <ci.yml>
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


text = _p16_read(sys.argv[1], encoding="utf-8").splitlines()
job = None
single = {}
others = []
for i, line in enumerate(text, 1):
    m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", line)
    if m:
        job = m.group(1)
    if "python3 -m unittest" not in line:
        continue
    s = line.strip()
    m2 = re.fullmatch(r"(?:- )?(?:run: )?python3 -m unittest (-v )?(tests[/.][\w/.]+?)(?:\.py)?", s)
    if m2:
        single.setdefault(m2.group(2).replace("/", ".").removesuffix(".py"), []).append((i, job))
    else:
        others.append((i, job, s[:200]))
print("lines", sum(len(v) for v in single.values()) + len(others))
print("single-suite lines", sum(len(v) for v in single.values()), "distinct suites", len(single))
dups = {k: v for k, v in single.items() if len(v) > 1}
print("suites named on more than one single-suite line", dups)
print("other lines:")
for i, j, s in others:
    print(f"  :{i} job={j} {s}")
# context of each other line
for i, j, s in others:
    print(f"--- context of :{i}")
    for k in range(max(1, i - 12), min(len(text), i + 3) + 1):
        print(f"{k}: {text[k-1][:180]}")
