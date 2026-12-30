#!/usr/bin/env python3
"""Close local branches whose content is provably on origin/main, keeping a recovery tag for each.

Project: juniper-ml
Sub-Project: developer tooling (git)
Author: Paul Calnon (authored via Amp)
Created: 2026-12-30
Status: permanent utility
Related: notes/JUNIPER_2026-12-30_JUNIPER-ECOSYSTEM_LOCAL-BRANCH-CLOSING-DESIGN.md (the design and its measurements);
         tests/test_close_merged_branches.py; docs/REFERENCE.md § Closing Merged Local Branches

Without ``--apply`` it reports, and changes nothing but ``refs/remotes/origin/main``, which it fetches first.

A branch has landed when one of these holds:

- ``ancestor``: its tip is in origin/main's history.
- ``same patch``: its whole diff is one commit's diff on origin/main, byte for byte (a squash merge).
- ``nothing to add``: merging it into origin/main leaves origin/main's tree unchanged.
- ``merged head``: its tip is the head commit of a pull request GitHub merged into main.
- ``same files``: at its pull request's merge commit, every file it changed has its exact content and mode.

``git cherry`` and plain ``git patch-id`` are not used: both ignore whitespace, so a Python line landed at another
indentation would count. Nor is "it has a merged pull request" enough: commits can be added after the merge.

A landed branch is still kept while a worktree has it checked out, a pull request from it is open, it moved within
``--min-idle-days`` (a new branch looks merged until its first commit), or it is under ``backup/``.

Closing creates the annotated tag ``archive/branch/<branch>--<sha8>`` and then runs ``git branch -D``, which refuses a
branch any worktree uses. The tag is made with ``git mktag``, because ``git tag`` would ask for a signature per branch
under ``tag.gpgSign``. Tags are never pushed. ``git branch <branch> <tag>`` brings a branch back.

Exit codes: 0 done; 1 a repository was skipped or a branch could not be closed; 2 usage error.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess  # nosec B404 -- fixed-argv git and gh calls, never a shell
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from local_main_sync import FETCH_REFSPEC, LOCATION_ENV, NO_AUTO_MAINTENANCE

DEFAULT_REPO = "juniper-ml"
MAIN_REF = "refs/remotes/origin/main"
TAG_PREFIX = "archive/branch/"
PR_LIMIT = 20000
DIFF_OPTIONS = ("--binary", "--full-index", "--no-renames", "--no-textconv", "--no-ext-diff", "--no-color")


class RepoError(Exception):
    """This repository cannot be judged, so none of its branches may be closed."""


@dataclass
class Branch:
    name: str
    tip: str
    upstream: str
    committed: int
    worktree: str
    proof: str = ""
    pr: int | None = None
    keep: str = ""


@dataclass
class Report:
    repo: str
    branches: list[Branch] = field(default_factory=list)
    closed: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    error: str = ""

    def count(self, landed: bool, held: bool | None = None, keep: bool | None = None) -> int:
        return sum(bool(b.proof) == landed and held in (None, bool(b.worktree)) and keep in (None, bool(b.keep)) for b in self.branches)


class Repo:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.env = {key: value for key, value in os.environ.items() if key not in LOCATION_ENV}
        self.env.update(LC_ALL="C", GIT_TERMINAL_PROMPT="0")

    def argv(self, *args: str) -> list[str]:
        return ["git", *NO_AUTO_MAINTENANCE, "-C", str(self.path), *args]

    def run(self, *args: str, stdin: bytes | None = None) -> subprocess.CompletedProcess[bytes]:
        return subprocess.run(self.argv(*args), input=stdin, capture_output=True, env=self.env)  # nosec B603

    def out(self, *args: str, stdin: bytes | None = None) -> str:
        proc = self.run(*args, stdin=stdin)
        if proc.returncode != 0:
            raise RepoError(f"git {args[0]} failed: {os.fsdecode(proc.stderr).strip()[:300]}")
        return os.fsdecode(proc.stdout).rstrip("\n")

    def commit(self, ref: str) -> str | None:
        proc = self.run("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
        return os.fsdecode(proc.stdout).strip() if proc.returncode == 0 else None

    def paths(self, left: str, right: str) -> set[str]:
        return set(filter(None, self.out("diff-tree", "-r", "-z", "--name-only", "--no-renames", left, right).split("\0")))

    def patch_ids(self, *producer: str) -> set[str]:
        """The verbatim patch ids of what a git command prints, streamed: main's whole history is too big to hold."""
        with subprocess.Popen(self.argv(*producer), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=self.env) as source:  # nosec B603
            ids = subprocess.run(self.argv("patch-id", "--verbatim"), stdin=source.stdout, capture_output=True, env=self.env)  # nosec B603
        if source.returncode != 0 or ids.returncode != 0:
            raise RepoError(f"git {producer[0]} | git patch-id failed")
        return {line.split()[0] for line in os.fsdecode(ids.stdout).splitlines()}


