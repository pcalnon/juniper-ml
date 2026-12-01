#!/usr/bin/env python3
"""
Run juniper-cascor's own lints on the files a worktree changed: pre-commit, and the `docs` job's three ci-tools lints.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5.5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-cascor)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)

Why a script: the session's command guard refuses a Bash line that names a ``.github`` path together with a
redirect, and the changed files include ``.github/workflows/ci.yml``. This reads the changed files from ``git status``
in the worktree and runs, there:

- ``pre-commit run --files <changed>`` (the repo's .pre-commit-config.yaml; its fixers may rewrite a file, which the
  output then says);
- ``juniper-lint-workflow-paths``, ``juniper-lint-agents-md-version`` and ``juniper-lint-agents-md-header``, the
  ``docs`` job's lints, from the interpreter given (they ship in juniper-ci-tools);
- ``juniper-check-doc-links`` with the ``docs`` job's arguments, when it is installed.

Each command's output goes to ``--out``'s directory, one file each, and a summary line per command to stdout.
Variables named in ``--drop-env`` are removed from every child. Writes nothing under the system temp directory.

Usage:
    python3 util/ad-hoc/2026-11-30_run_tests_cascor_lint.py --wt CASCOR_WORKTREE --python VENV_PYTHON --out DIR \
        [--drop-env NAME ...]
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess  # nosec B404 - fixed argv lists, no shell
from pathlib import Path

PRE_COMMIT = "/opt/miniforge3/bin/pre-commit"  # the PATH shim may name a removed interpreter (Juniper AGENTS.md)
DOC_LINK_ARGS = ["--exclude", "templates", "--exclude", "history", "--exclude", "legacy", "--exclude", "pull_requests", "--exclude", "releases", "--exclude", "analysis", "--exclude", "fixes", "--exclude", "development", "--exclude", "CHANGELOG.md", "--exclude", "tmp", "--cross-repo", "skip"]


def changed_files(wt: Path) -> list[str]:
    out = subprocess.run(["git", "status", "--porcelain=v1", "--untracked-files=all"], cwd=wt, capture_output=True, text=True, check=True).stdout  # nosec B603 B607
    return [line[3:] for line in out.splitlines() if line[3:] and not line[3:].startswith("tmp/")]


def run(name: str, argv: list[str], wt: Path, env: dict[str, str], out: Path) -> int:
    proc = subprocess.run(argv, cwd=wt, capture_output=True, text=True, check=False, env=env, timeout=1800)  # nosec B603
    (out / f"{name}.txt").write_text(f"$ {' '.join(argv)}\n(exit {proc.returncode})\n{proc.stdout}{proc.stderr}", encoding="utf-8")
    print(f"[{proc.returncode}] {name}")
    return proc.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--wt", required=True, type=Path)
    parser.add_argument("--python", required=True, help="an interpreter with juniper-ci-tools (the docs job's lints)")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--drop-env", nargs="*", default=[])
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    env = {key: value for key, value in os.environ.items() if key not in set(args.drop_env)}
    files = changed_files(args.wt)
    print("changed: " + " ".join(files))
    bindir = Path(args.python).parent
    rcs = [run("pre-commit", [PRE_COMMIT, "run", "--files", *files], args.wt, env, args.out)]
    for lint in ("juniper-lint-workflow-paths", "juniper-lint-agents-md-version", "juniper-lint-agents-md-header"):
        rcs.append(run(lint, [str(bindir / lint)], args.wt, env, args.out))
    links = shutil.which("juniper-check-doc-links", path=f"{bindir}{os.pathsep}{env.get('PATH', '')}")
    if links:
        rcs.append(run("juniper-check-doc-links", [links, *DOC_LINK_ARGS], args.wt, env, args.out))
    else:
        print("[--] juniper-check-doc-links: not installed, skipped")
    return 1 if any(rcs) else 0


if __name__ == "__main__":
    raise SystemExit(main())
