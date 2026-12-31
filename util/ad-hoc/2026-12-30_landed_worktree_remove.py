#!/usr/bin/env python3
"""
Remove the worktrees the landed-worktree survey judged safe, checking each one again first.

Project: juniper-ml
Sub-Project: ad-hoc tooling (local branch closing)
Author: Paul Calnon (authored via Amp)
Created: 2026-12-30
Status: ad-hoc -- one-off (the Overtoad approved this survey's 279 safe worktrees on 2026-12-31 UTC)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-30_landed_worktree_survey.py (the checks, imported from there);
         util/close_merged_branches.py (closes the branches afterwards; this script leaves them)

Only a worktree that DIR/worktree-survey.json calls SAFE or SAFE-FORCE is considered. It is skipped, with the reason
printed, unless it still has the surveyed branch and commit, has no open pull request, and passes every survey check
again. `git worktree remove` gets --force only where the fresh check finds disposable changes, and never twice, so git
still refuses a locked worktree. The branch stays.

DIR/removed.jsonl records each removal with the commits of the worktree's HEAD reflog, which goes with it. Until git
collects them, `git branch NAME SHA` brings one back.

Usage: python3 util/ad-hoc/2026-12-30_landed_worktree_remove.py --survey DIR [--repo NAME ...] [--apply]
Without --apply it only checks. Exit 0 done, 1 when a removal failed.
"""

from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import re
import subprocess  # nosec B404 -- fixed-argv git calls, never a shell
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("landed_worktree_survey", HERE / "2026-12-30_landed_worktree_survey.py")
survey = importlib.util.module_from_spec(spec)
spec.loader.exec_module(survey)
LOCK = threading.Lock()


def handle(row: dict, primary: Path, still_open: set[str], args: argparse.Namespace) -> str:
    """Check one worktree again and, with --apply, remove it. Returns removed, would-remove, skipped or FAILED."""
    tree = row["worktree"]
    now = {"repo": row["repo"], "worktree": tree, "reasons": {}}
    detail = ""
    if not Path(tree).is_dir():
        outcome, detail = "skipped", "already gone"
    else:
        try:
            head, branch = survey.git(tree, "rev-parse", "HEAD").strip(), survey.git(tree, "symbolic-ref", "--short", "-q", "HEAD", ok=(0, 1)).strip()
            reflog = survey.git(tree, "reflog", "show", "--format=%H", "HEAD").split()
            if (head, branch) != (row["tip"], row["branch"]):
                now["reasons"]["moved"] = f"{branch or 'detached'} at {head[:8]}"
            if row["branch"] in still_open:
                now["reasons"]["open-pr"] = "yes"
            if not now["reasons"]:
                survey.examine(now, survey.places_in_use()[0], args.idle_days)
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            now["reasons"]["unchecked"] = str(error)[:200]
        if now["reasons"]:
            outcome, detail = "skipped", "; ".join(f"{key} ({value})" for key, value in now["reasons"].items())
        elif not args.apply:
            outcome = "would-remove"
        else:
            force = ["--force"] if now.get("disposable") else []
            try:
                survey.git(str(primary), "worktree", "remove", *force, tree)
                outcome = "removed"
            except (RuntimeError, subprocess.TimeoutExpired) as error:
                outcome, detail = "FAILED", str(error)[:300]
            with LOCK, open(args.survey / "removed.jsonl", "a", encoding="utf-8") as record:
                record.write(json.dumps({"outcome": outcome, "repo": row["repo"], "branch": row["branch"], "tip": row["tip"], "worktree": tree, "mb": now.get("mb"), "forced": bool(force), "disposable": now.get("disposable"), "reflog": list(dict.fromkeys(reflog))}) + "\n")
    print(f"{outcome}\t{row['repo']}\t{row['branch']}\t{now.get('mb', 0)} MB\t{detail}", flush=True)
    return outcome


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--survey", required=True, type=Path)
    parser.add_argument("--repo", action="append", help="as juniper-canopy; default: every repository in the survey")
    parser.add_argument("--idle-days", type=float, default=7)
    parser.add_argument("--root", type=Path, default=Path.home() / "Development/python/Juniper")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    rows = [row for row in json.loads((args.survey / "worktree-survey.json").read_text()) if survey.verdict(row) != "KEEP"]
    totals: collections.Counter = collections.Counter()
    for name in sorted({row["repo"] for row in rows}):
        if args.repo and name not in args.repo:
            continue
        primary = args.root / name
        repo = survey.cmb.Repo(primary)
        slug = re.search(r"([^/:]+/[^/:]+?)(?:\.git)?/?$", repo.out("remote", "get-url", "origin")).group(1)
        still_open = {pr["headRefName"] for pr in survey.cmb.gh_json("pr", "list", "--repo", slug, "--state", "open", "--limit", "1000", "--json", "headRefName")}
        survey.MAIN_BLOBS[name] = {line.split()[0] for line in repo.out("rev-list", "--objects", "origin/main").splitlines()}
        mine = [row for row in rows if row["repo"] == name]
        with ThreadPoolExecutor(6) as pool:
            totals.update(pool.map(lambda row, primary=primary, still_open=still_open: handle(row, primary, still_open, args), mine))
    print("total:", dict(totals), flush=True)
    return 1 if totals["FAILED"] else 0


if __name__ == "__main__":
    sys.exit(main())
