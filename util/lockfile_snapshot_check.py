#!/usr/bin/env python3
"""Fail when a timestamped lockfile snapshot no longer holds the content it was added with.

Project: juniper-ml
Sub-Project: CI tooling (lockfile snapshots)
Author: Paul Calnon (authored via Amp)
Created: 2026-12-21
Status: permanent utility
Related: .github/dependabot.yml (exclude-paths); .github/workflows/ci.yml (pre-commit job step);
         .pre-commit-config.yaml (lockfile-snapshots and lockfile-snapshots-push hooks);
         tests/test_lockfile_snapshot_check.py; docs/REFERENCE.md § Lockfile Update

Why this exists
---------------
Every weekly ``lockfile-update.yml`` run copies the live ``conf/requirements_ci.txt`` and
``conf/conda_environment_ci.yaml`` to ``conf/requirements_ci_<YYYY-MM-DD_HH-MM-SS>.txt`` and
``conf/conda_environment_ci_<YYYY-MM-DD_HH-MM-SS>.yaml`` before rewriting them. Each snapshot is a
historical record of an environment CI actually ran, kept so that environment can be rebuilt for
validation or troubleshooting. It is only useful if it never changes.

Dependabot's ``pip`` updater scans every requirements file under its ``directory``, so from
juniper-ml#899 (2026-08-04) through #2971 (2026-12-15) eleven merged Dependabot PRs bumped pins
inside the snapshots as well as the live file, and by 2026-12-21 all 30 pip snapshots on ``main``
had drifted from the environments they are named for. ``.github/dependabot.yml`` now excludes the
snapshots; this check catches any other writer.

What it checks
--------------
For every file matching ``SNAPSHOT_PATHSPECS`` that was ever added on ``HEAD``'s history, the
working-tree file must exist and hash to the blob of the commit that first added it. A snapshot
the current tree adds (not yet committed) is not checked. With ``--ref REF`` it checks the files in commit REF
against REF's history instead, which is how the pre-push hook judges the commit being pushed: pre-commit passes
no deleted file to a pre-commit-stage hook, so a commit that only deletes a snapshot is caught at push time. The check needs full history: when a
shallow boundary is an ancestor of ``HEAD`` it exits 2 rather than pass on a partial view. A
shallow graft off ``HEAD``'s history (a stray depth-limited fetch of some other branch) is ignored.

Usage
-----
    python3 util/lockfile_snapshot_check.py [--root DIR]
    python3 util/lockfile_snapshot_check.py [--root DIR] --restore
    python3 util/lockfile_snapshot_check.py [--root DIR] --ref REF

``--restore`` rewrites each changed or missing snapshot with the content it was added with, then
checks again. Commit the result.

Exit codes: 0 every snapshot matches; 1 a snapshot changed or is missing; 2 usage or git error,
including a shallow clone.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

SNAPSHOT_PATHSPECS = (
    "conf/requirements_ci_*.txt",
    "conf/conda_environment_ci_*.yaml",
)


class GitError(RuntimeError):
    pass


def _git(root: Path, *args: str, stdin: str | None = None) -> str:
    cp = subprocess.run(["git", "-C", str(root), *args], input=stdin, capture_output=True, text=True)
    if cp.returncode != 0:
        raise GitError(f"git {' '.join(args)} failed ({cp.returncode}): {cp.stderr.strip()}")
    return cp.stdout


def history_is_truncated(root: Path, ref: str = "HEAD") -> bool:
    """True when a shallow boundary sits on ``ref``'s history (a graft elsewhere does not matter)."""
    shallow = Path(_git(root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()) / "shallow"
    if not shallow.is_file():
        return False
    for sha in shallow.read_text().split():
        cp = subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", sha, ref], capture_output=True)
        if cp.returncode == 0:
            return True
    return False


def added_blobs(root: Path, ref: str = "HEAD") -> dict[str, str]:
    """Map each snapshot ever added on ``ref``'s history to the blob sha it was first added with."""
    out = _git(root, "log", "--no-show-signature", "--no-renames", "--diff-filter=A", "--format=%x00%H", "--name-only", ref, "--", *SNAPSHOT_PATHSPECS)
    first_add: dict[str, str] = {}
    commit = ""
    for line in out.splitlines():
        if line.startswith("\x00"):
            commit = line[1:]
        elif line:
            first_add[line] = commit  # log runs newest first, so the last assignment is the oldest add
    if not first_add:
        return {}
    paths = sorted(first_add)
    batch = _git(root, "cat-file", "--batch-check=%(objectname)", stdin="".join(f"{first_add[p]}:{p}\n" for p in paths))
    return dict(zip(paths, batch.split()))


def find_drift(root: Path, expected: dict[str, str], ref: str | None = None) -> tuple[list[str], list[str]]:
    """Return (changed, missing) snapshot paths: in the working tree, or in commit ``ref`` when one is given."""
    if ref is None:
        present = [p for p in expected if (root / p).is_file()]
        actual = dict(zip(present, _git(root, "hash-object", "--", *present).split())) if present else {}
    else:
        actual = {}
        # ls-tree reads its paths as literal prefixes, not globs: list conf/ and keep the expected paths.
        for line in _git(root, "ls-tree", "-r", "--full-tree", ref, "--", "conf/").splitlines():
            meta, _, path = line.partition("\t")
            if path in expected:
                actual[path] = meta.split()[2]
    missing = [p for p in expected if p not in actual]
    changed = [p for p in expected if p in actual and actual[p] != expected[p]]
    return changed, missing


def restore(root: Path, expected: dict[str, str], paths: list[str]) -> None:
    for path in paths:
        content = subprocess.run(["git", "-C", str(root), "cat-file", "blob", expected[path]], capture_output=True, check=True).stdout
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent, help="repository root (default: this checkout)")
    parser.add_argument("--restore", action="store_true", help="rewrite changed or missing snapshots with the content they were added with")
    parser.add_argument("--ref", help="check the snapshots in this commit and its history instead of the working tree and HEAD's (the pre-push hook's mode)")
    args = parser.parse_args(argv)
    if args.ref is not None and args.restore:
        parser.error("--restore writes the working tree; it cannot be combined with --ref")
    root = args.root.resolve()

    try:
        ref = args.ref or "HEAD"
        if history_is_truncated(root, ref):
            print(f"ERROR: {ref}'s history is shallow; this check needs full history (actions/checkout fetch-depth: 0).", file=sys.stderr)
            return 2
        expected = added_blobs(root, ref)
        changed, missing = find_drift(root, expected, args.ref)
        if args.restore and (changed or missing):
            restore(root, expected, changed + missing)
            for path in changed + missing:
                print(f"RESTORED: {path}")
            changed, missing = find_drift(root, expected)
    except (GitError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    for path in changed:
        print(f"CHANGED: {path} differs from the content it was added with")
    for path in missing:
        print(f"MISSING: {path} was added on this history and no longer exists" + (f" in {args.ref}" if args.ref else ""))
    if changed or missing:
        print(
            "Lockfile snapshots are historical records and must never be edited. "
            "Run `python3 util/lockfile_snapshot_check.py --restore` and commit the result. "
            "A Dependabot PR that edits them means .github/dependabot.yml no longer excludes them.",
            file=sys.stderr,
        )
        return 1
    print(f"OK: {len(expected)} lockfile snapshots match the content they were added with.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
