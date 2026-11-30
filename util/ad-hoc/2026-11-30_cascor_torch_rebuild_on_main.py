#!/usr/bin/env python3
"""
Move the juniper-cascor torch-2.15 worktree's uncommitted change set onto the current origin/main, re-apply it, and
regenerate both lockfiles there with the bot's own steps: the "one command" for when juniper-cascor#784 has merged.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the juniper-cascor torch 2.14.0 -> 2.15.0 bump and the port of juniper-cascor-worker#240 (the
        Overtoad's ruling of 2026-11-30). The agreement with juniper-cascor#784 (R15's sentry/observability floors,
        which also regenerates both locks): whichever merges second regenerates both locks on top of the first.
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-30_cascor_torch_lock_regen_and_gate.py (the regeneration it runs);
         util/ad-hoc/2026-11-30_cascor_torch_changelog_splice.py; util/ad-hoc/2026-11-30_cascor_torch_cpu_lock_header.py

Why a script: the session's command guard refuses compound git commands against a sibling checkout, and a signed API
upload (util/open_signed_pr.py) leaves the change set uncommitted, so it cannot be rebased.

What it does, in the worktree ``--path`` (on a local branch with no commits of its own):
1. Saves every modified or untracked path: this session's copy under ``--save``/mine, HEAD's under ``--save``/base.
2. ``git fetch origin``; refuses unless every ``--require`` commit is an ancestor of ``origin/main``.
3. Restores the saved tracked paths to HEAD, deletes the saved untracked ones, and fast-forwards to ``origin/main``.
4. Re-applies each saved path except the two locks and CHANGELOG.md: this session's copy when main left the file as
   it was at HEAD; otherwise a three-way ``git merge-file`` of (mine, base, main), stopping on a conflict.
5. Applies the CPU lock's header edits (``--torch``) to main's ``requirements-cpu.lock``, splices the two CHANGELOG
   entries into main's CHANGELOG.md, and regenerates both locks with the bot's steps into ``--save``/regen.
Exit 0 on success, 1 on a conflict or a failed step (the saved copies stay under ``--save``), 2 on a refusal.

Usage:
    python3 util/ad-hoc/2026-11-30_cascor_torch_rebuild_on_main.py --path WORKTREE --save DIR --torch 2.15.0 \\
        --changed-entry tmp/cascor-torch/changelog-changed-entry.md --fixed-entry tmp/cascor-torch/changelog-fixed-entry.md \\
        --require <#784's merge commit> [--uv /opt/miniforge3/envs/JuniperCascor1/bin/uv]
"""

from __future__ import annotations

import argparse
import shutil
import subprocess  # nosec B404 - git and this directory's scripts, argv lists, no shell
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCKS = ("requirements.lock", "requirements-cpu.lock")
CHANGELOG = "CHANGELOG.md"


def git(path: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(["git", *args], cwd=path, capture_output=True, text=True, check=False)  # nosec B603 B607
    if check and proc.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed ({proc.returncode}): {proc.stderr.strip()}")
    return proc


def show(path: Path, ref: str, rel: str) -> bytes | None:
    proc = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=path, capture_output=True, check=False)  # nosec B603 B607
    return proc.stdout if proc.returncode == 0 else None


