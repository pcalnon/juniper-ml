# Archived 2026-10-29: Phase 16 review, round 16, Lane 16P-R16B (adversarial on round 15's changes: the drivers' defaults at the next relaunch, the re-arm with an explicit body, the figures from the regeneration, the trio's log copy, a restarted leg's copy) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_ci_suite_count.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): sys (from `import sys`).
"""Count unittest suites in ci.yml's regression step: each side, and the union of the merge-tree conflict."""
import re
from pathlib import Path

X = Path(__file__).resolve().parent / "x"
PAT = re.compile(r"python3? -m unittest\s+(?:-v\s+)?(tests[/.][\w/.]+)")


def suites(text):
    return [m.group(1) for m in PAT.finditer(text)]


for name in ("ci_96c5.yml.txt", "ci_c535.yml.txt"):
    s = suites((X / name).read_text())
    print(name, "invocations", len(s), "unique", len(set(s)))

lines = (X / "ci_mt.yml.txt").read_text().splitlines()
ours, theirs, common = [], [], []
state = None
for ln in lines:
    if ln.startswith("<<<<<<<"):
        state = "o"; continue
    if ln.startswith("=======") and state == "o":
        state = "t"; continue
    if ln.startswith(">>>>>>>"):
        state = None; continue
    (ours if state == "o" else theirs if state == "t" else common).append(ln)
c = suites("\n".join(common)); o = suites("\n".join(ours)); t = suites("\n".join(theirs))
print("common", len(c), "ours", o, "theirs", t)
print("union unique", len(set(c) | set(o) | set(t)))
print("conflict block:")
for ln in lines[1465:1490]:
    print("   ", ln[:200])
