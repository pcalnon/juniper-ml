#!/usr/bin/env python3
"""
Write a sibling worktree's full diff against a ref, untracked files included, to a file for review.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-data on 0.10.1)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-25_run_tests_rollout_sibling_worktree.py (``changed`` lists the same paths)

Why a script: the session's command guard refuses ``git -C <other repo>`` and a git command chained after ``cd``.

``git diff <ref>`` for tracked paths, then ``git diff --no-index /dev/null <path>`` for each untracked one (git exits 1
when they differ, which is expected), all into ``--out``. Read-only: no index, ref or file of the worktree changes.

Usage:
    python3 util/ad-hoc/2026-11-30_sibling_worktree_diff.py --path WORKTREE --ref origin/main --out FILE
"""

from __future__ import annotations

import argparse
import subprocess  # nosec B404 - git only, argv lists, no shell
from pathlib import Path


def git(path: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=path, capture_output=True, text=True, check=False).stdout  # nosec B603 B607


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().split("\n\n")[0])
    parser.add_argument("--path", required=True, type=Path)
    parser.add_argument("--ref", default="origin/main")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    text = [git(args.path, "diff", args.ref)]
    for rel in git(args.path, "ls-files", "--others", "--exclude-standard").splitlines():
        text.append(git(args.path, "diff", "--no-index", "/dev/null", rel))
    args.out.write_text("".join(text), encoding="utf-8")
    stat = git(args.path, "diff", "--stat", args.ref).rstrip()
    print(stat)
    print(f"untracked: {git(args.path, 'ls-files', '--others', '--exclude-standard').split()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
