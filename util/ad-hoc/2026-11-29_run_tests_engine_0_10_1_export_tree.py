#!/usr/bin/env python3
"""
Export a sibling repo's tree at a ref, keeping symlinks that point outside it, for the run_tests 0.10.1 proofs.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- the run_tests engine 0.10.1 fixes (juniper_ci_tools.run_tests; reports/2026-11-29_run-tests-engine-gap-survey/findings.txt)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-26_run_tests_engine_equivalence.py (its ``export`` subcommand, which this repeats)

Why: the equivalence script's ``export`` extracts with tarfile's ``data`` filter, which refuses a symlink whose
target lies outside the destination. juniper-cascor's ``claudey`` and juniper-canopy's
``notes/DEPENDENCY_UPDATE_WORKFLOW.md`` are such links (into the sibling juniper-ml checkout), so that export stops
half way and leaves a partial tree. This does the same export with the ``tar`` filter, which keeps those links as
the checkout has them, and names each one. Nothing writes through them: the runner's ``--list``, ``--dry-run`` and
``--help`` write nothing.

Usage::

    python3 util/ad-hoc/2026-11-29_run_tests_engine_0_10_1_export_tree.py --repo juniper-cascor --dest tmp/exp/juniper-cascor

``--ref`` defaults to ``origin/main``, read after ``git fetch origin`` in the sibling primary (refs only). DEST must not
exist. Nothing is written under the system temp directory: DEST is the caller's (a worktree's gitignored ``tmp/``).
"""

from __future__ import annotations

import argparse
import io
import subprocess  # nosec B404 - git with a fixed argv
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[2]


def juniper_root() -> Path:
    """The ecosystem directory: the parent of the primary checkout that holds this checkout's .git (a worktree's too)."""
    common = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True, check=True).stdout.strip()  # nosec B603 B607
    return Path(common).parent.parent


def git(repo: Path, *args: str) -> bytes:
    proc = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=False)  # nosec B603 B607
    if proc.returncode != 0:
        raise SystemExit(f"git -C {repo} {' '.join(args)}: {proc.stderr.decode(errors='replace').strip()}")
    return proc.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--ref", default="origin/main")
    parser.add_argument("--dest", required=True)
    parser.add_argument("--no-fetch", action="store_true", help="read the ref as the primary has it")
    args = parser.parse_args()
    repo = juniper_root() / args.repo
    if not (repo / ".git").exists():
        raise SystemExit(f"not a sibling checkout: {repo}")
    dest = Path(args.dest).absolute()
    if dest.exists():
        raise SystemExit(f"{dest} exists: export into a new directory")
    if not args.no_fetch:
        git(repo, "fetch", "origin", "--quiet")
    sha = git(repo, "rev-parse", args.ref).decode().strip()
    data = git(repo, "archive", "--format=tar", sha)
    dest.mkdir(parents=True)
    outside: list[str] = []
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for member in tar.getmembers():
            if member.issym():
                target = (dest / member.name).parent / member.linkname
                try:
                    target.resolve().relative_to(dest.resolve())
                except ValueError:
                    outside.append(f"{member.name} -> {member.linkname}")
        tar.extractall(dest, filter="tar")
    print(f"{args.repo} {args.ref} = {sha} -> {dest}")
    for link in outside:
        print(f"  kept a link that points outside the tree: {link}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