def gh_json(*args: str):
    try:
        proc = subprocess.run(["gh", *args], capture_output=True, text=True)  # nosec B603 B607
    except OSError as error:
        raise RepoError(f"gh could not be run: {error}") from error
    if proc.returncode != 0:
        raise RepoError(f"gh {args[0]} {args[1]} failed: {proc.stderr.strip()[:300]}")
    try:
        return json.loads(proc.stdout)
    except ValueError as error:
        raise RepoError(f"gh {args[0]} {args[1]} did not print JSON") from error


def local_branches(repo: Repo) -> list[Branch]:
    # %(worktreepath) is last: a path may hold a tab.
    layout = "%09".join(("%(refname:lstrip=2)", "%(objectname)", "%(upstream:short)", "%(committerdate:unix)", "%(worktreepath)"))
    rows = [line.split("\t", 4) for line in repo.out("for-each-ref", f"--format={layout}", "refs/heads").splitlines()]
    return [Branch(name, tip, upstream, int(committed), worktree) for name, tip, upstream, committed, worktree in rows if name != "main"]


def prove(repo: Repo, branch: Branch, main: str, main_ids: set[str], prs: list[dict]) -> None:
    """Set ``branch.proof``, and ``branch.pr`` when a merged pull request carries the branch."""
    merged = [pr for pr in prs if pr["state"] == "MERGED" and pr["baseRefName"] == "main"]
    exact = next((pr for pr in merged if pr["headRefOid"] == branch.tip), None)
    named = [pr for pr in merged if pr["headRefName"] == branch.name and pr["mergeCommit"]]
    if exact:
        branch.pr = exact["number"]
    if repo.run("merge-base", "--is-ancestor", branch.tip, main).returncode == 0:
        branch.proof = "ancestor"
        return
    if exact:
        branch.proof = "merged head"
        return
    base = repo.run("merge-base", main, branch.tip)
    if base.returncode != 0:
        return
    fork = os.fsdecode(base.stdout).strip()
    changed = repo.paths(fork, branch.tip)
    for pr in named:
        landed = repo.commit(pr["mergeCommit"]["oid"])
        if landed and changed and not changed & repo.paths(branch.tip, landed):
            branch.proof, branch.pr = "same files", pr["number"]
            return
    if repo.patch_ids("diff", *DIFF_OPTIONS, fork, branch.tip) & main_ids:
        branch.proof = "same patch"
        return
    merge = repo.run("merge-tree", "--write-tree", "--no-messages", main, branch.tip)
    if merge.returncode == 0 and os.fsdecode(merge.stdout).strip() == repo.out("rev-parse", f"{main}^{{tree}}"):
        branch.proof = "nothing to add"


