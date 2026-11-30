#!/usr/bin/env python3
"""
Move a sibling worktree's uncommitted work onto the current origin/main, with a backup first and a conflict check after.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5.5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-cascor)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)

Why this exists
---------------
The run_tests conversions land through util/open_signed_pr.py, a whole-file API upload, so the worktree never holds a
commit: its work is uncommitted changes on top of the main it was created from. Other pull requests that touch the
same files (pyproject.toml, AGENTS.md, CHANGELOG.md) may merge first; uploading the worktree's whole files then would
revert them. This moves the work onto the main of the moment the way a rebase would:

1. ``git fetch origin``; record HEAD (the old base) and ``origin/main`` (the new one);
2. copy every changed or untracked path (but ``tmp/``) into ``--backup`` with a sha256 manifest, so nothing can be
   lost whatever the next step does;
3. ``git checkout -m -B BRANCH origin/main``: the branch moves to the new main, and each locally modified file is
   three-way merged (old base, new main, the work), as ``git merge-file`` would. Untracked files are carried over;
4. report each changed path, and fail when a conflict marker is left in one.

``--dry-run`` does steps 1 and 2 and prints what step 3 would merge (the paths both the work and main changed), and
moves nothing. Writes nothing under the system temp directory. Exit 0 clean, 1 conflict or failure, 2 usage.

Usage:
    python3 util/ad-hoc/2026-11-30_run_tests_cascor_rebase_worktree.py --path WORKTREE --backup DIR [--dry-run]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess  # nosec B404 - git only, argv lists, no shell
import sys
from pathlib import Path

MARKERS = ("<<<<<<< ", ">>>>>>> ")


def git(path: Path, *args: str, check: bool = True) -> str:
    proc = subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True, check=False)  # nosec B603 B607
    if check and proc.returncode != 0:
        sys.stderr.write(f"git {' '.join(args)} failed ({proc.returncode}):\n{proc.stderr}")
        raise SystemExit(1)
    return proc.stdout


def changed(path: Path) -> list[tuple[str, str]]:
    out = git(path, "status", "--porcelain=v1", "--untracked-files=all")
    return [(line[:2], line[3:]) for line in out.splitlines() if not line[3:].startswith("tmp/")]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--path", required=True, type=Path)
    parser.add_argument("--backup", required=True, type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    path = args.path.resolve()
    git(path, "fetch", "origin", "--quiet")
    branch = git(path, "rev-parse", "--abbrev-ref", "HEAD").strip()
    old = git(path, "rev-parse", "HEAD").strip()
    new = git(path, "rev-parse", "origin/main").strip()
    paths = changed(path)
    args.backup.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for _code, rel in paths:
        source = path / rel
        if source.is_file():
            target = args.backup / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            manifest[rel] = hashlib.sha256(source.read_bytes()).hexdigest()
    (args.backup / "MANIFEST.json").write_text(json.dumps({"worktree": str(path), "branch": branch, "old_base": old, "new_main": new, "sha256": manifest}, indent=2) + "\n", encoding="utf-8")
    moved = set(git(path, "diff", "--name-only", old, new).split())
    both = sorted(rel for _code, rel in paths if rel in moved)
    print(f"branch {branch}: base {old[:12]} -> origin/main {new[:12]}; {len(paths)} changed path(s) backed up to {args.backup}")
    print("main also changed: " + (", ".join(both) or "none of them"))
    if args.dry_run or old == new:
        print("dry run: nothing moved" if args.dry_run else "already on origin/main: nothing to move")
        return 0
    proc = subprocess.run(["git", "-C", str(path), "checkout", "-m", "-B", branch, "origin/main"], capture_output=True, text=True, check=False)  # nosec B603 B607
    print(proc.stdout + proc.stderr)
    conflicted = [rel for _code, rel in changed(path) if (path / rel).is_file() and any(marker in (path / rel).read_text(encoding="utf-8", errors="replace") for marker in MARKERS)]
    head = git(path, "rev-parse", "HEAD").strip()
    print(f"HEAD now {head[:12]} (origin/main {new[:12]}); conflicts: {', '.join(conflicted) or 'none'}")
    return 1 if proc.returncode != 0 or conflicted or head != new else 0


if __name__ == "__main__":
    raise SystemExit(main())
