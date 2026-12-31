#!/usr/bin/env python3
"""
Survey the worktrees that hold landed branches, and say which can be removed without losing anything. Read-only.

Project: juniper-ml
Sub-Project: ad-hoc tooling (local branch closing)
Author: Paul Calnon (authored via Amp)
Created: 2026-12-30
Status: ad-hoc -- one-off survey; it removes nothing
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/close_merged_branches.py (decides what has landed);
         notes/JUNIPER_2026-09-12_JUNIPER-ML_WORKTREE-CLEANUP-PROTOCOL-V3-DESIGN.md sections 3 and 7.2 (the checks)

util/close_merged_branches.py keeps a landed branch while a worktree has it checked out. Removing the worktree also
deletes its ignored files, which `git status` does not show. Each worktree gets every reason that applies:

  locked, in-use     locked, or a process has its cwd or an open file inside
  recent             a file in it changed, or its HEAD moved, within --idle-days (7). HEAD's time is the last reflog
                     entry's, not the reflog file's: `git gc` rewrites every worktree's reflog file
  open-pr            its branch has an open pull request
  dirty              modified or untracked files, or files hidden by skip-worktree / assume-unchanged, except the two
                     kinds counted in `disposable` below
  operation          a merge, rebase, cherry-pick, revert or bisect is in progress
  nested-repo        another git repository or worktree inside it
  secret             an ignored .env or key file
  tmp, logs, other   ignored files that are neither caches nor build output
  unchecked          a check failed or timed out; never read as a pass

A worktree with no reason is SAFE. `disposable` counts changed files whose content is not lost with the tree:

  reworded           equal to the committed file once "owner" and "the Overtoad" are read as the same word. A bulk
                     rewording of 2026-11-20 to 2026-11-22 also edited the files of the worktrees under
                     juniper-ml/.claude/worktrees/, and turned symlinks into copies of their targets
  on-main            byte-identical to a file somewhere in origin/main's history

A tree with only disposable changes is SAFE-FORCE: git removes it only with --force. `commits` counts commits only this worktree's own HEAD reflog reaches (amended or
rebased-away versions): removal lets git expire them. It is reported and does not decide.

Usage: python3 util/ad-hoc/2026-12-30_landed_worktree_survey.py --out DIR [--repo NAME ...] [--idle-days 7]
Writes DIR/worktree-survey.json and DIR/worktree-survey.tsv. Exit 0 done, 1 when a repository was skipped.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import re
import subprocess  # nosec B404 -- fixed-argv git calls, never a shell
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import close_merged_branches as cmb  # noqa: E402

CACHE_DIRS = {"__pycache__", ".mypy_cache", ".ruff_cache", ".pytest_cache", ".hypothesis", ".benchmarks", ".ipynb_checkpoints", "node_modules", "htmlcov", "build", "dist", ".tox", ".venv", "venv"}
CACHE_FILE = re.compile(r"(\.py[co]|\.egg-info|\.DS_Store|\.coverage(\..*)?|coverage\.(xml|json))$")
SECRET = re.compile(r"^(\.env(\..+)?|.+\.env|id_(rsa|ed25519|ecdsa)|.+\.(key|p12|pfx|gpg|age))$")
NOT_SECRET = re.compile(r"\.(example|template|sample|enc)$")
OPERATIONS = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply", "BISECT_LOG")
TIMEOUT = 600
NAMES = re.compile(rb"(?:the )?(?:owner|overtoad)", re.IGNORECASE)
MAIN_BLOBS: dict[str, set[str]] = {}  # repository name -> every object id in origin/main's history
REWORDED: dict[str, bytes] = {}  # blob id -> digest of its content with NAMES folded


def git(cwd: str, *args: str, ok: tuple = (0,)) -> str:
    env = {key: value for key, value in os.environ.items() if key not in cmb.LOCATION_ENV} | {"LC_ALL": "C"}
    proc = subprocess.run(["git", "--no-optional-locks", "-c", "status.showUntrackedFiles=normal", "-c", "core.fsmonitor=false", "-C", cwd, *args], capture_output=True, env=env, timeout=TIMEOUT)  # nosec B603 B607
    if proc.returncode not in ok:
        raise RuntimeError(f"git {args[0]}: {os.fsdecode(proc.stderr).strip()[:200]}")
    return os.fsdecode(proc.stdout)


def places_in_use() -> tuple[dict[str, set[str]], int]:
    """Every path a process has as cwd or open, with its pids, and how many processes could not be read."""
    used: dict[str, set[str]] = collections.defaultdict(set)
    unreadable = 0
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            links = [f"/proc/{pid}/cwd", *(f"/proc/{pid}/fd/{fd}" for fd in os.listdir(f"/proc/{pid}/fd"))]
        except OSError:
            unreadable += 1
            continue
        for link in links:
            try:
                used[os.readlink(link)].add(pid)
            except OSError:
                continue
    return used, unreadable


def ignored_class(rel: str) -> str:
    parts = rel.rstrip("/").split("/")
    if SECRET.match(parts[-1]) and not NOT_SECRET.search(parts[-1]):
        return "secret"
    if parts[0] == "tmp":
        return "tmp"
    if CACHE_DIRS & set(parts) or any(CACHE_FILE.search(part) for part in parts):
        return "cache"
    return "logs" if "logs" in parts or parts[-1].endswith(".log") else "other"


def folded(data: bytes) -> bytes:
    return hashlib.sha256(NAMES.sub(b"@", data)).digest()


def disposable(tree: str, repo: str, changed: list[str]) -> dict[str, str]:
    """The changed files whose content is not lost with the worktree, each with its kind."""
    found, committed = {}, {}
    for line in git(tree, "ls-tree", "-r", "-z", "HEAD").split("\0"):
        if line:
            meta, name = line.split("\t", 1)
            committed[name] = (meta.split()[0], meta.split()[2])

    def blob(name: str) -> bytes:
        return subprocess.run(["git", "-C", tree, "cat-file", "blob", committed[name][1]], capture_output=True, check=True, timeout=TIMEOUT).stdout  # nosec B603 B607

    for entry in changed:
        code, name = entry[:2], entry[3:]
        path = os.path.join(tree, name)
        if code not in (" M", " T", "??") or os.path.islink(path) or not os.path.isfile(path):
            continue
        with open(path, "rb") as handle:
            data = handle.read()
        if hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest() in MAIN_BLOBS[repo]:
            found[entry] = "on-main"
            continue
        if code == " T" and committed[name][0] == "120000":
            name = os.path.normpath(os.path.join(os.path.dirname(name), os.fsdecode(blob(name))))
        if code == "??" or name not in committed:
            continue
        key = committed[name][1]
        if key not in REWORDED:
            REWORDED[key] = folded(blob(name))
        if folded(data) == REWORDED[key]:
            found[entry] = "reworded"
    return found


def examine(row: dict, used: dict[str, set[str]], idle_days: float) -> None:
    tree, reasons = row["worktree"], row["reasons"]
    pids = {pid for path, held in used.items() if path == tree or path.startswith(tree + "/") for pid in held}
    if pids:
        reasons["in-use"] = "pids " + ",".join(sorted(pids))
    try:
        admin = git(tree, "rev-parse", "--absolute-git-dir").strip()
        moves = Path(f"{admin}/logs/HEAD").read_bytes().splitlines() if os.path.exists(f"{admin}/logs/HEAD") else []
        newest, size, nested, errors = float(moves[-1].split(b"\t")[0].split()[-2]) if moves else 0.0, 0, [], []
        for root, dirs, files in os.walk(tree, onerror=errors.append):
            if root != tree and ".git" in dirs + files:
                nested.append(os.path.relpath(root, tree))
            for name in files:
                info = os.lstat(os.path.join(root, name))
                newest, size = max(newest, info.st_mtime), size + info.st_blocks * 512
        if errors:
            reasons["unchecked"] = f"could not read {errors[0].filename}"
        row.update(idle_days=round((time.time() - newest) / 86400, 1), mb=round(size / 1e6, 1))
        if row["idle_days"] < idle_days:
            reasons["recent"] = f"{row['idle_days']} days"
        if nested:
            reasons["nested-repo"] = ", ".join(nested[:3])
        busy = [name for name in OPERATIONS if os.path.exists(f"{admin}/{name}")]
        if busy:
            reasons["operation"] = ", ".join(busy)
        entries = [entry for entry in git(tree, "status", "--porcelain", "-z", "--no-renames", "--ignored=traditional", "-uall").split("\0") if entry]
        changed = [entry for entry in entries if not entry.startswith("!!")]
        hidden = [line[2:] for line in git(tree, "ls-files", "-v").splitlines() if line[0] in "Ssh"]
        lost_nothing = disposable(tree, row["repo"], changed) if changed else {}
        if lost_nothing:
            row["disposable"] = dict(collections.Counter(lost_nothing.values()))
        changed = [entry for entry in changed if entry not in lost_nothing]
        if changed or hidden:
            row["changed"] = (changed + hidden)[:200]
            reasons["dirty"] = f"{len(changed) + len(hidden)}: " + ", ".join((changed + hidden)[:4])
        kinds = collections.defaultdict(list)
        for entry in entries:
            if entry.startswith("!!"):
                kinds[ignored_class(entry[3:])].append(entry[3:])
        for kind in ("secret", "tmp", "logs", "other"):
            if kinds[kind]:
                total = sum(os.lstat(f"{tree}/{rel}").st_size for rel in kinds[kind] if os.path.lexists(f"{tree}/{rel}"))
                reasons[kind] = f"{len(kinds[kind])} files, {total} bytes: " + ", ".join(kinds[kind][:4])
                row.setdefault("ignored", {})[kind] = {"files": len(kinds[kind]), "bytes": total, "paths": kinds[kind][:200]}
        shas = {sha for sha in git(tree, "reflog", "show", "--format=%H", "HEAD").split() if sha}
        if shas:
            # --ignore-missing: a reflog can name commits already collected.
            row["commits"] = len(git(tree, "rev-list", "--ignore-missing", "--no-walk", *shas, "--not", "--branches", "--remotes", "--tags").split())
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        reasons["unchecked"] = str(error)[:200]


def verdict(row: dict) -> str:
    return "KEEP" if row["reasons"] else "SAFE-FORCE" if row.get("disposable") else "SAFE"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--repo", action="append", help="default: every active repository")
    parser.add_argument("--idle-days", type=float, default=7)
    parser.add_argument("--root", default=str(Path.home() / "Development/python/Juniper"))
    args = parser.parse_args()
    args.all_repos = not args.repo
    rows, skipped = [], 0
    for path in cmb.find_repos(args, parser):
        repo, report = cmb.Repo(path), cmb.Report(path.name)
        try:
            cmb.survey(repo, report, 0)
            slug = re.search(r"([^/:]+/[^/:]+?)(?:\.git)?/?$", repo.out("remote", "get-url", "origin")).group(1)
            still_open = {pr["headRefName"]: pr["number"] for pr in cmb.gh_json("pr", "list", "--repo", slug, "--state", "open", "--limit", "1000", "--json", "number,headRefName")}
        except cmb.RepoError as error:
            print(f"{path.name}: SKIPPED: {error}", flush=True)
            skipped += 1
            continue
        locked, tree = {}, ""
        for line in repo.out("worktree", "list", "--porcelain").splitlines():
            tree = line[9:] if line.startswith("worktree ") else tree
            if line.startswith("locked"):
                locked[tree] = line[7:] or "no reason given"
        MAIN_BLOBS[path.name] = {line.split()[0] for line in repo.out("rev-list", "--objects", "origin/main").splitlines()}
        held = [b for b in report.branches if b.proof and b.worktree and b.worktree != str(path)]
        for b in held:
            reasons = {}
            if b.worktree in locked:
                reasons["locked"] = locked[b.worktree]
            if b.name in still_open:
                reasons["open-pr"] = f"#{still_open[b.name]}"
            rows.append({"repo": path.name, "branch": b.name, "tip": b.tip, "proof": b.proof, "pr": b.pr, "worktree": b.worktree, "reasons": reasons})
        print(f"{path.name}: {len(held)} landed branches in worktrees", flush=True)
    used, unreadable = places_in_use()
    print(f"{len(rows)} worktrees to examine; {unreadable} processes of other users could not be read", flush=True)
    with ThreadPoolExecutor(8) as pool:
        for done, _ in enumerate(pool.map(lambda row: examine(row, used, args.idle_days), rows), 1):
            if done % 50 == 0:
                print(f"  {done} examined", flush=True)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "worktree-survey.json").write_text(json.dumps(rows, indent=1))
    with open(args.out / "worktree-survey.tsv", "w", encoding="utf-8") as tsv:
        tsv.write("verdict\trepo\tbranch\tidle_days\tmb\tcommits\tdisposable\treasons\tworktree\n")
        for row in sorted(rows, key=lambda r: (bool(r["reasons"]), r["repo"], r["branch"])):
            why = "; ".join(f"{key} ({value})" for key, value in row["reasons"].items())
            tsv.write("\t".join(str(v) for v in (verdict(row), row["repo"], row["branch"], row.get("idle_days"), row.get("mb"), row.get("commits", 0), row.get("disposable", ""), why, row["worktree"])).replace("\n", " ") + "\n")
    for name in ("SAFE", "SAFE-FORCE", "KEEP"):
        chosen = [row for row in rows if verdict(row) == name]
        print(f"{name} {len(chosen)} of {len(rows)}, {sum(row.get('mb', 0) for row in chosen) / 1000:.1f} GB")
    print("reasons:", dict(collections.Counter(key for row in rows for key in row["reasons"])))
    return 1 if skipped else 0


if __name__ == "__main__":
    sys.exit(main())
