#!/usr/bin/env python3
"""
Print how long juniper-cascor's CI test steps take, per job, from recent successful runs on main.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5.5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-cascor)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)

Why this exists
---------------
The run_tests engine gives every step a 15-minute default timeout (``--timeout``), and 0.10.x does not read a
step's ``timeout-minutes``. Which cascor lanes need ``--timeout 0`` locally, and whether the WS-6 gates
(conformance, golden-regression) are cheap enough to stay in ``all``, are questions about CI's own durations. This
reads them from the GitHub API (read-only, ``gh run view --json jobs``) for the run ids given.

Writes nothing. Usage:
    python3 util/ad-hoc/2026-11-30_run_tests_cascor_ci_step_durations.py RUN_ID [RUN_ID ...]
"""

from __future__ import annotations

import datetime as dt
import json
import re
import subprocess  # nosec B404 - gh only, argv list
import sys

REPO = "pcalnon/juniper-cascor"
JOB = re.compile(r"Unit|Integration|Conformance|Golden|Slow|Long|Performance|Security|Dependency|Test \(")
STEP = re.compile(r"^Run |^Enforce|self-test|Generate Dependency")


def seconds(start: str | None, end: str | None) -> float | None:
    if not start or not end:
        return None
    parse = lambda text: dt.datetime.fromisoformat(text.replace("Z", "+00:00"))  # noqa: E731
    return (parse(end) - parse(start)).total_seconds()


def gh_json(*args: str) -> dict | None:
    proc = subprocess.run(["gh", *args], capture_output=True, text=True, check=False)  # nosec B603 B607
    if proc.returncode != 0:
        print(f"gh {' '.join(args)}: failed: {proc.stderr.strip()}")
        return None
    return json.loads(proc.stdout)


def main(argv: list[str]) -> int:
    for run_id in argv:
        run = gh_json("api", f"repos/{REPO}/actions/runs/{run_id}")
        jobs = gh_json("api", f"repos/{REPO}/actions/runs/{run_id}/jobs?per_page=100")
        if run is None or jobs is None:
            continue
        print(f"== run {run_id}  {run['name']}  {run['created_at']}  head {run['head_sha'][:10]}")
        for job in jobs["jobs"]:
            if not JOB.search(job["name"]):
                continue
            total = seconds(job.get("started_at"), job.get("completed_at"))
            print(f"  {job['name']}: {job.get('conclusion')}, job {total:.0f}s" if total is not None else f"  {job['name']}: {job.get('conclusion')}")
            for step in job.get("steps") or []:
                took = seconds(step.get("started_at"), step.get("completed_at"))
                if STEP.search(step["name"]) and took is not None:
                    print(f"      {step['name']}: {took:.0f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