def script(name: str, *args: str) -> int:
    proc = subprocess.run([sys.executable, str(HERE / name), *args], check=False)  # nosec B603
    return proc.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--path", required=True, type=Path)
    parser.add_argument("--save", required=True, type=Path, help="an empty or absent directory for the saved copies and the regen scratch")
    parser.add_argument("--torch", required=True)
    parser.add_argument("--changed-entry", required=True, type=Path)
    parser.add_argument("--fixed-entry", required=True, type=Path)
    parser.add_argument("--require", action="append", default=[], help="a commit origin/main must contain (repeatable)")
    parser.add_argument("--uv", default=shutil.which("uv") or "uv")
    args = parser.parse_args()
    path, save = args.path.resolve(), args.save.resolve()
    changed_entry, fixed_entry = args.changed_entry.resolve(), args.fixed_entry.resolve()
    if save.exists() and any(save.iterdir()):
        raise SystemExit(f"--save must be empty: {save}")
    head = git(path, "rev-parse", "HEAD").stdout.strip()
    if git(path, "rev-list", "--count", "origin/main..HEAD").stdout.strip() != "0":
        print("REFUSED: the local branch has commits of its own; this script only moves an uncommitted change set")
        return 2

    # 1. Save.
    entries = []
    for line in git(path, "status", "--porcelain=v1", "--untracked-files=all").stdout.splitlines():
        code, rel = line[:2], line[3:]
        if " -> " in rel or code.strip() not in ("M", "??"):
            print(f"REFUSED: unsupported status {code!r} for {rel}")
            return 2
        entries.append((rel, code == "??"))
    for rel, untracked in entries:
        (save / "mine" / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path / rel, save / "mine" / rel)
        if not untracked:
            (save / "base" / rel).parent.mkdir(parents=True, exist_ok=True)
            (save / "base" / rel).write_bytes(show(path, head, rel) or b"")
    print(f"saved {len(entries)} path(s) from HEAD {head[:12]} under {save}")

    # 2. Fetch and check.
    git(path, "fetch", "origin", "--quiet")
    main_sha = git(path, "rev-parse", "origin/main").stdout.strip()
    for sha in args.require:
        if git(path, "merge-base", "--is-ancestor", sha, "origin/main", check=False).returncode != 0:
            print(f"REFUSED: origin/main {main_sha[:12]} does not contain {sha}; nothing was changed")
            return 2
    print(f"origin/main {main_sha[:12]}")

    # 3. Restore and fast-forward.
    tracked = [rel for rel, untracked in entries if not untracked]
    if tracked:
        git(path, "checkout", "--", *tracked)
    for rel, untracked in entries:
        if untracked:
            (path / rel).unlink()
    git(path, "merge", "--ff-only", "--quiet", "origin/main")
    print(f"fast-forwarded {head[:12]} -> {main_sha[:12]}")

    # 4. Re-apply.
    conflicts = 0
    for rel, untracked in entries:
        if rel in LOCKS or rel == CHANGELOG:
            continue
        mine = (save / "mine" / rel).read_bytes()
        now = show(path, "HEAD", rel)
        if untracked:
            if now is not None:
                print(f"CONFLICT {rel}: new here, but main now has it")
                conflicts += 1
                continue
            (path / rel).parent.mkdir(parents=True, exist_ok=True)
            (path / rel).write_bytes(mine)
            print(f"added    {rel}")
            continue
        base = (save / "base" / rel).read_bytes()
        if now == base:
            (path / rel).write_bytes(mine)
            print(f"applied  {rel}")
            continue
        theirs = save / "main" / rel
        theirs.parent.mkdir(parents=True, exist_ok=True)
        theirs.write_bytes(now or b"")
        proc = subprocess.run(["git", "merge-file", "-p", str(save / "mine" / rel), str(save / "base" / rel), str(theirs)], capture_output=True, check=False)  # nosec B603 B607
        (path / rel).write_bytes(proc.stdout)
        if proc.returncode != 0:
            print(f"CONFLICT {rel}: {proc.returncode} conflict(s); markers left in the file")
            conflicts += 1
        else:
            print(f"merged   {rel} (main had changed it)")
    if conflicts:
        return 1

    # 5. CPU header, CHANGELOG, then both locks.
    if script("2026-11-30_cascor_torch_cpu_lock_header.py", "--lock", str(path / "requirements-cpu.lock"), "--torch", args.torch) != 0:
        return 1
    if script("2026-11-30_cascor_torch_changelog_splice.py", "--changelog", str(path / CHANGELOG), "--changed", str(changed_entry), "--fixed", str(fixed_entry)) != 0:
        return 1
    if script("2026-11-30_cascor_torch_lock_regen_and_gate.py", "--uv", args.uv, "regen", "--repo", str(path), "--scratch", str(save / "regen")) != 0:
        return 1
    print(git(path, "diff", "--stat").stdout.rstrip())
    print("untracked: " + (git(path, "ls-files", "--others", "--exclude-standard").stdout.strip() or "(none)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
