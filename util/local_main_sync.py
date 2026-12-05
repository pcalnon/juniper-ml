#!/usr/bin/env python3
"""Keep a checkout's local ``main`` a mirror of ``origin/main``: report it, repair it, guard it.

Project: juniper-ml
Sub-Project: developer tooling (git)
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: permanent utility
Related: util/git_hooks/prepare-commit-msg and util/git_hooks/pre-rebase (the hooks ``guard`` installs);
         tests/test_local_main_sync.py; notes/JUNIPER_2026-11-29_JUNIPER-ML_LOCAL-MAIN-DIVERGENCE-ROOT-CAUSE.md
         (the incident this answers, and its root causes); docs/REFERENCE.md § Utility Script Reference

Why this exists
---------------
main is pull-request-only on GitHub (its ruleset: "Changes must be made through a pull request"), so the only
thing local main can usefully be is a copy of origin/main: a commit made on it can never be pushed. On 2026-11-29
juniper-ml's local main held two such commits and ``git push`` was refused with GH013. Both would have deleted
work that pull requests had landed since: one was a revert whose original had reached main as #2701, the other
deleted the handoff that #2705 added. ``pull.rebase=true`` had replayed them onto every new origin/main without a
word, and the rebase had dropped the reverted commit as already upstream while keeping its revert.

Subcommands
-----------
``status`` (the default) is read-only. It fetches origin's main (``--no-fetch`` skips that) and says whether local
main is level with origin/main, behind it (a fast-forward levels it) or holding commits of its own. It lists each
local-only commit, shows what pushing local main would do to origin/main's files, naming the upstream commit that
last changed each one, and reports whether the guard is installed.

``repair`` levels local main with origin/main. When main holds local-only commits it first keeps them on a new
branch, ``backup/main-<UTC time>``, then runs ``git reset --keep origin/main`` in the checkout that has main
checked out (``git update-ref`` when none has). ``--keep`` leaves untracked files and edits to files the reset does
not touch alone, and refuses, changing nothing, when an edited or untracked file is in its way, or when a merge,
cherry-pick, revert, bisect or rebase is in progress there. A rebase of main detaches that checkout; it still
counts, so the ref is not moved underneath the rebase. That remains true when the worktree directory has been
removed (its ``head-name`` is still under the common git dir) and when ``GIT_DIR`` is set in the environment
(that variable names one git dir and would otherwise hide the rebase). It also remains true when ``git worktree
list`` drops the worktree because its ``gitdir`` file is missing, empty, or unreadable: ``head-name`` is still
read from ``worktrees/<id>/``, and so is a ``HEAD`` of ``ref: refs/heads/main``. That checkout is still on main
(a merge or cherry-pick leaves it there too). ``update-ref`` would move the branch under it, and the next commit
would record the old index against ``origin/main``, deleting files upstream had added. A worktree that is
still listed with main checked out, but whose directory is gone, is refused for the same reason: ``mv`` (rather
than ``git worktree move``) leaves a live checkout at the new path, and ``update-ref`` would stage that revert
there. ``git worktree prune`` deletes the admin directory, so that moved checkout stops being a repository.
Run ``git worktree repair`` in the moved directory, or move it back, then re-run. An ahead main is then leveled
with ``reset --keep``; an only-behind main fast-forwards with ``merge --ff-only``. A directory that was deleted
is leveled with ``update-ref`` only after ``git worktree prune``. A directory at the registered path that is
not a worktree of this repository is refused too. It may have no ``.git`` entry, so ``reset`` or ``merge``
walks up into the enclosing checkout, or it may be a different clone whose ``.git`` is its own. Either way
the command moves that checkout's current branch, and those commits are not the local ``main`` commits the
backup branch keeps.
When main is only behind, it fast-forwards and makes no backup. Without ``--apply`` it prints the plan and
changes nothing.

``guard`` installs the two hooks in ``util/git_hooks/`` into the repository's hooks directory (``core.hooksPath``
when that is set) and sets ``branch.main.rebase=false`` and ``branch.main.mergeoptions=--ff-only``, so that ``git
pull`` on main only ever fast-forwards; an explicit ``git pull --rebase`` still meets the pre-rebase hook. It
refuses, changing nothing, when a hook it would write exists and is not its own, or when either setting already
holds another value. ``--remove`` takes out only what it installed. Without ``--apply`` it prints the plan. A hook
runs code inside every later git command of whoever installed it, so ``guard --apply`` is the repository owner's to
run, never an agent's.

Exit codes: 0 level, or the action succeeded (or, without ``--apply``, would proceed); 1 local main holds
local-only commits (``status``), or the action was refused; 2 a usage or git error.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path

LOCAL_REF = "refs/heads/main"
REMOTE = "origin"
REMOTE_REF = "refs/remotes/origin/main"
FETCH_REFSPEC = "+refs/heads/main:refs/remotes/origin/main"
HOOK_SOURCE_DIR = Path(__file__).resolve().parent / "git_hooks"
HOOK_NAMES = ("prepare-commit-msg", "pre-rebase")
MARKER = b"juniper-local-main-guard"
GUARD_CONFIG = (("branch.main.rebase", "false"), ("branch.main.mergeoptions", "--ff-only"))
IN_PROGRESS = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply", "BISECT_LOG")
# An inherited GIT_DIR names one worktree. Left set, a rev-parse in another worktree reads that git dir
# and a rebase of main running there is invisible, so repair moves the ref underneath it.
LOCATION_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR")
LIST_LIMIT = 40
TOOL = "python3 util/local_main_sync.py"

EPILOG = f"""\
examples:
  {TOOL}                    where local main stands (fetches origin's main first)
  {TOOL} repair             the plan to level local main with origin/main
  {TOOL} repair --apply     keep any local-only commits on a backup branch, then level main
  {TOOL} guard              the plan to install the hooks and the fast-forward-only pull setting
  {TOOL} guard --apply      install them (the repository owner's step, never an agent's)

exit codes: 0 level / done; 1 local-only commits (status) or refused; 2 usage or git error.
"""


class GitError(Exception):
    """A git command failed. The message carries the command and git's own words."""


class Git:
    """Runs git in one directory, inheriting the caller's environment (its signing, hooks and remotes)."""

    def __init__(self, cwd: Path) -> None:
        self.cwd = cwd

    def run(self, *args: str, cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
        proc = subprocess.run(["git", *args], cwd=cwd or self.cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if check and proc.returncode != 0:
            words = (proc.stderr or proc.stdout).strip()
            raise GitError(f"`git {' '.join(args)}` failed (exit {proc.returncode}): {words}")
        return proc

    def out(self, *args: str, cwd: Path | None = None) -> str:
        return self.run(*args, cwd=cwd).stdout.strip()

    def sha(self, ref: str) -> str | None:
        proc = self.run("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}", check=False)
        return proc.stdout.strip() or None

    def config(self, key: str) -> str | None:
        proc = self.run("config", "--get", key, check=False)
        return proc.stdout.strip() if proc.returncode == 0 else None


@dataclass
class Commit:
    short: str
    subject: str
    mark: str  # '+' a change origin/main lacks, '=' an equal change is on origin/main, 'M' a merge


@dataclass
class FileEffect:
    action: str  # what pushing local main would do to this path on origin/main: add, delete, modify
    path: str
    added: str  # numstat counts, '-' for a binary file
    deleted: str
    last_upstream: str | None  # "<short> <subject>" of origin/main's latest commit touching the path


@dataclass
class Snapshot:
    local: str | None
    remote: str | None
    checkout: Path | None
    fetched: bool
    ahead: int = 0
    behind: int = 0
    commits: list[Commit] = field(default_factory=list)
    effects: list[FileEffect] = field(default_factory=list)
    merged: bool = True  # effects come from a merge of the two (False: a plain comparison of their trees)


def _worktree_blocks(text: str) -> list[tuple[Path, str | None]]:
    """``(path, branch)`` per worktree. ``branch`` is None when that worktree is detached."""
    blocks: list[tuple[Path, str | None]] = []
    path: Path | None = None
    branch: str | None = None
    seen = False

    def flush() -> None:
        nonlocal path, branch, seen
        if seen and path is not None:
            blocks.append((path, branch))
        path, branch, seen = None, None, False

    for line in text.splitlines():
        if line == "":
            flush()
            continue
        if line.startswith("worktree "):
            if seen:
                flush()
            path = Path(line[len("worktree ") :])
            seen = True
        elif line.startswith("branch "):
            branch = line[len("branch ") :]
    flush()
    return blocks


def _git_stdout(cwd: Path, *args: str) -> str | None:
    """Stdout of git in ``cwd``, or None when that directory cannot be used.

    Repository-location variables are removed for this one command. ``subprocess`` raises
    ``FileNotFoundError`` when ``cwd`` does not exist, which is how a removed worktree stays listed
    until ``git worktree prune``.
    """
    if not cwd.is_dir():
        return None
    env = os.environ.copy()
    for key in LOCATION_ENV:
        env.pop(key, None)
    try:
        proc = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout.strip()


def _admin_gitdir(git: Git, checkout: Path) -> Path | None:
    """The per-worktree git dir recorded for ``checkout``, found without entering it.

    ``<common>/worktrees/<id>/gitdir`` holds ``<checkout>/.git``. A rebase's ``head-name`` lives in that
    directory after the worktree directory itself is gone.
    """
    common = _git_stdout(git.cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if not common:
        return None
    registry = Path(common) / "worktrees"
    if not registry.is_dir():
        return None
    wanted = os.path.normpath(str(checkout / ".git"))
    try:
        children = list(registry.iterdir())
    except OSError:
        return None
    for child in children:
        try:
            recorded = os.path.normpath((child / "gitdir").read_text(encoding="utf-8").strip())
        except (OSError, UnicodeDecodeError):
            continue
        if recorded == wanted:
            return child
    return None


def _checkout_gitdir(git: Git, checkout: Path) -> Path | None:
    """The git dir that holds ``checkout``'s rebase state, or None when it cannot be found."""
    text = _git_stdout(checkout, "rev-parse", "--absolute-git-dir")
    if text:
        return Path(text)
    return _admin_gitdir(git, checkout)


def _rebase_head_name(git: Git, checkout: Path) -> str | None:
    """The branch a rebase in ``checkout`` is replaying, or None when no rebase is in progress.

    Both backends record it in ``head-name`` (``refs/heads/main``). A rebase detaches HEAD, so the
    worktree list no longer carries ``branch refs/heads/main``. The worktree directory may already
    have been removed; the file is read from the per-worktree git dir either way.
    """
    gitdir = _checkout_gitdir(git, checkout)
    if gitdir is None:
        return None
    for name in ("rebase-merge", "rebase-apply"):
        try:
            text = (gitdir / name / "head-name").read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        stripped = text.strip()
        if stripped:
            return stripped
    return None


def _gitdir_record_hidden(child: Path) -> bool:
    """True when ``git worktree list`` drops this linked worktree.

    Git omits a worktree whose ``gitdir`` file is missing, empty, or unreadable. A readable file stays
    listed even when the path it names is already gone, and that case is handled with the worktree list.
    """
    try:
        recorded = (child / "gitdir").read_bytes()
    except OSError:
        return True
    return not recorded.strip()


def _worktree_registry_hold(git: Git) -> str | None:
    """A refusal reason when a linked worktree holds main outside ``git worktree list``.

    Git omits a worktree whose ``gitdir`` file is missing, empty, or unreadable. The admin directory
    remains under ``<common>/worktrees/<id>/``. ``main_checkout`` then reports main checked out nowhere,
    and ``repair`` would ``update-ref`` it. Two holds live in that directory: a rebase whose ``head-name``
    is main (``git rebase --continue`` then cannot lock the ref), and a ``HEAD`` of ``ref: refs/heads/main``
    (the checkout is still on the branch, so the old index becomes a staged revert of upstream and the
    next commit records it). None means no such hold was found.
    """
    common = _git_stdout(git.cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if not common:
        return None
    registry = Path(common) / "worktrees"
    if not registry.is_dir():
        return None
    try:
        children = list(registry.iterdir())
    except OSError:
        return "the worktree registry could not be read, so an in-progress rebase of main could not be ruled out. Nothing was changed."
    for child in children:
        if not child.is_dir():
            continue
        for name in ("rebase-merge", "rebase-apply"):
            marker = child / name
            if not marker.is_dir():
                continue
            try:
                text = (marker / "head-name").read_text(encoding="utf-8").strip()
            except FileNotFoundError:
                continue
            except (OSError, UnicodeDecodeError):
                return f"{child} has {name} but its head-name could not be read, so an in-progress rebase of main could not be ruled out. Nothing was changed."
            if text == LOCAL_REF:
                return f"{child} has an operation in progress ({name}) on main. Finish or abort it, then re-run. Nothing was changed."
        if not _gitdir_record_hidden(child):
            continue
        try:
            head = (child / "HEAD").read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            continue
        except (OSError, UnicodeDecodeError):
            return f"{child} is missing from the worktree list and its HEAD could not be read, so a checkout of main could not be ruled out. Nothing was changed."
        if head == f"ref: {LOCAL_REF}":
            return f"{child} has main checked out, but its gitdir file is missing, empty, or unreadable, so git worktree list omitted it. Nothing was changed."
    return None


def main_checkout(git: Git) -> Path | None:
    """The worktree that has main checked out, if any (git lets only one).

    A rebase of main detaches that worktree. Its ``head-name`` still names main, and that worktree is
    the checkout: otherwise ``repair`` would report main checked out nowhere and move the ref with
    ``update-ref`` while the rebase was still running. A removed worktree directory and an inherited
    ``GIT_DIR`` do not change that.
    """
    blocks = _worktree_blocks(git.out("worktree", "list", "--porcelain"))
    for path, branch in blocks:
        if branch == LOCAL_REF:
            return path
    for path, branch in blocks:
        if branch is None and _rebase_head_name(git, path) == LOCAL_REF:
            return path
    return None


def take_snapshot(git: Git, fetch: bool) -> Snapshot:
    if fetch:
        git.run("fetch", "--quiet", REMOTE, FETCH_REFSPEC)
    snap = Snapshot(local=git.sha(LOCAL_REF), remote=git.sha(REMOTE_REF), checkout=main_checkout(git), fetched=fetch)
    if snap.local is None or snap.remote is None:
        return snap
    span = f"{REMOTE_REF}..{LOCAL_REF}"
    snap.ahead = int(git.out("rev-list", "--count", span))
    snap.behind = int(git.out("rev-list", "--count", f"{LOCAL_REF}..{REMOTE_REF}"))
    if snap.ahead == 0:
        return snap
    equal = {line[2:].strip() for line in git.out("cherry", REMOTE_REF, LOCAL_REF).splitlines() if line.startswith("- ")}
    merges = set(git.out("rev-list", "--merges", span).split())
    newest_first = git.out("log", f"--max-count={LIST_LIMIT}", "--format=%H%x1f%h%x1f%s", span).splitlines()
    for line in reversed(newest_first):
        full, short, subject = line.split("\x1f", 2)
        snap.commits.append(Commit(short=short, subject=subject, mark="M" if full in merges else "=" if full in equal else "+"))
    snap.effects, snap.merged = landing_effects(git)
    return snap


def landing_effects(git: Git) -> tuple[list[FileEffect], bool]:
    """What landing local main on origin/main would do to its files, path by path (renames as delete plus add).

    It diffs origin/main against the merge of the two, from ``git merge-tree --write-tree`` (git 2.38 or later), which
    touches no worktree and no ref. A change only origin/main has is on both sides of that merge, so it drops out, and
    so does a local change that a pull request already landed: what is left is the local commits' own net effect.
    Comparing the two trees instead would blame the local commits for every upstream commit local main lacks. With no
    merge base in this clone, or an older git, it falls back to comparing the trees; the bool says which it did.
    """
    proc = git.run("merge-tree", "--write-tree", "--name-only", "--no-messages", REMOTE_REF, LOCAL_REF, check=False)
    lines = proc.stdout.splitlines()
    merged = proc.returncode in (0, 1) and bool(lines)
    target = lines[0].strip() if merged else LOCAL_REF
    conflicted = {line for line in lines[1:] if line.strip()} if merged and proc.returncode == 1 else set()
    tokens = git.out("diff", "-z", "--no-renames", "--name-status", REMOTE_REF, target).split("\0")
    statuses = {tokens[i + 1]: tokens[i] for i in range(0, len(tokens) - 1, 2) if tokens[i]}
    counts: dict[str, tuple[str, str]] = {}
    for entry in git.out("diff", "-z", "--no-renames", "--numstat", REMOTE_REF, target).split("\0"):
        parts = entry.split("\t", 2)
        if len(parts) == 3:
            counts[parts[2]] = (parts[0], parts[1])
    effects = []
    for path in sorted(set(statuses) | conflicted):
        action = "conflict" if path in conflicted else {"A": "add", "D": "delete"}.get(statuses[path][:1], "modify")
        last = None
        if action != "add":
            last = git.out("log", "-1", "--format=%h %s", REMOTE_REF, "--", path) or None
        added, deleted = counts.get(path, ("?", "?"))
        effects.append(FileEffect(action=action, path=path, added=added, deleted=deleted, last_upstream=last))
    return effects, merged


# --- the guard ---------------------------------------------------------------------------------------------------


def hooks_dir(git: Git) -> Path:
    """Where git looks for this repository's hooks: core.hooksPath when set, else the common dir's hooks/."""
    return Path(git.out("rev-parse", "--path-format=absolute", "--git-path", "hooks"))


def hook_state(name: str, directory: Path) -> str:
    """current | missing | stale (ours: older text, or not executable) | foreign (anything else, a symlink too)."""
    target = directory / name
    if target.is_symlink():
        return "foreign"
    if not target.exists():
        return "missing"
    try:
        content = target.read_bytes()
    except OSError:
        return "foreign"
    if content == (HOOK_SOURCE_DIR / name).read_bytes():
        return "current" if os.access(target, os.X_OK) else "stale"
    return "stale" if MARKER in content else "foreign"


def config_state(git: Git, key: str, wanted: str) -> str:
    """ok | unset | the other value a setting holds."""
    value = git.config(key)
    if value is None:
        return "unset"
    return "ok" if value == wanted else value


def guard_summary(git: Git) -> tuple[bool, str]:
    """(installed, a one-line description) for status."""
    directory = hooks_dir(git)
    problems = [f"hook {name} {state}" for name in HOOK_NAMES if (state := hook_state(name, directory)) != "current"]
    for key, wanted in GUARD_CONFIG:
        state = config_state(git, key, wanted)
        if state != "ok":
            problems.append(f"{key} {state}" if state == "unset" else f"{key}={state}")
    if not problems:
        return True, f"installed (hooks in {directory}; {', '.join(f'{k}={v}' for k, v in GUARD_CONFIG)})"
    return False, "not installed: " + "; ".join(problems)


# --- subcommands -------------------------------------------------------------------------------------------------


def describe_refs(snap: Snapshot) -> list[str]:
    where = f"checked out in {snap.checkout}" if snap.checkout else "not checked out in any worktree"
    fetched = "fetched just now" if snap.fetched else "not fetched: --no-fetch"
    return [f"local main:   {(snap.local or 'missing')[:12]}  ({where})", f"origin/main:  {(snap.remote or 'missing')[:12]}  ({fetched})"]


def cmd_status(git: Git, args: argparse.Namespace) -> int:
    snap = take_snapshot(git, fetch=not args.no_fetch)
    lines = describe_refs(snap)
    if snap.remote is None:
        print("\n".join(lines))
        print(f"ERROR: {REMOTE_REF} does not exist; fetch {REMOTE} first.", file=sys.stderr)
        return 2
    if snap.local is None:
        lines.append("There is no local main. `git switch main` makes one that tracks origin/main.")
    elif snap.ahead == 0 and snap.behind == 0:
        lines.append("LEVEL: local main is origin/main.")
    elif snap.ahead == 0:
        lines.append(f"BEHIND: local main lacks {snap.behind} commit(s) of origin/main and holds none of its own; a fast-forward levels it (`git pull --ff-only`, or `{TOOL} repair --apply`).")
    else:
        lines += diverged_report(snap)
    installed, words = guard_summary(git)
    lines.append(f"Guard: {words}")
    if not installed:
        lines.append(f"  `{TOOL} guard` shows the plan; `guard --apply` installs it.")
    print("\n".join(lines))
    return 1 if snap.ahead else 0


def diverged_report(snap: Snapshot) -> list[str]:
    behind = f", and lacks {snap.behind} of origin/main's" if snap.behind else ""
    lines = [
        f"DIVERGED: local main holds {snap.ahead} commit(s) that origin/main lacks{behind}.",
        "  main is pull-request-only on GitHub, so these can never be pushed (`git push` fails with GH013).",
        "Local-only commits, oldest first ('+' a change origin/main lacks, '=' an equal change is already on origin/main, 'M' a merge):",
    ]
    if snap.ahead > len(snap.commits):
        lines.append(f"  ... {snap.ahead - len(snap.commits)} older commit(s) not shown")
    lines += [f"  {c.mark} {c.short} {c.subject}" for c in snap.commits]
    if not snap.merged:
        lines.append("  (No merge base with origin/main in this clone, so what follows compares the two trees: changes only origin/main has show up too.)")
    if not snap.effects:
        lines.append("Landing them would change no file on origin/main: they net to nothing, or pull requests already landed them. Repairing loses nothing.")
    else:
        lines.append("Landing them on origin/main (merging local main into it as it stands) would do this to its files:")
        for e in snap.effects:
            size = {"delete": f"{e.deleted} line(s)", "conflict": "both sides changed it"}.get(e.action, f"+{e.added} -{e.deleted}")
            line = f"  {e.action:<8} {e.path}  ({size})"
            if e.last_upstream:
                line += f"\n           last changed on origin/main by {e.last_upstream}"
            lines.append(line)
        upstream = sum(1 for e in snap.effects if e.action != "add")
        if upstream:
            lines.append(f"  {upstream} of these file(s) hold work already on origin/main: landing the local commits would undo or overwrite it.")
        else:
            lines.append("  These files exist only on local main. After the repair, land any you want through a pull request; the backup branch keeps them.")
    lines.append(f"Repair: `{TOOL} repair` shows the plan; `repair --apply` keeps the commits on a backup branch, then levels main.")
    return lines


def _checkout_is_this_repository(git: Git, checkout: Path) -> bool:
    """True when ``checkout`` is a worktree of this repository and git will not walk up out of it.

    The worktree list keeps a path after that directory is removed. Creating the path again, either as an
    empty directory or as a different clone, leaves the list saying ``branch refs/heads/main``. ``reset``
    and ``merge`` then run in whatever repository git finds there. The backup this repair creates keeps
    only this repository's local main.
    """
    marker = checkout / ".git"
    if not (marker.is_symlink() or marker.is_file() or marker.is_dir()):
        return False
    top = _git_stdout(checkout, "rev-parse", "--path-format=absolute", "--show-toplevel")
    common = _git_stdout(checkout, "rev-parse", "--path-format=absolute", "--git-common-dir")
    ours = _git_stdout(git.cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if not top or not common or not ours:
        return False
    try:
        return os.path.samefile(top, checkout) and os.path.samefile(common, ours)
    except OSError:
        return False


def operations_in_progress(git: Git, checkout: Path) -> list[str] | None:
    """Markers in ``checkout``'s git dir, or None when that git dir cannot be read.

    None is not "nothing in progress": the caller must not move ``main`` without having looked.
    """
    gitdir = _checkout_gitdir(git, checkout)
    if gitdir is None:
        return None
    return [name for name in IN_PROGRESS if (gitdir / name).exists()]


def backup_branch(git: Git, now: dt.datetime) -> str:
    base = f"backup/main-{now:%Y%m%dT%H%M%SZ}"
    name, n = base, 1
    while git.sha(f"refs/heads/{name}") is not None:
        name, n = f"{base}-{n}", n + 1
    return name


def cmd_repair(git: Git, args: argparse.Namespace) -> int:
    snap = take_snapshot(git, fetch=not args.no_fetch)
    print("\n".join(describe_refs(snap)))
    if snap.remote is None:
        print(f"ERROR: {REMOTE_REF} does not exist; fetch {REMOTE} first.", file=sys.stderr)
        return 2
    if snap.local is None:
        print("There is no local main, so there is nothing to repair. `git switch main` makes one that tracks origin/main.")
        return 0
    if snap.ahead == 0 and snap.behind == 0:
        print("LEVEL: local main is origin/main. Nothing to do.")
        return 0
    checkout = snap.checkout
    if checkout is not None:
        busy = operations_in_progress(git, checkout)
        if busy is None:
            print(f"REFUSED: {checkout} is registered as a worktree but its git dir could not be read, so an in-progress rebase of main could not be ruled out. Nothing was changed.")
            return 1
        if busy:
            print(f"REFUSED: {checkout} has an operation in progress ({', '.join(busy)}). Finish or abort it, then re-run. Nothing was changed.")
            return 1
        if not checkout.is_dir():
            # Still listed (`branch refs/heads/main`, often `prunable`) after the directory was removed or
            # moved. reset --keep cannot run at the registered path. update-ref is not safe either: `mv`
            # leaves a live checkout whose HEAD is still main, and moving the ref makes its index a staged
            # revert of upstream. prune deletes that admin directory, so the moved checkout stops being a
            # repository. A deleted directory is leveled only after the user prunes it.
            print(
                f"REFUSED: {checkout} is registered with main checked out, but that directory is gone. "
                "A moved worktree still has the branch, and moving the ref would leave its index as a staged revert of upstream. "
                "If you moved it, run `git worktree repair` in the moved directory (or move it back), then re-run. "
                "Do not prune a moved worktree: `git worktree prune` deletes its admin directory and it stops being a repository. "
                "If you deleted it, `git worktree prune` drops the registration, then re-run. Nothing was changed."
            )
            return 1
        if not _checkout_is_this_repository(git, checkout):
            # The path is a directory again, but it is not this worktree. An empty directory makes git walk
            # up into the enclosing checkout. A different clone at the same path has its own .git, so
            # show-toplevel matches the path and reset --keep moves that clone's current branch. The
            # commits it drops are not on the backup created below, and this repository's main stays put.
            print(
                f"REFUSED: {checkout} is registered with main checked out, but that directory is not a worktree of this repository. "
                "It has no .git entry, or its git dir belongs to a different clone, so git reset or git merge there would move that checkout's current branch. "
                "Those commits are not kept on the backup. "
                "If you moved this worktree, run `git worktree repair` in the moved directory (or move it back), then re-run. "
                "Do not prune a moved worktree: `git worktree prune` deletes its admin directory and it stops being a repository. "
                "Nothing was changed."
            )
            return 1
    # A linked worktree can be absent from the worktree list (its gitdir file is missing, empty, or
    # unreadable) while it is still rebasing main, or still has main checked out. The per-checkout check
    # above never sees it, and update-ref would move the branch underneath it.
    hold = _worktree_registry_hold(git)
    if hold is not None:
        print(f"REFUSED: {hold}")
        return 1
    backup = backup_branch(git, dt.datetime.now(dt.UTC)) if snap.ahead else None
    plan = []
    if backup:
        plan.append(f"git branch {backup} {snap.local[:12]}    # keeps the {snap.ahead} local-only commit(s)")
    if checkout is None:
        plan.append(f"git update-ref {LOCAL_REF} {snap.remote[:12]}    # main is not checked out anywhere")
    elif snap.ahead:
        plan.append(f"git -C {checkout} reset --keep origin/main")
    else:
        plan.append(f"git -C {checkout} merge --ff-only origin/main")
    print("Plan:")
    print("\n".join(f"  {step}" for step in plan))
    if not args.apply:
        print("Dry run: nothing was changed. Re-run with --apply to do it.")
        return 0
    try:
        if backup:
            git.run("branch", backup, snap.local)
    except GitError as exc:
        print(f"ERROR: could not create the backup branch, so nothing else was tried: {exc}", file=sys.stderr)
        return 2
    try:
        if checkout is None:
            git.run("update-ref", "-m", "local_main_sync repair", LOCAL_REF, snap.remote, snap.local)
        elif snap.ahead:
            git.run("reset", "--keep", REMOTE_REF, cwd=checkout)
        else:
            git.run("merge", "--ff-only", "--quiet", REMOTE_REF, cwd=checkout)
    except GitError as exc:
        if backup:
            git.run("update-ref", "-d", f"refs/heads/{backup}", snap.local, check=False)
        print(f"REFUSED by git: {exc}")
        print("Nothing was changed. Commit, stash or move the files git names (an edit to a file the reset must change, or an untracked file in its way), then re-run.")
        return 1
    if git.sha(LOCAL_REF) != snap.remote:
        print(f"ERROR: local main is {git.sha(LOCAL_REF)}, not origin/main's {snap.remote}, after the repair.", file=sys.stderr)
        return 2
    print(f"LEVEL: local main is origin/main ({snap.remote[:12]}).")
    if backup:
        print(f"The {snap.ahead} local-only commit(s) are kept on {backup}.")
        if snap.effects:
            print(f"  Before landing any of them, `git diff origin/main {backup}` shows what they change; take what you want onto a topic branch from origin/main and open a pull request.")
        else:
            print("  Their net change to origin/main's files was empty, so nothing was lost.")
        print(f"  Put them back on main:  git reset --keep {backup}    (in the main checkout)")
        print(f"  Delete the backup once nothing needs it:  git branch -D {backup}")
    return 0


def install_hook(directory: Path, name: str) -> None:
    """Write util/git_hooks/<name> into the hooks directory, executable, replacing any older copy in one rename."""
    directory.mkdir(parents=True, exist_ok=True)
    staging = directory / f".{name}.local_main_sync.{os.getpid()}"
    staging.write_bytes((HOOK_SOURCE_DIR / name).read_bytes())
    staging.chmod(0o755)
    os.replace(staging, directory / name)


def cmd_guard(git: Git, args: argparse.Namespace) -> int:
    """One list of actions is both the plan printed and the work done, so the two cannot disagree."""
    directory = hooks_dir(git)
    if directory.exists() and not directory.is_dir():
        print(f"REFUSED: the hooks path {directory} is not a directory. Nothing was changed.")
        return 1
    hooks = {name: hook_state(name, directory) for name in HOOK_NAMES} if directory.is_dir() else dict.fromkeys(HOOK_NAMES, "missing")
    config = {key: (wanted, config_state(git, key, wanted)) for key, wanted in GUARD_CONFIG}
    actions: list[tuple[str, Callable[[], object]]] = []
    notes: list[str] = []
    if args.remove:
        for name, state in hooks.items():
            if state in ("current", "stale"):
                actions.append((f"remove hook {directory / name}", partial((directory / name).unlink)))
            elif state == "foreign":
                notes.append(f"hook {directory / name} is not one this tool installed; left alone")
        for key, (wanted, state) in config.items():
            if state == "ok":
                actions.append((f"git config --unset {key}    # was {wanted}", partial(git.run, "config", "--local", "--unset", key)))
            elif state != "unset":
                notes.append(f"{key} is {state!r}, not {wanted!r}; left alone")
        print(f"Guard removal in {directory}:")
        print("\n".join([f"  {what}" for what, _ in actions] + [f"  note: {n}" for n in notes]) or "  nothing of this tool's is installed")
    else:
        for name, state in hooks.items():
            if state == "foreign":
                notes.append(f"{directory / name} already exists and is not one this tool installed: merge util/git_hooks/{name} into it by hand, or move it aside")
            elif state != "current":
                actions.append((f"{'install' if state == 'missing' else 'update'} hook {directory / name}    (from util/git_hooks/{name})", partial(install_hook, directory, name)))
        for key, (wanted, state) in config.items():
            if state == "unset":
                actions.append((f"git config {key} {wanted}", partial(git.run, "config", "--local", key, wanted)))
            elif state != "ok":
                notes.append(f"{key} is already {state!r}, not {wanted!r}: change it by hand if you mean to")
        if notes:
            print("REFUSED: nothing was changed.")
            print("\n".join(f"  {n}" for n in notes))
            return 1
        if not actions:
            print(f"Guard already installed in {directory}.")
            return 0
        print(f"Guard plan for {directory}:")
        print("\n".join(f"  {what}" for what, _ in actions))
    if not actions:
        return 0
    if not args.apply:
        print("Dry run: nothing was changed. Re-run with --apply to do it.")
        return 0
    for _what, act in actions:
        act()
    if args.remove:
        print("Guard removed.")
        return 0
    installed, words = guard_summary(git)
    print(f"Guard {words}")
    return 0 if installed else 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="local_main_sync.py", description="Keep local main a mirror of origin/main: report it (status), level it (repair), guard it (guard).", epilog=EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="any directory of the repository (default: the current one)")
    parser.add_argument("--no-fetch", action="store_true", help="use origin/main as it stands; do not fetch origin's main first")
    sub = parser.add_subparsers(dest="command", metavar="{status,repair,guard}")
    status = sub.add_parser("status", help="where local main stands against origin/main (read-only; the default)")
    repair = sub.add_parser("repair", help="level local main with origin/main, keeping local-only commits on a backup branch")
    repair.add_argument("--apply", action="store_true", help="do it (without this, print the plan)")
    guard = sub.add_parser("guard", help="install (or --remove) the hooks and the fast-forward-only pull setting")
    guard.add_argument("--apply", action="store_true", help="do it (without this, print the plan)")
    guard.add_argument("--remove", action="store_true", help="take out what this tool installed")
    for child in (status, repair):
        child.add_argument("--no-fetch", action="store_true", default=argparse.SUPPRESS, help="use origin/main as it stands; do not fetch first")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    command = args.command or "status"
    git = Git(args.repo)
    try:
        git.out("rev-parse", "--git-dir")
        if command == "repair":
            return cmd_repair(git, args)
        if command == "guard":
            return cmd_guard(git, args)
        return cmd_status(git, args)
    except (GitError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
