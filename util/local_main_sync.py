#!/usr/bin/env python3
"""Keep a checkout's local ``main`` a mirror of ``origin/main``: report it, repair it, guard it.

Project: juniper-ml
Sub-Project: developer tooling (git)
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: permanent utility
Related: util/git_hooks/prepare-commit-msg and util/git_hooks/pre-rebase (the hooks ``guard`` installs);
         tests/test_local_main_sync.py and the other tests/test_local_main_*.py suites;
         notes/JUNIPER_2026-11-29_JUNIPER-ML_LOCAL-MAIN-DIVERGENCE-ROOT-CAUSE.md (the incident this answers, and
         its root causes); docs/REFERENCE.md § Utility Script Reference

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
main is level with origin/main, behind it (a fast-forward levels it) or holding commits of its own. Its first line
says where main is checked out, from the same registry scan ``repair`` uses (below); it never runs git in a
registered directory that is not there. The DIVERGED line counts every local-only commit. The list shows at most
``LIST_LIMIT`` (40): ``git log --max-count`` returns the newest, and the tool reverses that window so the subjects
read oldest first. One past the cap prints ``... N older commit(s) not shown`` above the list and omits the oldest
subjects. At exactly 40 every subject is listed and that line is absent. What landing the local commits would do
to origin/main's files is the net of every local-only commit, so a subject the list hides still counts in it, and
it names the upstream commit that last changed each file. It also reports whether the guard is installed.

``repair`` levels local main with origin/main. When main holds local-only commits it first keeps them on a new
branch, ``backup/main-<UTC time>``, then runs ``git reset --keep origin/main`` in the checkout that has main
checked out (``git update-ref`` when none has). ``--keep`` leaves untracked files and edits to files the reset does
not touch alone, and refuses, changing nothing, when an edited or untracked file is in its way. When main is only
behind, it fast-forwards and makes no backup. Without ``--apply`` it prints the plan and changes nothing.

It moves main only where it can show where main is checked out. Otherwise it refuses before any backup or plan
and changes nothing; all but the ``could not be ruled out``, two-holder and main-worktree refusals say how to
recover:

- Every git command it runs drops GIT_DIR, GIT_WORK_TREE, GIT_COMMON_DIR, GIT_INDEX_FILE, GIT_OBJECT_DIRECTORY,
  GIT_ALTERNATE_OBJECT_DIRECTORIES, GIT_IMPLICIT_WORK_TREE and GIT_PREFIX from its environment. ``--repo`` alone
  names the repository, so an inherited GIT_DIR cannot aim a reset or merge at another checkout. Each also runs
  with ``maintenance.auto=false`` and ``gc.auto=0``: from git 2.54 the automatic maintenance that a fetch or a
  merge starts prunes worktree registrations, the very ones the refusals below say not to prune, so ``status``
  and a dry run would not be read-only.
- A missing origin/main (exit 2), a missing local main and a level one (both exit 0) end the run before any of the
  checks below, so a repair with nothing to move never refuses.
- It reads the worktree registry itself, not ``git worktree list``, which shows a worktree rebasing main as
  detached and omits one whose gitdir file is missing, empty or unreadable. The common dir (the main worktree,
  unless the repository is bare) and each ``worktrees/<id>`` holds main when its ``HEAD`` is a symbolic ref to
  ``refs/heads/main`` (a ``ref:`` line, or a symlink naming ``refs/heads/main``, which ``core.preferSymlinkRefs``
  writes and git reads as the same thing), or its ``rebase-merge/head-name`` or ``rebase-apply/head-name`` is
  ``refs/heads/main``, exactly (``refs/heads/mainline`` is not main). A missing ``HEAD`` or ``head-name`` holds
  nothing. One that cannot be read or decoded, or a registry that cannot be listed, refuses: absence of proof is
  not proof. So does a repository whose refs are not stored as files (``git rev-parse --show-ref-format``),
  because its HEAD files do not name the branch a worktree has checked out.
- No worktree holds main: ``git update-ref``, checked against main's old value. More than one: refused.
- One holds it. Refused, in this order: while main is being rebased there; while its gitdir file is missing,
  empty, blank or unreadable (its directory is unknown); while a merge, cherry-pick, revert, rebase or bisect is
  in progress there; while its registered path is not a directory (moved, deleted, or a file there); and unless
  git, started in that directory, uses that worktree's git dir, that directory as its work tree and
  ``refs/heads/main`` as HEAD. A reset or merge anywhere else could move another branch, or another repository's.
  ``git worktree list`` places a main worktree whose git dir is not ``<work tree>/.git`` (a submodule's) at that git
  dir; there the work tree may be the one git reports (``core.worktree``), and the git dir and HEAD must match.
  Then an ahead main is reset there and an only-behind one fast-forwarded (``git merge --ff-only``).

A moved worktree is registered again by ``git worktree repair`` run in its new location. A deleted checkout of
main is refused until its registration is gone (the Overtoad's ruling S23-Q4): ``git worktree remove <path>``
when nothing is at the path (``git worktree unlock <path>`` first when it is locked, since remove refuses a
locked one), otherwise deleting its admin directory, ``<common dir>/worktrees/<id>``, which the refusal names;
``repair`` then levels main with ``update-ref``. Either, for a moved worktree, deletes the admin directory that
checkout still uses, and it stops being a repository. ``git worktree prune`` is never advised: it deletes the
admin directory of every unlocked registration whose ``.git`` it cannot find, every worktree moved with ``mv``
and not repaired included.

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
import stat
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
REBASE_DIRS = ("rebase-merge", "rebase-apply")
# Inherited, each of these names one repository, work tree, index or object store for every git command the tool
# runs, so a reset or merge in the checkout that has main would act on another checkout. --repo alone names it.
LOCATION_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_IMPLICIT_WORK_TREE", "GIT_PREFIX")
# From git 2.54 a fetch or a merge starts automatic maintenance (`git maintenance run --auto`), whose worktree-prune
# task deletes the registration of a worktree whose gitdir file is empty, or whose directory is gone and whose admin
# index is older than gc.worktreePruneExpire (three months): the checkouts the refusals below say not to prune. git
# before 2.29 (no `git maintenance`) ran `git gc --auto` from those commands instead, and gc prunes worktrees too.
# Every command the tool runs turns both off, so its own fetch and fast-forward never prune.
NO_AUTO_MAINTENANCE = ("-c", "maintenance.auto=false", "-c", "gc.auto=0")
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
    """Runs git in one directory, inheriting the caller's environment (its signing, hooks and remotes) except the
    variables in LOCATION_ENV, which would name a repository other than the one ``--repo`` names, and with automatic
    maintenance off (NO_AUTO_MAINTENANCE)."""

    def __init__(self, cwd: Path) -> None:
        self.cwd = cwd

    def run(self, *args: str, cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
        env = {key: value for key, value in os.environ.items() if key not in LOCATION_ENV}
        proc = subprocess.run(["git", *NO_AUTO_MAINTENANCE, *args], cwd=cwd or self.cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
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
class Where:
    """Where main is checked out, from one read-only scan of the worktree registry.

    ``words`` is how the first line of ``status`` and ``repair`` puts it. ``refusal`` is what ``repair`` prints instead
    of moving main (None: it may move it). ``checkout`` is the directory a reset or merge runs in, set only when there
    is no refusal; None then means no worktree holds main, so ``update-ref`` moves it.
    """

    words: str
    refusal: str | None = None
    checkout: Path | None = None


@dataclass
class Snapshot:
    local: str | None
    remote: str | None
    where: Where
    fetched: bool
    ahead: int = 0
    behind: int = 0
    commits: list[Commit] = field(default_factory=list)
    effects: list[FileEffect] = field(default_factory=list)
    merged: bool = True  # effects come from a merge of the two (False: a plain comparison of their trees)


# --- where main is checked out -----------------------------------------------------------------------------------


class Unprovable(Exception):
    """A part of the registry could not be read, so a checkout or rebase of main could not be ruled out."""


@dataclass
class Holder:
    """A worktree whose registry entry holds main: its HEAD names main, or main is being rebased there."""

    admin: Path  # its own git dir: the common dir for the main worktree, <common>/worktrees/<id> for a linked one
    main_worktree: bool
    rebase: str | None  # "rebase-merge" or "rebase-apply" while main is being rebased there


def read_registry_file(path: Path) -> str | None:
    """The file's text, or None when there is no such file. Any other failure refuses: absence of proof is not proof."""
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    except (OSError, UnicodeDecodeError) as exc:
        raise Unprovable(f"{path} could not be read ({type(exc).__name__})") from exc


