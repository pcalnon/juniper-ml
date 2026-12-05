#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE2/e2_g5_reverse.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork E2 of Lane 16P-R34A: rerun the G5 tool's --reverse on round 33's fifteen tool-rewritten probes as archived at
4963cb52 and compare each output with its kept before copy; and run its --self-test. The tool is a scratch copy
(g5tool/home_path_literal_rewrite.py, copied from ref_4963); --reverse prints and writes nothing.

usage: e2_g5_reverse.py <scratch tool> <ref_4963 util/ad-hoc> <tmp/phase16-round33/g5_before>
"""
import os
import subprocess
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


tool, adhoc, before = sys.argv[1], sys.argv[2], sys.argv[3]
names = sorted(f for f in os.listdir(before) if f.endswith(".py"))
same = 0
for f in names:
    r = subprocess.run([sys.executable, "-B", tool, "--reverse", os.path.join(adhoc, f)], capture_output=True, check=False)  # nosec B603 - fixed argv
    want = _p16_read(os.path.join(before, f), "rb")
    ok = r.returncode == 0 and r.stdout == want
    same += ok
    if not ok:
        print(f"DIFFERS {f} exit={r.returncode} out={len(r.stdout)} want={len(want)}")
print(f"{same} of {len(names)} reverse to their before copies")
r = subprocess.run([sys.executable, "-B", tool, "--self-test"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
print("self-test:", r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()[:200], "exit", r.returncode)
