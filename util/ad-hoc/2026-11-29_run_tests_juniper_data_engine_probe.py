#!/usr/bin/env python3
"""
Probe what the published run_tests engine (juniper-ci-tools 0.10.0) makes of juniper-data's real workflows.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- investigation (run_tests rollout, step 5.3 of section 4.3: juniper-data)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (section 2.3 says
         juniper-data needs nothing new from the engine; this script checks that claim)

Run it with the interpreter that has the engine installed (a venv over the JuniperData env)::

    <venv>/bin/python util/ad-hoc/2026-11-29_run_tests_juniper_data_engine_probe.py --checkout <juniper-data worktree>

It builds juniper-data's spec in memory -- nothing is written into the checkout -- and reports, in order:

1. ``discover`` with the default ``job_lanes()``: every job that runs pytest, as the design intends;
2. ``discover`` with ``slow-tests`` left out (``job_lanes(jobs=[...])``), and each lane's directory and packages;
3. ``--dry-run all`` through ``rt.main`` with that spec: the preflight verdict of each gating lane;
4. with ``--scratch DIR`` only: ``all`` for real with that spec, its run directory and TMPDIR under DIR, to measure
   the exit code a refused lane gives (no test runs when the preflight refuses every lane).

Exit 0 when the default spec reads every workflow and no gating lane is refused; 1 when either fails (a gap the
engine must close before juniper-data can use it as published). Steps 1 to 3 write nothing anywhere: ``--dry-run``
creates no run directory and no TMPDIR, and the git calls the engine makes are read-only. Step 4 writes only under
``--scratch``.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import sys
from pathlib import Path

GATING_JOBS = ["unit-tests", "integration-tests", "security", "slow-or-integration-tests"]


def spec_for(rt, checkout: Path, jobs: list[str] | None):
    return rt.RepoSpec(
        project="juniper-data",
        script=str(checkout / "util" / "run_tests.py"),
        lanes=(rt.unittest_lane(), rt.job_lanes(jobs=jobs)),
        opt_in={"security": "needs the gitleaks binary on PATH"},
        strip_suffix="-tests",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--checkout", required=True, type=Path, help="a juniper-data checkout (a worktree)")
    parser.add_argument("--scratch", type=Path, help="also run all for real, with its run directory and TMPDIR here (step 4)")
    args = parser.parse_args()
    checkout = args.checkout.resolve()
    from juniper_ci_tools import __version__
    from juniper_ci_tools import run_tests as rt

    print(f"engine: juniper_ci_tools {__version__} ({rt.__file__})")
    print(f"checkout: {checkout}")
    gaps: list[str] = []

    print("\n1. discover, default job_lanes() (every job that runs pytest)")
    try:
        lanes = rt.discover(checkout, spec_for(rt, checkout, None))
    except rt.UsageError as exc:
        print(f"   UsageError: {exc}")
        gaps.append(f"discover refuses the workflows: {exc}")
    else:
        print(f"   ok: {', '.join(lanes)}")

    print(f"\n2. discover, job_lanes(jobs={GATING_JOBS})")
    lanes = rt.discover(checkout, spec_for(rt, checkout, GATING_JOBS))
    for name, lane in lanes.items():
        if not lane.is_package:
            continue
        where = lane.package_dir.relative_to(checkout).as_posix() if lane.package_dir else None
        packages = {key: value.relative_to(checkout).as_posix() for key, value in lane.packages.items()}
        print(f"   {name}: directory {where}; packages {packages}; requirements {len(lane.requirements)}")

    print("\n3. --dry-run all, with the spec of step 2 (the preflight)")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = rt.main(spec_for(rt, checkout, GATING_JOBS), ["--checkout", str(checkout), "--color", "never", "--dry-run", "all"])
    text = out.getvalue()
    preflight = text.split("\nPreflight\n", 1)[-1].split("\nPlan\n", 1)[0]
    for line in preflight.splitlines():
        print(f"   {line.strip()}")
        if line.strip().startswith("REFUSED"):
            gaps.append(f"the preflight refuses a gating lane: {line.strip()}")
    print(f"   (rt.main exit {code})")

    if args.scratch is not None:
        scratch = args.scratch.resolve()
        print(f"\n4. a real run of all, with the spec of step 2 (logs and TMPDIR under {scratch})")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = rt.main(spec_for(rt, checkout, GATING_JOBS), ["--checkout", str(checkout), "--color", "never", "--log-dir", str(scratch / "probe-runs"), "--tmpdir", str(scratch / "probe-childtmp"), "all"])
        summary = out.getvalue().split("\nSummary\n", 1)[-1]
        for line in summary.strip().splitlines():
            print(f"   {line}")
        print(f"   (rt.main exit {code})")

    print("\nGaps:" if gaps else "\nNo gap: the published engine reads juniper-data as it is.")
    for gap in gaps:
        print(f"  - {gap}")
    return 1 if gaps else 0


if __name__ == "__main__":
    sys.exit(main())