def kind(path: Path) -> str | None:
    """``"dir"``, ``"other"`` or None when nothing is there, from one ``stat`` that follows links. Any other failure
    refuses, such as a directory that cannot be searched: Python 3.12's and 3.13's ``Path.is_dir`` raise it, 3.14's
    reads it as False, and neither is proof."""
    try:
        mode = path.stat().st_mode
    except (FileNotFoundError, NotADirectoryError):
        return None
    except OSError as exc:
        raise Unprovable(f"{path} could not be read ({type(exc).__name__})") from exc
    return "dir" if stat.S_ISDIR(mode) else "other"


def holds_main(admin: Path) -> tuple[bool, str | None]:
    """Whether a worktree's own git dir holds main, and the rebase directory when that hold is a rebase of main.

    A rebase detaches HEAD and keeps the branch it is rebasing in ``head-name``; a checkout keeps it in HEAD, which
    git reads as ``ref:`` followed by the ref, or as the target of a symlink that names a ref under ``refs/`` (what
    ``core.preferSymlinkRefs=true`` writes). Reading through that link gives main's commit, or nothing when main is
    packed or the link is relative to a linked worktree's admin dir. Both must be exactly main:
    ``refs/heads/mainline`` is another branch.
    """
    for name in REBASE_DIRS:
        if kind(admin / name) == "dir":
            named = read_registry_file(admin / name / "head-name")
            if named is not None and named.strip() == LOCAL_REF:
                return True, name
    head_file = admin / "HEAD"
    if os.path.islink(head_file):
        try:
            target = os.readlink(head_file)
        except OSError as exc:
            raise Unprovable(f"{head_file} could not be read ({type(exc).__name__})") from exc
        if target == LOCAL_REF:
            return True, None
    head = read_registry_file(head_file)
    return head is not None and head.startswith("ref:") and head[len("ref:") :].strip() == LOCAL_REF, None


