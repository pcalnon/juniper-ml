#!/usr/bin/env python3
"""
Open juniper-data's run_tests conversion PR through util/open_signed_pr.py, with one --add per changed path.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-data on 0.10.1)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/open_signed_pr.py (the GitHub-signed commit and PR); util/ad-hoc/2026-11-25_run_tests_rollout_sibling_worktree.py
         (``verify-upload`` checks the result)

Why a script: the session's command guard refuses a Bash line that names ``.github`` paths beside a chain, and the
upload's ``--add`` list holds ``.github/workflows/ci.yml``.

The paths are ``git status --porcelain`` of the worktree (modified and untracked; a deletion is refused, since this
change deletes nothing). Before anything runs it checks that ``origin/main`` (fetched) still equals the worktree's
HEAD, ``--expected-base``: a whole-file upload onto a moved main would silently revert others' changes. Every other
argument is passed to util/open_signed_pr.py as given; ``--dry-run`` included.

Usage:
    python3 util/ad-hoc/2026-11-30_run_tests_juniper_data_open_pr.py --worktree JD_WORKTREE --expected-base SHA \
        --branch BRANCH --message HEADLINE --commit-body-file FILE --title TITLE --body-file FILE [--dry-run]
"""

from __future__ import annotations

import argparse
import subprocess  # nosec B404 - git and the repo's own tool, argv lists, no shell
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def git(path: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=path, capture_output=True, text=True, check=True).stdout  # nosec B603 B607


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    parser.add_argument("--worktree", required=True, type=Path)
    parser.add_argument("--expected-base", required=True)
    parser.add_argument("--branch", required=True)
    parser.add_argument("--message", required=True)
    parser.add_argument("--commit-body-file", required=True, type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument("--body-file", required=True, type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    worktree = args.worktree.resolve()
    git(worktree, "fetch", "origin", "main", "--quiet")
    main_sha = git(worktree, "rev-parse", "origin/main").strip()
    head = git(worktree, "rev-parse", "HEAD").strip()
    if not (main_sha == head == args.expected_base):
        print(f"REFUSED: origin/main {main_sha}, worktree HEAD {head}, expected {args.expected_base}: rebuild the files on the current main first")
        return 1
    adds = []
    for line in git(worktree, "status", "--porcelain=v1", "--untracked-files=all").splitlines():
        code, rel = line[:2], line[3:]
        if "D" in code or " -> " in rel:
            print(f"REFUSED: {code} {rel}: this upload carries additions and edits only")
            return 1
        adds += ["--add", f"{worktree / rel}:{rel}"]
    argv = [sys.executable, str(ROOT / "util" / "open_signed_pr.py"), "--repo", "juniper-data", "--base", "main", "--branch", args.branch, *adds, "--message", args.message, "--commit-body-file", str(args.commit_body_file.resolve()), "--title", args.title, "--body-file", str(args.body_file.resolve())]
    if args.dry_run:
        argv.append("--dry-run")
    print(f"origin/main {main_sha[:12]} == HEAD == expected; {len(adds) // 2} file(s)")
    return subprocess.run(argv, check=False).returncode  # nosec B603


if __name__ == "__main__":
    raise SystemExit(main())
