#!/usr/bin/env python3
"""
Probe juniper-cascor's util/run_tests.py: every --help example and documented selector, by --list and --dry-run.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5.5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-cascor)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)

Why this exists
---------------
A thin spec's ``--help`` epilog and its docs name selectors and examples. Each one must resolve the way the text says,
on the engine CI installs, or the docs teach a command that fails. This runs each case with ``--list`` (which runs
nothing) and prints the exit code and the lanes it selects, then a few ``--dry-run`` cases whose plan the docs
describe (a narrowed file runs with the coverage floor skipped; -k turns the gates off).

Runs only ``util/run_tests.py --list`` and ``--dry-run``, which write nothing. Usage:
    python3 util/ad-hoc/2026-11-30_run_tests_cascor_selector_probe.py --wt CASCOR_WORKTREE --python VENV_PYTHON
"""

from __future__ import annotations

import argparse
import subprocess  # nosec B404 - the repo's own runner, fixed argv
from pathlib import Path

# (arguments, the exit code expected). The first block is the --help examples, in order.
LIST_CASES = [
    ([], 0),
    (["unit"], 0),
    (["accuracy", "--", "-x", "-vv"], 0),
    (["src/tests/unit/test_accuracy.py::TestAccuracyShapes"], 0),
    (["unit", "-k", "snapshot"], 0),
    (["golden-regression", "-k", "trajectory"], 0),
    (["packages"], 0),
    (["all"], 0),
    (["security"], 0),
    (["--timeout", "0", "long-running-tests", "performance-smoke"], 0),
    (["--changed"], 0),
    (["optional"], 0),
    # The selectors the epilog and docs/REFERENCE.md name.
    (["src/tests/unit/test_accuracy.py"], 0),
    (["test_accuracy.py"], 0),
    (["test_accuracy"], 0),
    (["src.tests.unit.test_accuracy.TestAccuracyShapes"], 0),
    (["*snapshot*"], 0),
    (["performance-smoke", "-k", "baseline"], 0),
    (["src/tests/unit"], 0),
    (["src/tests/integration"], 0),
    (["src/tests/conformance"], 0),
    (["juniper-cascor-model"], 0),
    (["juniper-cascor-protocol"], 0),
    (["quick-integration"], 0),
    (["integration"], 0),
    (["slow-unit"], 0),
    (["slow-integration"], 0),
    (["long-running"], 0),
    (["src/tests/integration/test_golden_trajectory.py"], 0),  # the G14 gap: the first lane holding the file
    # Refusals the docs state.
    (["tests"], 2),  # no lane's directory is tests/ here (the repo root's `tests` is a script symlink)
    (["src/tests/performance/test_baselines.py"], 2),  # under no gating lane's directory
    (["unittest"], 2),  # the lane is empty
]

DRY_CASES = [["accuracy"], ["unit", "-k", "snapshot"], ["golden-regression", "-k", "trajectory"]]


def run(args: argparse.Namespace, extra: list[str]) -> subprocess.CompletedProcess:
    argv = [args.python, "util/run_tests.py", "--color", "never", *extra]
    return subprocess.run(argv, cwd=args.wt, capture_output=True, text=True, timeout=300, check=False)  # nosec B603


def lanes_of(stdout: str) -> list[str]:
    return [line.split()[0] for line in stdout.splitlines() if line and not line.startswith((" ", "groups:"))]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--wt", required=True, type=Path, help="the juniper-cascor worktree")
    parser.add_argument("--python", required=True, help="an interpreter with juniper-ci-tools 0.10.1")
    args = parser.parse_args()
    bad = 0
    for extra, want in LIST_CASES:
        proc = run(args, ["--list", *extra])
        ok = proc.returncode == want
        bad += not ok
        shown = ", ".join(lanes_of(proc.stdout)) if proc.returncode == 0 else proc.stderr.strip().splitlines()[-1][:160]
        print(f"{'ok ' if ok else 'BAD'} [{proc.returncode}] --list {' '.join(extra) or '(no selector)'} -> {shown}")
    for extra in DRY_CASES:
        proc = run(args, ["--dry-run", *extra])
        plan = proc.stdout.split("\nPlan\n", 1)[-1]
        steps = [line.strip()[:200] for line in plan.splitlines() if line.strip()]
        print(f"[{proc.returncode}] --dry-run {' '.join(extra)}:")
        for line in steps:
            print(f"      {line}")
    print(f"{len(LIST_CASES) - bad} of {len(LIST_CASES)} --list cases as expected")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