def find_holders(git: Git) -> tuple[list[Holder], Path | None]:
    """Every worktree that holds main, read from the registry, and the main worktree's directory (None when bare).

    ``git worktree list`` shows a worktree that is rebasing main as detached, and omits one whose gitdir file is
    missing, empty or unreadable. Neither stops that worktree holding main, so this reads each one's own files.
    """
    # git reads extensions.refStorage from the repository's own config only, so `git config --get`, which also reads
    # the global config, GIT_CONFIG_COUNT and GIT_CONFIG, can disagree with it either way. A git before 2.44 echoes
    # the option back; reftable came in 2.45, so that git reads files.
    storage = git.out("rev-parse", "--show-ref-format")
    if storage == "--show-ref-format":
        storage = "files"
    if storage != "files":
        raise Unprovable(f"this repository stores its refs as {storage} (extensions.refStorage), whose worktree HEAD files do not name the branch checked out there")
    common = Path(git.out("rev-parse", "--path-format=absolute", "--git-common-dir"))
    first = git.out("worktree", "list", "--porcelain").split("\n\n", 1)[0].splitlines()
    if not first or not first[0].startswith("worktree "):
        raise Unprovable("`git worktree list --porcelain` did not name the main worktree")
    main_path = None if "bare" in first else Path(first[0][len("worktree ") :])
    holders: list[Holder] = []
    if main_path is not None:
        held, rebase = holds_main(common)
        if held:
            holders.append(Holder(admin=common, main_worktree=True, rebase=rebase))
    registry = common / "worktrees"
    try:
        children = sorted(registry.iterdir()) if registry.is_dir() else []
    except OSError as exc:
        raise Unprovable(f"the worktree registry {registry} could not be listed ({type(exc).__name__})") from exc
    for admin in children:
        if kind(admin) == "dir":
            held, rebase = holds_main(admin)
            if held:
                holders.append(Holder(admin=admin, main_worktree=False, rebase=rebase))
    return holders, main_path


def registration(holder: Holder, main_path: Path | None) -> tuple[Path | None, str]:
    """The directory a worktree is registered at, or None and what is wrong with its gitdir file.

    A linked worktree's gitdir file names its ``.git``; under ``extensions.relativeWorktrees`` (git 2.48 and later)
    that path is relative to the admin dir. Unprovable when the file exists but cannot be read or decoded.
    """
    if holder.main_worktree:
        return main_path, ""
    raw = read_registry_file(holder.admin / "gitdir")
    if raw is None:
        return None, "missing"
    if not raw.strip():
        return None, "empty" if not raw else "blank"
    dotgit = Path(raw.strip())
    if not dotgit.is_absolute():
        dotgit = holder.admin / dotgit
    return Path(os.path.normpath(dotgit)).parent, ""


