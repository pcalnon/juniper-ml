#!/usr/bin/env python3
"""
Before a whole-file signed upload: prove each file the worktree changed differs from the repo's CURRENT main by its own hunks only.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-30
Status: ad-hoc -- the run_tests rollout, step 5.5 of § 4.3 of
        notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_RUN-TESTS-ENGINE-EXTRACTION-PROPOSAL.md (juniper-cascor)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/open_signed_pr.py (the upload); util/ad-hoc/2026-11-30_run_tests_cascor_rebase_worktree.py (the move
         onto main that comes first)

Why this exists
---------------
util/open_signed_pr.py uploads whole files. If main moved after the worktree's base, an upload would silently revert
whatever main changed in those files (the commit/PR mechanics trap). This reads main's tip from the GitHub API, then:

- the worktree's HEAD must BE that tip (else: move the work first, with the rebase script);
- for every path the worktree changed, main's copy at that tip, fetched with ``gh api .../contents/<path>?ref=<sha>``,
  must equal HEAD's copy byte for byte, so the upload's diff against main is exactly the worktree's own diff; a path
  the worktree adds must not exist on main;
- AGENTS.md's ``**Last Updated**:`` must be today's UTC date (the AGENTS.md Date Check reads ``date -u`` at CI time).

It prints, per path, the size of the worktree's diff against HEAD, and the sha the new commit's parent must be.
Read-only. Exit 0 when every check holds, 1 otherwise.

Usage:
    python3 util/ad-hoc/2026-11-30_run_tests_cascor_pre_upload_check.py --path WORKTREE [--repo pcalnon/juniper-cascor]
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess  # nosec B404 - git and gh only, argv lists, no shell
from pathlib import Path


def run(argv: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(argv, cwd=cwd, capture_output=True, check=False)  # nosec B603 B607


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--path", required=True, type=Path)
    parser.add_argument("--repo", default="pcalnon/juniper-cascor")
    args = parser.parse_args()
    path = args.path.resolve()
    tip = run(["gh", "api", f"repos/{args.repo}/branches/main", "--jq", ".commit.sha"]).stdout.decode().strip()
    head = run(["git", "-C", str(path), "rev-parse", "HEAD"]).stdout.decode().strip()
    bad = 0
    print(f"main tip (API) {tip}\nworktree HEAD  {head}")
    if not tip or tip != head:
        print("FAIL  the worktree is not on main's tip: move the work first (2026-11-30_run_tests_cascor_rebase_worktree.py)")
        bad += 1
    status = run(["git", "-C", str(path), "status", "--porcelain=v1", "--untracked-files=all"]).stdout.decode()
    for line in status.splitlines():
        code, rel = line[:2], line[3:]
        if rel.startswith("tmp/"):
            continue
        remote = run(["gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{args.repo}/contents/{rel}?ref={tip}"])
        if code.strip() == "??":
            ok = remote.returncode != 0
            print(f"{'ok  ' if ok else 'FAIL'}  {rel}: new here, {'absent on main' if ok else 'ALREADY ON MAIN'}")
        else:
            mine = run(["git", "-C", str(path), "show", f"HEAD:{rel}"]).stdout
            ok = remote.returncode == 0 and remote.stdout == mine
            stat = run(["git", "-C", str(path), "diff", "--numstat", "HEAD", "--", rel]).stdout.decode().split()
            print(f"{'ok  ' if ok else 'FAIL'}  {rel}: main's copy {'equals' if ok else 'DIFFERS FROM'} HEAD's; the upload adds +{stat[0] if stat else '?'} -{stat[1] if stat else '?'}")
        bad += not ok
    today = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    agents = (path / "AGENTS.md").read_text(encoding="utf-8")
    stamp = re.search(r"^\*\*Last Updated\*\*:\s*(\S+)", agents, re.M)
    ok = bool(stamp) and stamp.group(1) == today
    print(f"{'ok  ' if ok else 'FAIL'}  AGENTS.md Last Updated {stamp.group(1) if stamp else '(none)'}; UTC today {today}")
    bad += not ok
    print(f"the new commit's parent must be {tip}" if not bad else f"{bad} check(s) failed: do not upload")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
