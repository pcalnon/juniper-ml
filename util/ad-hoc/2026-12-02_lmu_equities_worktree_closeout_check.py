#!/usr/bin/env python3
"""
Classify every file of a worktree (outside tmp/ and .git) against two git trees, offline, to show what a removal would lose.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-02
Status: ad-hoc -- one-off (closing the LMU x equities skill study arc after juniper-ml#2751 merged)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-04_dirty_worktree_files_landed_check.py (the same question per dirty path, through the
         GitHub API; it needs the dirty list from `git status`, which a worktree-isolated session may not run in a
         sibling worktree), notes/JUNIPER_2026-06-25_JUNIPER-ML_WORKTREE-CLEANUP-PROCEDURE-V2.md

Runs no git. The two trees come from `git ls-tree -r <commit>` files written beforehand (in the caller's own
checkout): BASE, the commit the worktree's branch sits on, and MAIN, current main. Each file's git blob sha is
computed from its bytes (a symlink from its target text) and the file is classed:

  unchanged   its blob equals BASE's at that path (a tracked file nobody touched)
  landed      its blob equals MAIN's at that path
  landed_lfs  a .png that MAIN holds as a Git LFS pointer whose oid is the file's sha256 (checked here)
  superseded  the path is in MAIN or BASE with other content: an older or newer draft of tracked work
  only_here   the path is in neither tree: content that exists only in this worktree

Usage:
    python3 util/ad-hoc/2026-12-02_lmu_equities_worktree_closeout_check.py BASE_TREE MAIN_TREE OUT_JSON WORKTREE [WORKTREE ...]

Prints the counts per class and every path outside unchanged / landed / landed_lfs; writes all paths to OUT_JSON.
Exit 0 when every file of every worktree is unchanged, landed or landed_lfs; 1 otherwise. Read-only on the trees.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys

SKIP_TOP = {"tmp", ".git"}
CLASSES = ("unchanged", "landed", "landed_lfs", "superseded", "only_here")


def read_tree(path: str) -> dict[str, str]:
    """Map path -> blob sha from a `git ls-tree -r` listing."""
    out: dict[str, str] = {}
    with open(path) as fh:
        for line in fh:
            meta, name = line.rstrip("\n").split("\t", 1)
            out[name] = meta.split()[2]
    return out


def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def classify(top: str, base: dict[str, str], main: dict[str, str], lfs: dict[str, set[str]]) -> dict[str, list[str]]:
    cls: dict[str, list[str]] = {c: [] for c in CLASSES}
    for dirpath, dirs, files in os.walk(top):
        rel_dir = os.path.relpath(dirpath, top)
        if rel_dir == ".":
            dirs[:] = [d for d in dirs if d not in SKIP_TOP]
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for name in files:
            rel = os.path.normpath(os.path.join(rel_dir, name))
            if rel in SKIP_TOP:
                continue
            full = os.path.join(dirpath, name)
            if os.path.islink(full):
                data = os.readlink(full).encode()
            else:
                with open(full, "rb") as fh:
                    data = fh.read()
            sha = blob_sha(data)
            if base.get(rel) == sha:
                cls["unchanged"].append(rel)
            elif main.get(rel) == sha:
                cls["landed"].append(rel)
            elif rel in lfs and hashlib.sha256(data).hexdigest() in lfs[rel]:
                cls["landed_lfs"].append(rel)
            elif rel in main or rel in base:
                cls["superseded"].append(rel)
            else:
                cls["only_here"].append(rel)
    return cls


def main_() -> int:
    if len(sys.argv) < 5:
        print(__doc__)
        return 2
    base, main = read_tree(sys.argv[1]), read_tree(sys.argv[2])
    out_json = sys.argv[3]
    # LFS pointers: a worktree holds the smudged binary while the tree lists the pointer blob, so an LFS file is
    # matched by its sha256 against the pointer oids. The caller passes them in a side file next to MAIN_TREE
    # (MAIN_TREE + ".lfs"), one "<sha256> [*|-] <path>" line each, as `git lfs ls-files --long <commit>` prints them
    # (BASE's and MAIN's lists concatenated; a path may carry several oids). Absent -> no LFS matching.
    lfs: dict[str, set[str]] = {}
    side = sys.argv[2] + ".lfs"
    if os.path.exists(side):
        with open(side) as fh:
            for line in fh:
                parts = line.split()
                if not parts:
                    continue
                path = " ".join(parts[2:]) if len(parts) > 2 and parts[1] in ("*", "-") else " ".join(parts[1:])
                lfs.setdefault(path, set()).add(parts[0])
    report: dict[str, dict[str, list[str]]] = {}
    clean = True
    for top in sys.argv[4:]:
        cls = classify(top, base, main, lfs)
        report[top] = cls
        print(f"{os.path.basename(top)}: " + ", ".join(f"{c} {len(cls[c])}" for c in CLASSES))
        for c in ("superseded", "only_here"):
            for rel in sorted(cls[c]):
                print(f"   {c:10s} {rel}")
            clean &= not cls[c]
    with open(out_json, "w") as fh:
        json.dump(report, fh, indent=1, sort_keys=True)
    return 0 if clean else 1


if __name__ == "__main__":
    raise SystemExit(main_())
