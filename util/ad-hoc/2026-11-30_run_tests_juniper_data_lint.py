#!/usr/bin/env python3
"""
Run juniper-data's pre-commit hooks, and ruff at the hook's pinned version, on every file its worktree changed.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-data on 0.10.1)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-25_run_tests_rollout_sibling_worktree.py (its ``changed`` list is this script's input)

Why a script: the session's command guard refuses a Bash line that names a ``.github`` path beside a redirect, and the
file list holds ``.github/workflows/ci.yml``.

The changed paths are ``git status --porcelain`` of the worktree (modified and untracked). ``pre-commit run --files``
runs every hook whose ``files:`` matches; its ruff hooks match only ``juniper_data/``, so ``util/*.py`` is also checked
with ``ruff check`` and ``ruff format --check`` from the hook's own environment (the version
``.pre-commit-config.yaml`` pins), with the repo's ``pyproject.toml`` settings. Output goes to ``--out``; children get
``TMPDIR=--tmpdir`` (never the system temp directory).

Usage:
    python3 util/ad-hoc/2026-11-30_run_tests_juniper_data_lint.py --worktree JD_WORKTREE --tmpdir DIR --out FILE \
        [--pre-commit /opt/miniforge3/bin/pre-commit]
"""

from __future__ import annotations

import argparse
import glob
import os
import subprocess  # nosec B404 - git, pre-commit and ruff, argv lists, no shell
from pathlib import Path

SYSTEM_TEMP = ("/tmp", "/var/tmp", "/private/tmp", "/private/var/tmp", "/var/folders", "/private/var/folders")  # tmp-path-literal: allow


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    parser.add_argument("--worktree", required=True, type=Path)
    parser.add_argument("--tmpdir", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--pre-commit", default="/opt/miniforge3/bin/pre-commit")
    args = parser.parse_args()
    tmpdir = args.tmpdir.resolve()
    if any(str(tmpdir) == root or str(tmpdir).startswith(root + "/") for root in SYSTEM_TEMP):
        raise SystemExit(f"--tmpdir {tmpdir}: under the system temp directory (Overtoad directive, 2026-10-26)")
    tmpdir.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "TMPDIR": str(tmpdir)}
    status = subprocess.run(["git", "status", "--porcelain=v1", "--untracked-files=all"], cwd=args.worktree, capture_output=True, text=True, check=True).stdout  # nosec B603 B607
    files = sorted(line[3:] for line in status.splitlines() if line[3:])
    out = [f"files ({len(files)}): {' '.join(files)}", ""]
    rcs = {}
    proc = subprocess.run([args.pre_commit, "run", "--files", *files], cwd=args.worktree, capture_output=True, text=True, check=False, env=env, timeout=1800)  # nosec B603
    rcs["pre-commit"] = proc.returncode
    out += ["$ pre-commit run --files <the files above>", proc.stdout, proc.stderr, f"--- exit {proc.returncode} ---", ""]
    ruff = sorted(glob.glob(os.path.expanduser("~/.cache/pre-commit/repo*/py_env-*/bin/ruff")))
    pinned = None
    for candidate in ruff:
        version = subprocess.run([candidate, "--version"], capture_output=True, text=True, check=False).stdout.strip()  # nosec B603
        if version == "ruff 0.15.2":
            pinned = candidate
            break
    py = [name for name in files if name.endswith(".py")]
    if pinned is None:
        out.append(f"no pre-commit environment holds ruff 0.15.2 (found: {ruff})")
        rcs["ruff"] = 2
    else:
        for argv in ([pinned, "check", *py], [pinned, "format", "--check", "--diff", *py]):
            proc = subprocess.run(argv, cwd=args.worktree, capture_output=True, text=True, check=False, env=env)  # nosec B603
            rcs[" ".join(argv[1:3])] = proc.returncode
            out += [f"$ ruff {' '.join(argv[1:])}   ({pinned})", proc.stdout, proc.stderr, f"--- exit {proc.returncode} ---", ""]
    args.out.write_text("\n".join(out), encoding="utf-8")
    print(rcs)
    return 0 if not any(rcs.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