def keep_reason(repo: Repo, branch: Branch, prs: list[dict], min_idle_days: float) -> str:
    if branch.worktree:
        return f"checked out in {branch.worktree}"
    still_open = [pr["number"] for pr in prs if pr["state"] == "OPEN" and branch.name == pr["headRefName"]]
    if still_open:
        return f"pull request #{still_open[0]} is open"
    if branch.name.startswith("backup/"):
        return "a recovery branch (backup/)"
    # %gd is refs/heads/x@{<unix time>}. A reflog with no entries left (they expire) leaves the commit date.
    moved = re.search(r"@\{(\d+)\}$", repo.out("log", "-g", "-1", "--date=unix", "--format=%gd", f"refs/heads/{branch.name}", "--"))
    idle = (time.time() - (int(moved.group(1)) if moved else branch.committed)) / 86400
    return f"moved {max(idle, 0):.1f} days ago" if idle < min_idle_days else ""


def survey(repo: Repo, report: Report, min_idle_days: float) -> None:
    url = repo.out("remote", "get-url", "origin")
    slug = re.search(r"([^/:]+/[^/:]+?)(?:\.git)?/?$", url)
    if not slug:
        raise RepoError(f"cannot read a GitHub repository from origin's URL {url!r}")
    if gh_json("repo", "view", slug.group(1), "--json", "isArchived")["isArchived"]:
        raise RepoError("archived on GitHub")
    repo.out("fetch", "--quiet", "--no-tags", "origin", FETCH_REFSPEC)
    main = repo.out("rev-parse", MAIN_REF)
    prs = gh_json("pr", "list", "--repo", slug.group(1), "--state", "all", "--limit", str(PR_LIMIT), "--json", "number,state,headRefName,headRefOid,baseRefName,mergeCommit")
    if len(prs) >= PR_LIMIT:
        raise RepoError(f"{PR_LIMIT} or more pull requests: the list may be cut short")
    main_ids = repo.patch_ids("log", "-p", *DIFF_OPTIONS, "--first-parent", "-m", main)
    branches = local_branches(repo)

    def judge(branch: Branch) -> None:
        prove(repo, branch, main, main_ids, prs)
        branch.keep = keep_reason(repo, branch, prs, min_idle_days) if branch.proof else "not proven to be on main"

    with ThreadPoolExecutor() as pool:
        list(pool.map(judge, branches))
    report.branches = branches


def close(repo: Repo, branch: Branch) -> str:
    """Tag the branch, then delete it. Returns what went wrong, or an empty string."""
    ref, tag = f"refs/heads/{branch.name}", f"{TAG_PREFIX}{branch.name}--{branch.tip[:8]}"
    if repo.commit(ref) != branch.tip:
        return "it moved during the run"
    notes = [f"Closed local branch {branch.name}", "", f"Closed: {dt.datetime.now(dt.UTC):%Y-%m-%dT%H:%M:%SZ}", f"Proof: {branch.proof}"]
    notes += [f"Pull request: #{branch.pr}"] if branch.pr else []
    notes += [f"Upstream: {branch.upstream}"] if branch.upstream else []
    text = f"object {branch.tip}\ntype commit\ntag {tag}\ntagger {repo.out('var', 'GIT_COMMITTER_IDENT')}\n\n" + "\n".join(notes) + "\n"
    made = ""
    if repo.commit(f"refs/tags/{tag}") is None:
        made = repo.out("mktag", stdin=os.fsencode(text))
        repo.run("update-ref", f"refs/tags/{tag}", made, "0" * len(made))
    if repo.commit(f"refs/tags/{tag}") != branch.tip:
        return f"the tag {tag} could not be created"
    deleted = repo.run("branch", "-D", "--", branch.name)
    if deleted.returncode != 0:
        if made:
            repo.run("update-ref", "-d", f"refs/tags/{tag}", made)
        return os.fsdecode(deleted.stderr).strip()
    was = re.search(r"\(was ([0-9a-f]+)\)", os.fsdecode(deleted.stdout))
    if was and branch.tip.startswith(was.group(1)):
        return ""
    # The branch moved between the check above and the delete. Git named the commit it dropped; put it back.
    lost = repo.commit(was.group(1)) if was else None
    if lost and repo.run("update-ref", ref, lost, "0" * len(lost)).returncode == 0:
        return f"it moved during the run; restored at {lost[:8]}"
    return f"it moved during the run and could not be restored; git said: {os.fsdecode(deleted.stdout).strip()}"


