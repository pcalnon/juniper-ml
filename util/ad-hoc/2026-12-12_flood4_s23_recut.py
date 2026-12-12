#!/usr/bin/env python3
"""Session 23: re-cut a builder lane's single scratch commit onto S's current origin/main, in a NEW scratch repo.

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 23)
Author: Paul Calnon
Created: 2026-12-12
Status: ad-hoc -- written and run by session 23 from tmp/flood4/session23/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session23/STATE_S23.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_flood4-session23-local-main-and-d11-landed-rulings-s23-builders-next.md

Usage: python3 recut.py BUILDER_LANE_DIR OUT_DIR

Creates OUT_DIR/repo (git init; alternates to the primary's object store and the builder repo's), fetches the
builder's head (manifest.json) and S's refs/remotes/origin/main, cherry-picks the head onto origin/main on branch
carrier/recut, and writes OUT_DIR/manifest.json (base, head, repo, files) plus copies of pr_body.md and
commit_message.txt. Stops on a conflict (exit 2). Never writes the builder's repo or S. Every git call runs with
S/tmp first in GIT_CEILING_DIRECTORIES and the location variables dropped.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

S = Path(str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast")
PRIMARY_OBJECTS = Path(str(Path.home()) + "/Development/python/Juniper/juniper-ml/.git/objects")


def env() -> dict:
    e = dict(os.environ)
    e["GIT_CEILING_DIRECTORIES"] = f"{S / 'tmp'}:{e.get('GIT_CEILING_DIRECTORIES', '')}".rstrip(":")
    for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES"):
        e.pop(k, None)
    return e


def git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=check, env=env())


def main() -> int:
    lane = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve()
    man = json.loads((lane / "manifest.json").read_text())
    src_repo = Path(man["repo"]).resolve()
    head = man["head"]
    repo = out / "repo"
    if repo.exists():
        shutil.rmtree(repo)
    repo.mkdir(parents=True)
    git(repo, "init", "-q")
    common = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip())
    assert str(common).startswith(str(out)), f"{common} not inside {out}"
    src_objects = Path(git(src_repo, "rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip()) / "objects"
    (repo / ".git/objects/info/alternates").write_text(f"{PRIMARY_OBJECTS}\n{src_objects}\n")
    git(repo, "config", "user.name", "flood4-lane")
    git(repo, "config", "user.email", "flood4-lane@localhost")
    git(repo, "config", "commit.gpgsign", "false")
    main_now = git(S, "rev-parse", "refs/remotes/origin/main").stdout.strip()
    git(repo, "fetch", "-q", str(S), f"+refs/remotes/origin/main:refs/remotes/origin/main")
    git(repo, "fetch", "-q", str(src_repo), f"+{head}:refs/heads/carrier/built")
    git(repo, "checkout", "-q", "-b", "carrier/recut", main_now)
    parents = git(repo, "rev-list", "--parents", "-n", "1", head).stdout.split()[1:]
    assert len(parents) == 1, f"head has {len(parents)} parents"
    pick = git(repo, "cherry-pick", "--allow-empty", "--keep-redundant-commits", head, check=False)
    if pick.returncode != 0:
        print("CONFLICT on cherry-pick:\n", pick.stdout[-2000:], pick.stderr[-2000:])
        print(git(repo, "status", "--short", check=False).stdout)
        return 2
    new_head = git(repo, "rev-parse", "HEAD").stdout.strip()
    files = []
    for line in git(repo, "diff", "--name-status", "--no-renames", f"{main_now}..{new_head}").stdout.splitlines():
        st, path = line.split("\t", 1)
        sha = hashlib.sha256((repo / path).read_bytes()).hexdigest() if st != "D" else None
        files.append({"path": path, "status": st, "sha256": sha})
    # same tree as the built commit for every carried path? (a clean re-cut changes no carried file)
    same = []
    for f in files:
        if f["status"] == "D":
            continue
        built = git(repo, "show", f"{head}:{f['path']}", check=False).stdout
        same.append((f["path"], built == (repo / f["path"]).read_text(errors="replace")))
    (out / "manifest.json").write_text(json.dumps({"base": main_now, "head": new_head, "repo": str(repo), "built_head": head, "files": files}, indent=2))
    for name in ("pr_body.md", "commit_message.txt", "close_comments.json"):
        if (lane / name).exists():
            shutil.copy2(lane / name, out / name)
    print(f"re-cut {head[:10]} (parent {parents[0][:10]}) -> {new_head[:10]} on origin/main {main_now[:10]}; {len(files)} files")
    for p, ok in same:
        print(("same-as-built " if ok else "CHANGED-by-merge ") + p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