def same_file(left: str | Path, right: str | Path) -> bool:
    try:
        return os.path.samefile(left, right)
    except OSError:
        return False


def identity_problem(git: Git, admin: Path, path: Path, at_git_dir: bool = False) -> tuple[str | None, Path | None]:
    """(None, its work tree) when git, started in ``path``, works on the worktree whose own git dir is ``admin``; else
    (what git there uses instead, None).

    From a directory whose ``.git`` is gone or empty git walks up into an enclosing checkout; it follows a gitfile or
    a ``.git`` symlink to any git dir; another clone answers just as readily. So the git dir must be the registered
    one, the work tree must be this directory, and HEAD must be main. ``at_git_dir``: ``path`` is the main worktree's
    own git dir, where ``git worktree list`` places a main worktree whose git dir is not ``<work tree>/.git`` (a
    submodule's). There the work tree is the one git reports (``core.worktree``); the git dir and HEAD must match.
    """
    try:
        proc = git.run("rev-parse", "--path-format=absolute", "--absolute-git-dir", "--show-toplevel", cwd=path, check=False)
    except OSError as exc:
        return f"git cannot start there: {type(exc).__name__}", None
    lines = proc.stdout.splitlines()
    if proc.returncode != 0 or len(lines) != 2:
        words = (proc.stderr or proc.stdout).strip().splitlines()
        return f"git fails there: {words[0] if words else f'exit {proc.returncode}'}", None
    gitdir, top = lines
    if not same_file(gitdir, admin):
        return f"git there uses the git dir {gitdir}", None
    if not at_git_dir and not same_file(top, path):
        return f"git there uses the work tree {top}", None
    head = git.run("symbolic-ref", "--quiet", "HEAD", cwd=path, check=False).stdout.strip()
    if head != LOCAL_REF:
        return f"HEAD there is {head or 'detached'}", None
    return None, Path(top)


def operations_in_progress(admin: Path) -> list[str]:
    """The operations under way in a worktree, by the markers git keeps in its own git dir."""
    return [name for name in IN_PROGRESS if (admin / name).exists()]


