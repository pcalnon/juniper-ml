#!/usr/bin/env python3
"""
Pin, with the published run_tests engine itself, the engine behaviors the gap survey cites without a workflow to read.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- investigation (run_tests rollout: the engine-gap survey)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-29_run_tests_engine_gap_survey_probe.py (the census and the spec probes)

Each check calls the engine's own function on the input a surveyed repo gives it and prints what comes back:

1. ``other_event_only`` on juniper-data's slow-tests ``if:`` (schedule || workflow_dispatch): '' keeps the job, and in a
   pull-request workflow that makes it a gating lane;
2. juniper-cascor with the default ``job_lanes()`` beside a package strategy: the lane-name collision;
3. ``exit_code`` for a run whose every job is NO-TESTS after a path narrowing (no -k): the verdict text;
4. ``expand`` of ``pip install "${CI_TOOLS_PIN}"`` with canopy's range value (inside double quotes);
5. the preflight probe (``_PROBE``) on an unexpanded ``torch==${TORCH_VERSION}``: what status it gives;
6. ``StepLane`` (``step_lane``) on harcot's contract step: whether the step's ``env:`` reaches the job.

Usage: ``<venv>/bin/python util/ad-hoc/2026-11-29_run_tests_engine_gap_survey_quick_checks.py --cascor WT --harcot WT``.
Read-only. Writes nothing.
"""

from __future__ import annotations

import argparse
import itertools
import json
import subprocess  # nosec B404 - the engine's own probe, an argv list, no shell
import sys
import traceback
from pathlib import Path

from juniper_ci_tools import run_tests as rt


def where(exc: BaseException) -> str:
    frames = [frame for frame in traceback.extract_tb(exc.__traceback__) if frame.filename.endswith("run_tests.py")]
    return f"run_tests.py:{frames[-1].lineno}" if frames else "?"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--cascor", required=True, type=Path)
    parser.add_argument("--harcot", required=True, type=Path)
    parser.add_argument("--probe-python", default=sys.executable, help="the interpreter check 5 runs the preflight probe in (one that has torch shows the vacuous pass)")
    args = parser.parse_args()

    cond = "github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'"
    print(f"1. other_event_only({{'if': {cond!r}}}) -> {rt.other_event_only({'if': cond})!r}")

    cascor = args.cascor.resolve()
    naive = rt.RepoSpec(project="juniper-cascor", script=str(cascor / "util" / "run_tests.py"), lanes=(rt.unittest_lane(), rt.job_lanes(), rt.job_lanes(workflows=("ci-cascor-model.yml", "ci-protocol.yml"), jobs=("test",), name=rt.workflow_stem("ci-"))))
    try:
        lanes = rt.discover(cascor, naive)
        print(f"2. cascor, default job_lanes(): no error ({', '.join(lanes)})")
    except rt.UsageError as exc:
        print(f"2. cascor, default job_lanes(): UsageError at {where(exc)}: {exc}")

    job = rt.Job("lane", "lane", "pytest", [], 0, targets=["tests/test_x.py"])
    print(f"3. exit_code(all NO-TESTS, a path narrowing, no -k) -> {rt.exit_code([rt.Result(job, rt.NO_TESTS, 'no test matched', 0.0, [])], False)}")

    env = {"CI_TOOLS_PIN": "juniper-ci-tools>=0.9.0,<0.10.0"}
    print(f"4. expand('pip install \"${{CI_TOOLS_PIN}}\"') -> {rt.expand('pip install \"${CI_TOOLS_PIN}\"', env)!r}")

    payload = json.dumps({"requirements": ["torch==${TORCH_VERSION}", "torch==999.0"], "packages": []})
    proc = subprocess.run([args.probe_python, "-c", rt._PROBE], input=payload, capture_output=True, text=True, check=False, timeout=120)  # nosec B603
    report = json.loads(proc.stdout) if proc.stdout else {"error": proc.stderr}
    print(f"5. _PROBE on 'torch==${{TORCH_VERSION}}' and 'torch==999.0' (interpreter {args.probe_python}): {json.dumps(report.get('requirements', report))}")

    harcot = args.harcot.resolve()
    found = rt.Discovery(harcot, itertools.count(), sorted((harcot / ".github" / "workflows").glob("*.yml")))
    lane = rt.step_lane("contract", "ci.yml", "contract-tests", "Run Contract Tests").discover(found)[0]
    step = lane.jobs[0].steps[0]
    print(f"6. step_lane(ci.yml > contract-tests > Run Contract Tests): job kind {lane.jobs[0].kind!r}, step env {step.env!r}, cwd {step.cwd.relative_to(harcot).as_posix()!r} (exists: {step.cwd.is_dir()})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
