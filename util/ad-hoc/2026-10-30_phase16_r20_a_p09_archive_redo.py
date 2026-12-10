# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_archive_redo.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p09: round 19's lane-archive redo.

1. The redone outputs (r19_archive_{dryrun,run}.txt): equal to each other? their first lines (truncated)?
2. Each clobbered first-run output = its printed summary over the head of the full output: its first len(summary)
   bytes equal the summary, and the rest equals the redone output's rest.
3. The 22 files moved aside (o/first_run/archived/) equal bc31fc3c's archived copies byte for byte.
4. The excluded count: lines starting EXCLUDED in each redone output; the ARCHIVE lines.

Usage: python3 p09_archive_redo.py <tmp/phase16-round19> <util/ad-hoc at bc31fc3c>
"""

import sys
from pathlib import Path

r19, adhoc = Path(sys.argv[1]), Path(sys.argv[2])
dry, run = (r19 / "r19_archive_dryrun.txt").read_bytes(), (r19 / "r19_archive_run.txt").read_bytes()
print(f"1. redone dryrun {len(dry)} bytes, run {len(run)} bytes, identical: {dry == run}")
for ln in dry.decode().split("\n")[:3]:
    print("   head:", ln[:110])
for kind, out in (("dryrun", dry), ("run", run)):
    clob = (r19 / "o" / "first_run" / f"r19_archive_{kind}_clobbered.txt").read_bytes()
    summ = (r19 / "o" / f"r19_archive_{kind}_stdout.txt").read_bytes()
    print(f"2. {kind}: clobbered {len(clob)} bytes; summary {len(summ)} bytes; head == summary: {clob[:len(summ)] == summ}; "
          f"rest == redone rest: {clob[len(summ):] == out[len(summ):]}; whole equal to redone: {clob == out}")
    first = clob.decode(errors="replace").split("\n")[0]
    print(f"   clobbered first line: {first[:110]}")
moved = sorted((r19 / "o" / "first_run" / "archived").iterdir())
eq = [p.name for p in moved if (adhoc / p.name).read_bytes() == p.read_bytes()]
print(f"3. moved aside {len(moved)}; equal to bc31fc3c's copies: {len(eq)}; differing: {sorted(set(p.name for p in moved) - set(eq))}")
text = dry.decode()
lines = text.split("\n")
exc = [ln for ln in lines if ln.startswith("EXCLUDED")]
arc = [ln for ln in lines if ln.startswith("ARCHIVE")]
tot = [ln for ln in lines if ln.startswith("TOTAL")]
print(f"4. EXCLUDED lines {len(exc)}; ARCHIVE lines {len(arc)}; TOTAL: {tot}")
by_lane = {}
for ln in exc:
    parts = ln.split()
    by_lane[parts[1]] = by_lane.get(parts[1], 0) + 1
print("   EXCLUDED by lane:", by_lane)
