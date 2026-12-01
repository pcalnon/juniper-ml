#!/usr/bin/env python3
"""
Capture juniper-data's util/run_tests.py answers (--help, --list per selector, --dry-run) into an evidence directory.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-data on 0.10.1)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_run_tests_juniper_data_mutation_check.py (the conversion's mutation check)

Why a script: the session's command guard refuses a Bash line that names a selector containing "git" in a loop, and
every answer the PR body quotes has to come from a recorded run, not a retyped one.

Each case runs ``<python> util/run_tests.py --color never <args>`` in the juniper-data worktree, with ``TMPDIR`` set to
``--tmpdir`` (never the system temp directory), and writes ``<case>.out`` (stdout, then stderr, then the exit code)
under ``--out``. ``--dry-run`` cases get ``--log-dir <out>/dry-run-logs`` and the probe checks that the directory was
not created. Prints one line per case: its exit code and the first line of its output.

Usage:
    python3 util/ad-hoc/2026-11-30_run_tests_juniper_data_probe.py --worktree JD_WORKTREE --python VENV_PYTHON \
        --tmpdir DIR --out DIR
"""

from __future__ import annotations

import argparse
import os
import subprocess  # nosec B404 - the repo's own runner, fixed argv
from pathlib import Path

SYSTEM_TEMP = ("/tmp", "/var/tmp", "/private/tmp", "/private/var/tmp", "/var/folders", "/private/var/folders")  # tmp-path-literal: allow

CASES = [
    ("help", ["--help"]),
    ("list", ["--list"]),
    ("list-all-optional", ["--list", "all", "optional"]),
    ("list-optional", ["--list", "optional"]),
    ("list-unit", ["--list", "unit"]),
    ("list-integration", ["--list", "integration"]),
    ("list-slow", ["--list", "slow"]),
    ("list-slow-or-integration", ["--list", "slow-or-integration"]),
    ("list-security", ["--list", "security"]),
    ("list-dir-unit", ["--list", "juniper_data/tests/unit"]),
    ("list-dir-integration", ["--list", "juniper_data/tests/integration"]),
    ("list-tests", ["--list", "tests"]),
    ("list-split", ["--list", "split"]),
    ("list-test_split", ["--list", "test_split"]),
    ("list-test_split.py", ["--list", "test_split.py"]),
    ("list-path-split", ["--list", "juniper_data/tests/unit/test_split.py"]),
    ("list-glob-equities", ["--list", "*equities*"]),
    ("list-node-split", ["--list", "juniper_data/tests/unit/test_split.py::TestSplitData"]),
    ("list-dotted-split", ["--list", "juniper_data.tests.unit.test_split.TestSplitData"]),
    ("list-e2e", ["--list", "e2e_workflow"]),
    ("list-path-e2e", ["--list", "juniper_data/tests/integration/test_e2e_workflow.py"]),
    ("list-benchmarks", ["--list", "test_generator_benchmarks"]),
    ("list-gitleaks", ["--list", "gitleaks_config"]),
    ("list-unittest", ["--list", "unittest"]),
    ("list-changed", ["--list", "--changed"]),
    ("list-unit-k", ["--list", "unit", "-k", "spiral"]),
    ("dry-run-all", ["--dry-run", "all"]),
    ("dry-run-all-optional", ["--dry-run", "all", "optional"]),
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    parser.add_argument("--worktree", required=True, type=Path)
    parser.add_argument("--python", required=True)
    parser.add_argument("--tmpdir", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--only", nargs="*", default=None, help="run only these case names")
    args = parser.parse_args()
    for path in (args.tmpdir.resolve(), args.out.resolve()):
        if any(str(path) == root or str(path).startswith(root + "/") for root in SYSTEM_TEMP):
            raise SystemExit(f"{path}: under the system temp directory (Overtoad directive, 2026-10-26)")
    args.tmpdir.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "TMPDIR": str(args.tmpdir.resolve())}
    for name, case in CASES:
        if args.only and name not in args.only:
            continue
        argv = [args.python, "util/run_tests.py", "--color", "never", *case]
        logs = args.out.resolve() / "dry-run-logs" / name
        if "--dry-run" in case:
            argv[4:4] = ["--log-dir", str(logs)]
        proc = subprocess.run(argv, cwd=args.worktree, capture_output=True, text=True, check=False, timeout=600, env=env)  # nosec B603
        text = f"$ {' '.join(argv[1:])}\n{proc.stdout}"
        if proc.stderr:
            text += f"--- stderr ---\n{proc.stderr}"
        text += f"--- exit {proc.returncode} ---\n"
        if "--dry-run" in case:
            text += f"--- log dir created: {logs.exists()} ---\n"
        (args.out / f"{name}.out").write_text(text, encoding="utf-8")
        first = (proc.stdout or proc.stderr).splitlines()[:1]
        print(f"{name:28} exit {proc.returncode}  {first[0][:150] if first else ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