def process(path: Path, args: argparse.Namespace) -> Report:
    report, repo = Report(path.name), Repo(path)
    print(f"\n== {path.name}", flush=True)
    try:
        survey(repo, report, args.min_idle_days)
        for branch in sorted(report.branches, key=lambda b: (bool(b.keep), not b.proof, b.name)):
            detail = branch.proof + (f", #{branch.pr}" if branch.pr else "")
            if branch.keep:
                print(f"  keep   {branch.name}  ({branch.keep}{'; landed: ' + detail if branch.proof else ''})")
                continue
            problem = close(repo, branch) if args.apply else ""
            if problem:
                report.failed.append(branch.name)
                print(f"  FAILED {branch.name}  ({problem})")
            else:
                report.closed.append(branch.name)
                print(f"  {'closed' if args.apply else 'close '} {branch.name}  ({detail})", flush=True)
    except RepoError as error:
        report.error = str(error)
        print(f"  SKIPPED: {error}")
    return report


def summarize(reports: list[Report], applied: bool) -> None:
    row = "{:<24}{:>9}{:>11}{:>13}{:>12}{:>12}{:>8}"
    print("\n" + row.format("repo", "branches", "closed" if applied else "can close", "in worktree", "landed,kept", "not proven", "failed"))
    totals = [0] * 6
    for r in reports:
        if r.error:
            print(f"{r.repo:<24}SKIPPED: {r.error}" + (f" (after closing {len(r.closed)})" if applied and r.closed else ""))
            continue
        cells = [len(r.branches), len(r.closed), r.count(True, held=True), r.count(True, held=False, keep=True), r.count(False), len(r.failed)]
        totals = [a + b for a, b in zip(totals, cells)]
        print(row.format(r.repo, *cells))
    print(row.format("total", *totals))
    if not applied:
        print("\nReport only: nothing was closed. --apply tags and closes the branches marked 'close'.")
    elif totals[1]:
        print(f"\nBring one back:  git tag -l '{TAG_PREFIX}*<words>*'  then  git branch <branch> <tag>")


def find_repos(args: argparse.Namespace, parser: argparse.ArgumentParser) -> list[Path]:
    """Primary checkouts only: a linked worktree's .git is a file."""
    root = Path(args.root)
    known = {path.name: path for path in sorted(root.glob("juniper-*")) if (path / ".git").is_dir()}
    if args.all_repos:
        names = list(known)
    else:
        names = [name if name.startswith("juniper-") else f"juniper-{name}" for name in dict.fromkeys(args.repo or [DEFAULT_REPO])]
    unknown = [name for name in names if name not in known]
    if unknown or not names:
        parser.error(f"no checkout of {', '.join(unknown) or 'any juniper-* repository'} under {root}")
    return [known[name] for name in names]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog="Exit codes: 0 done; 1 a repository was skipped or a branch could not be closed; 2 usage error.")
    which = parser.add_mutually_exclusive_group()
    which.add_argument("--repo", action="append", metavar="NAME", help=f"a repository, as canopy or juniper-canopy; repeatable (default: {DEFAULT_REPO})")
    which.add_argument("--all-repos", action="store_true", help="every juniper-* checkout under the root that GitHub does not list as archived")
    parser.add_argument("--apply", action="store_true", help="tag and close the branches; without it, only report")
    parser.add_argument("--min-idle-days", type=float, default=3, metavar="DAYS", help="keep a branch that moved more recently than this (default: 3)")
    parser.add_argument("--root", default=os.environ.get("JUNIPER_ROOT") or str(Path.home() / "Development/python/Juniper"), help="the Juniper root (default: $JUNIPER_ROOT, else ~/Development/python/Juniper)")
    args = parser.parse_args(argv)
    reports = [process(path, args) for path in find_repos(args, parser)]
    summarize(reports, args.apply)
    return 1 if any(r.error or r.failed for r in reports) else 0


if __name__ == "__main__":
    sys.exit(main())
