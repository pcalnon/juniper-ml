#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkE1/ci_job_of_line.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork E1 of Lane 16P-R34A: for a line of a GitHub Actions workflow file, print the enclosing job's key, the job's
`name:` and the enclosing step's `- name:`, by indentation (no YAML library needed).

usage: ci_job_of_line.py <workflow file> <line>
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


lines = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
target = int(sys.argv[2])
print(f"line {target}: {lines[target - 1].strip()[:140]}")
# jobs are keys at indent 2 under `jobs:`
jobs_at = next(i for i, ln in enumerate(lines) if re.match(r"^jobs:\s*$", ln))
job = None
for i in range(target - 1, jobs_at, -1):
    m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", lines[i])
    if m:
        job = (i + 1, m.group(1))
        break
print("job key:", job)
if job:
    for i in range(job[0], target):
        m = re.match(r"^    name:\s*(.*)$", lines[i])
        if m:
            print(f"job name (line {i + 1}):", m.group(1))
            break
for i in range(target - 1, job[0] if job else 0, -1):
    m = re.match(r"^\s*- name:\s*(.*)$", lines[i])
    if m:
        print(f"step name (line {i + 1}):", m.group(1))
        break
