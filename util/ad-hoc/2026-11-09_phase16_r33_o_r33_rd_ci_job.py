# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_ci_job.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): for a GitHub Actions workflow file and a line number, print the job key and the
job's ``name:`` that contain the line, and the name of the step it belongs to, so that Lane 16P-R33B's NIT 4 (which job
runs ``ci.yml``'s ``-k RealEngine`` line) is read from the file, not assumed. Reads one file; writes nothing. Usage:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_ci_job.py <workflow.yml> <line>
"""

import re
import sys
from pathlib import Path


def main():
    path, want = sys.argv[1], int(sys.argv[2])
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    job = job_line = job_name = step = step_line = None
    in_jobs = False
    for n, text in enumerate(lines[:want], 1):
        if text.startswith("jobs:"):
            in_jobs = True
            continue
        if in_jobs and re.match(r"^  [A-Za-z0-9_-]+:\s*$", text):
            job, job_line, job_name, step = text.strip()[:-1], n, None, None
        elif job and re.match(r"^    name:", text) and job_name is None:
            job_name = text.split("name:", 1)[1].strip()
        elif job and re.match(r"^      - name:", text):
            step, step_line = text.split("name:", 1)[1].strip(), n
    print(f"line {want}: job `{job}` (line {job_line}), job name {job_name!r}; step {step!r} (line {step_line})")
    print(f"line {want} text: {lines[want - 1].strip()}")


if __name__ == "__main__":
    main()
