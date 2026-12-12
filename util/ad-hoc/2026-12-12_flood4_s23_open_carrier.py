#!/usr/bin/env python3
"""Session 23: open a builder lane's scratch commit as a GitHub-signed juniper-ml PR (util/open_signed_pr.py).

Project: juniper-ml
Sub-Project: ad-hoc tooling (the Cursor flood of 2026-12-04/05, flood-4 arc session 23)
Author: Paul Calnon
Created: 2026-12-12
Status: ad-hoc -- written and run by session 23 from tmp/flood4/session23/tools/ (its logs and outputs stay there)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/flood4/session23/STATE_S23.txt; prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-12_flood4-session23-local-main-and-d11-landed-rulings-s23-builders-next.md

Usage: python3 open_carrier.py LANE_DIR BRANCH [--execute]

Reads LANE_DIR/manifest.json (base, head, repo), checks that the scratch repo is clean at head, that head's single
parent is S's current refs/remotes/origin/main, builds the --add / --delete list from `git diff --name-status`,
writes the commit body (the lane's commit_message.txt body with the attribution lines appended to its trailer block)
and the PR body (pr_body.md plus the attribution footer) into LANE_DIR/open/, and runs open_signed_pr.py --dry-run
(or for real with --execute). Every git call runs with S/tmp first in GIT_CEILING_DIRECTORIES.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

S = Path(str(Path.home()) + "/Development/python/Juniper/juniper-ml/.claude/worktrees/hidden-scribbling-toast")
CO_AUTHOR = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
SESSION = "Claude-Session: https://claude.ai/code/session_016H76AjX4f4aPuMLWb4E8Dx"
FOOTER = "\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)\n\nhttps://claude.ai/code/session_016H76AjX4f4aPuMLWb4E8Dx\n"


def env() -> dict:
    e = dict(os.environ)
    e["GIT_CEILING_DIRECTORIES"] = f"{S / 'tmp'}:{e.get('GIT_CEILING_DIRECTORIES', '')}".rstrip(":")
    for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"):
        e.pop(k, None)
    return e


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True, env=env()).stdout


def main() -> int:
    lane = Path(sys.argv[1]).resolve()
    branch = sys.argv[2]
    execute = "--execute" in sys.argv[3:]
    man = json.loads((lane / "manifest.json").read_text())
    repo = Path(man["repo"]).resolve()
    head = man["head"]
    common = Path(git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
    assert str(common).startswith(str(lane)), f"scratch repo {common} is not inside {lane}"
    assert git(repo, "rev-parse", "HEAD").strip() == head, "scratch HEAD is not the manifest head"
    assert git(repo, "status", "--porcelain", "--untracked-files=no").strip() == "", "scratch repo has uncommitted changes"
    parents = git(repo, "rev-list", "--parents", "-n", "1", head).split()[1:]
    main_now = git(S, "rev-parse", "refs/remotes/origin/main").strip()
    print(f"head {head[:10]} parents {[p[:10] for p in parents]} origin/main {main_now[:10]}")
    if parents != [main_now]:
        print("STOP: the carrier is not a single commit on the current origin/main -- re-cut it first")
        return 2
    adds, dels = [], []
    for line in git(repo, "diff", "--name-status", "--no-renames", f"{main_now}..{head}").splitlines():
        status, path = line.split("\t", 1)
        if status == "D":
            dels.append(path)
        else:
            adds.append(path)
    msg = git(repo, "log", "-1", "--format=%B", head).rstrip("\n")
    subject, _, body = msg.partition("\n")
    body = body.strip("\n")
    paragraphs = body.split("\n\n")
    last = paragraphs[-1] if paragraphs else ""
    trailer_like = last and all((":" in ln and not ln.startswith(" ")) for ln in last.splitlines())
    missing = [t for t in (CO_AUTHOR, SESSION) if t not in last.splitlines()]
    if trailer_like:
        paragraphs[-1] = "\n".join([last, *missing])
    elif missing:
        paragraphs.append("\n".join(missing))
    out = lane / "open"
    out.mkdir(exist_ok=True)
    (out / "commit_body.txt").write_text("\n\n".join(paragraphs) + "\n")
    pr_body = (lane / "pr_body.md").read_text().rstrip("\n")
    if "Generated with [Claude Code]" not in pr_body:
        pr_body += FOOTER
    else:
        pr_body += "\n"
    (out / "pr_body.md").write_text(pr_body)
    (out / "files.json").write_text(json.dumps({"adds": adds, "dels": dels, "base": main_now, "head": head}, indent=2))
    cmd = ["python3", str(S / "util/open_signed_pr.py"), "--repo", "juniper-ml", "--branch", branch, "--message", subject, "--commit-body-file", str(out / "commit_body.txt"), "--title", subject, "--body-file", str(out / "pr_body.md")]
    for p in adds:
        cmd += ["--add", f"{repo / p}:{p}"]
    for p in dels:
        cmd += ["--delete", p]
    if not execute:
        cmd.append("--dry-run")
    print(f"subject: {subject}\nadds {len(adds)} dels {len(dels)}; {'EXECUTE' if execute else 'dry run'}")
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(S))
    print(r.stdout[-3000:])
    print(r.stderr[-2000:])
    print("rc", r.returncode)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