def locate(git: Git) -> Where:
    """Where main is checked out, and whether ``repair`` may move it. The checks run in a fixed order, so each layout
    gets one refusal: a rebase of main, then a registration with no readable directory, then an operation in
    progress (named by the admin dir when the registered path is wrong), then a directory that is not there, then a
    directory that is not that worktree."""
    nothing = "Nothing was changed."
    try:
        holders, main_path = find_holders(git)
    except Unprovable as exc:
        return Where(words=f"could not be determined: {exc}", refusal=f"REFUSED: {exc}, so a checkout or rebase of main could not be ruled out. {nothing}")
    if not holders:
        return Where(words="not checked out in any worktree")
    if len(holders) > 1:
        admins = ", ".join(str(h.admin) for h in holders)
        return Where(words=f"held by more than one worktree: {admins}", refusal=f"REFUSED: more than one worktree holds main ({admins}). {nothing}")
    holder = holders[0]
    try:
        path, state = registration(holder, main_path)
        unreadable = None
    except Unprovable as exc:
        path, state, unreadable = None, "", exc
    if holder.rebase:
        where = path or f"the worktree registered in {holder.admin}"
        return Where(
            words=f"rebase of main in progress in {where} ({holder.rebase})",
            refusal=f"REFUSED: a rebase of main is in progress in {where} ({holder.rebase}). Finish it (`git rebase --continue`) or abort it (`git rebase --abort`) there, then re-run. {nothing}",
        )
    if unreadable is not None:
        return Where(words=f"checked out by the worktree registered in {holder.admin}, whose gitdir file could not be read", refusal=f"REFUSED: {unreadable}, so a checkout or rebase of main could not be ruled out. {nothing}")
    if path is None:
        omitted = "`git worktree list` omits it and its directory is unknown"
        said = {"missing": ("is missing", omitted), "empty": ("is empty", omitted), "blank": ("holds only whitespace", "its directory is unknown")}[state]
        return Where(
            words=f"checked out by the worktree registered in {holder.admin}, whose gitdir file {said[0]}",
            refusal=(
                f"REFUSED: main is checked out by the worktree registered in {holder.admin}, but its gitdir file {said[0]}, so {said[1]}. "
                "Moving main would leave that checkout's index as a staged revert of origin/main. "
                f"Run `git worktree repair` inside that checkout (or restore {holder.admin / 'gitdir'}), then re-run. "
                f"Do not `git worktree prune` it: that deletes its admin directory. {nothing}"
            ),
        )
    busy = operations_in_progress(holder.admin)

    def in_progress(where: str | Path) -> str | None:
        return f"REFUSED: {where} has an operation in progress ({', '.join(busy)}). Finish or abort it, then re-run. {nothing}" if busy else None

    # The operation is in that worktree, which is not at its registered path: name it by its admin dir instead.
    registered = f"the worktree registered in {holder.admin}"
    # git worktree repair and remove act on linked worktrees only.
    linked = not holder.main_worktree

    def recovery(moved: str, deleted: str, occupied: bool) -> str:
        """A linked holder's recovery when its registered path is not that checkout (the Overtoad's ruling S23-Q4,
        2026-12-12: name one registration, never prune). ``git worktree remove`` drops the registration only while
        nothing is at the path, a dangling link included, and refuses a locked one until ``git worktree unlock``;
        otherwise the registration is its admin dir. For a moved worktree either deletes the admin dir it still uses.
        ``git worktree prune`` also deletes that of every other unlocked worktree moved with mv and not repaired."""
        if not linked:
            return ""
        if occupied:
            step = f"delete its registration, the directory {holder.admin}, then re-run (`git worktree remove` refuses while something is at {path})"
        elif os.path.exists(holder.admin / "locked"):
            step = f"`git worktree unlock {path}` (its registration is locked, and `git worktree remove` refuses a locked one), then `git worktree remove {path}`, then re-run"
        else:
            step = f"`git worktree remove {path}`, then re-run"
        return (
            f"If you moved {moved}, run `git worktree repair` in its new location (or move it back), then re-run. {deleted} {step}. "
            "Never remove the registration of a worktree you moved: the moved checkout still uses that admin directory and stops being a repository. "
            "Do not use `git worktree prune`: it also deletes the admin directory of every other unlocked worktree moved with `mv` and not repaired. "
        )

    try:
        what = kind(path)
    except Unprovable as exc:
        return Where(words=f"could not be determined: {exc}", refusal=in_progress(registered) or f"REFUSED: {exc}, so a checkout or rebase of main could not be ruled out. {nothing}")
    if what != "dir":
        there = what is not None
        return Where(
            words=f"checked out at {path}, which is {'not a directory' if there else 'missing'}",
            refusal=in_progress(registered)
            or (
                f"REFUSED: main is checked out at {path}, which is {'not a directory' if there else 'not there'}. "
                + recovery("that worktree", "If you deleted it,", there or path.is_symlink())
                + nothing
            ),
        )
    at_git_dir = holder.main_worktree and same_file(path, holder.admin)
    problem, work_tree = identity_problem(git, holder.admin, path, at_git_dir)
    if problem:
        return Where(
            words=f"registered as checked out at {path}, which is not that worktree",
            refusal=in_progress(registered)
            or (
                f"REFUSED: main is registered as checked out at {path}, but that directory is not that worktree ({problem}). "
                "A reset or merge there could move another branch, or another repository's. "
                + recovery("the worktree", "Only if you deleted it,", True)
                + nothing
            ),
        )
    shown = work_tree if at_git_dir else path
    refusal = in_progress(shown)
    return Where(words=f"checked out in {shown}", refusal=refusal, checkout=None if refusal else path)


def take_snapshot(git: Git, fetch: bool) -> Snapshot:
    if fetch:
        git.run("fetch", "--quiet", REMOTE, FETCH_REFSPEC)
    snap = Snapshot(local=git.sha(LOCAL_REF), remote=git.sha(REMOTE_REF), where=locate(git), fetched=fetch)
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
    fetched = "fetched just now" if snap.fetched else "not fetched: --no-fetch"
    return [f"local main:   {(snap.local or 'missing')[:12]}  ({snap.where.words})", f"origin/main:  {(snap.remote or 'missing')[:12]}  ({fetched})"]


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
    if snap.where.refusal:
        print(snap.where.refusal)
        return 1
    checkout = snap.where.checkout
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
