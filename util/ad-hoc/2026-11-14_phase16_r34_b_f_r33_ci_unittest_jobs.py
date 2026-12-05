#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_r33/ci_unittest_jobs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork f_r33: for a ci.yml copy, count the `python3 -m unittest` lines by job, and name the
job and step of each line that is not a plain single-suite line of the regression list.

Usage: ci_unittest_jobs.py <ci.yml copy> [<line number to locate>...]
"""
import re
import sys
from pathlib import Path


def main():
    path = sys.argv[1]
    want = [int(a) for a in sys.argv[2:]]
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    in_jobs = False
    job = None
    job_name = {}
    step = None
    per_job = {}
    rows = []
    for i, ln in enumerate(lines, 1):
        if re.match(r"^jobs:\s*$", ln):
            in_jobs = True
            continue
        if in_jobs:
            m = re.match(r"^  ([A-Za-z0-9_-]+):\s*$", ln)
            if m:
                job = m.group(1)
                step = None
                continue
            m = re.match(r"^    name:\s*(.+)$", ln)
            if m and job and job not in job_name:
                job_name[job] = m.group(1).strip().strip('"')
            m = re.match(r"^\s*- name:\s*(.+)$", ln)
            if m:
                step = m.group(1).strip().strip('"')
        if "python3 -m unittest" in ln and not ln.lstrip().startswith("#"):
            per_job[job] = per_job.get(job, 0) + 1
            rows.append((i, job, step, ln.strip()))
        if i in want:
            print(f"line {i}: job {job!r} (name {job_name.get(job)!r}), step {step!r}: {ln.strip()[:150]}")
    total = sum(per_job.values())
    print(f"{path}: {total} non-comment `python3 -m unittest` lines; by job: " + ", ".join(f"{j} ({job_name.get(j)}): {n}" for j, n in per_job.items()))
    # lines that are not the plain form `python3 -m unittest -v tests/<file>.py` (or dotted module)
    for i, job, step, ln in rows:
        if not re.fullmatch(r"(run:\s*)?python3 -m unittest -v \S+", ln):
            print(f"  not plain: line {i}, job {job!r}, step {step!r}: {ln[:170]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
