#!/usr/bin/env python3
"""
Show which rule makes juniper-cascor's scheduled lanes optional: the workflow's `on:`, or a job's `if:` (G12).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5.5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-cascor)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)

Why this exists
---------------
scheduled-tests.yml runs only on `schedule` and `workflow_dispatch`, so the engine makes all four of its lanes
optional by its workflow rule (0.10.0 did too). Only `long-running-tests` also carries a job-level `if:` naming those
events alone, the shape juniper-ci-tools 0.10.1's G12 reads. To see G12 at work, this copies the files discovery
reads (pyproject.toml, util/run_tests.py, .github/workflows/, src/, the two package directories) into DEST, adds a
`pull_request:` trigger to the copy's scheduled-tests.yml, and lists `all` and `optional` against the copy and the
original: with the trigger, the three lanes without an `if:` should join `all`, and `long-running-tests` should stay
optional, now for G12's reason.

Writes only under DEST (a directory under a repo's tmp/, never the system temp directory). Usage:
    python3 util/ad-hoc/2026-11-30_run_tests_cascor_g12_probe.py --wt CASCOR_WORKTREE --python VENV_PYTHON --dest DIR
"""

from __future__ import annotations

import argparse
import shutil
import subprocess  # nosec B404 - the repo's own runner, fixed argv
from pathlib import Path

COPIED = ("pyproject.toml", "util/run_tests.py", ".github/workflows", "src", "juniper-cascor-model", "juniper-cascor-protocol")
TRIGGER_OLD = "  workflow_dispatch:\n    inputs:"
TRIGGER_NEW = "  pull_request:\n  workflow_dispatch:\n    inputs:"


def listing(python: str, wt: Path, checkout: Path) -> str:
    argv = [python, str(wt / "util" / "run_tests.py"), "--color", "never", "--checkout", str(checkout), "--list", "all", "optional"]
    proc = subprocess.run(argv, cwd=wt, capture_output=True, text=True, check=False, timeout=300)  # nosec B603
    lines = [line for line in proc.stdout.splitlines() if line and not line.startswith(" ")]
    return f"(exit {proc.returncode})\n" + "\n".join(lines) + (f"\n{proc.stderr.strip()}" if proc.returncode else "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--wt", required=True, type=Path)
    parser.add_argument("--python", required=True)
    parser.add_argument("--dest", required=True, type=Path)
    args = parser.parse_args()
    args.dest = args.dest.resolve()  # the runner runs in the worktree, so a relative --checkout would resolve there
    if args.dest.exists():
        shutil.rmtree(args.dest)
    for rel in COPIED:
        source, target = args.wt / rel, args.dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            shutil.copy2(source, target)
    workflow = args.dest / ".github" / "workflows" / "scheduled-tests.yml"
    text = workflow.read_text(encoding="utf-8")
    if text.count(TRIGGER_OLD) != 1:
        raise SystemExit("scheduled-tests.yml's trigger block changed shape: update this probe")
    workflow.write_text(text.replace(TRIGGER_OLD, TRIGGER_NEW), encoding="utf-8")
    print("== the worktree, as it is")
    print(listing(args.python, args.wt, args.wt))
    print("== the copy, scheduled-tests.yml with a pull_request trigger added")
    print(listing(args.python, args.wt, args.dest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
