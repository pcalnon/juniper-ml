"""Create, run commands in, and remove the disposable checkouts local attempts work in.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Status:      permanent utility (phase O2)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§6.3);
             tests/test_orchestrator.py

A sandbox is `Juniper/worktrees/sandbox--<repo>--<task>--<timestamp>`, checked out at a fixed base commit.

It is a `git clone --shared`, not a linked worktree. A linked worktree shares its repository's config, so the
plan's `git remote set-url --push origin DISABLED` run in one would disable pushing from the primary checkout
and every other worktree too (measured 2026-12-17). A shared clone borrows the objects read-only through
`objects/info/alternates` and has a config of its own, so its push URL is set to DISABLED there alone.

Every command in a sandbox runs under bubblewrap: the whole filesystem read-only, the sandbox alone writable,
private PID, network, IPC and user namespaces, killed with its parent, and an environment of PATH, HOME, LANG
and TMPDIR only, so no credential reaches it. Nothing here can push, and nothing from a sandbox is pushed.

The sandbox's own `.git` is read-only inside it too. The gates run git on the host between sandboxed commands, and
git executes what its repository names: `core.fsmonitor`, `core.hooksPath` and the hooks, filter and diff drivers,
`include.path`, `commondir`. A sandboxed test that could write `.git` would run code on the host through the next
host-side git command, or point an object directory at a path outside (ten such escapes measured on 2026-12-19,
each closed by this mount). Inside, the mount point cannot be renamed or unmounted, and a hard link to a file in it
fails across the mount. `run` also refuses a `tmp` or `tmp/run` that a command replaced with a symlink, which its
host-side mkdir would otherwise follow out of the sandbox.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

PREFIX = "sandbox--"
PUSH_URL = "DISABLED"
ENV_KEEP = ("PATH", "HOME", "LANG")


class SandboxError(Exception):
    pass


def _git(cwd: Path, *args: str) -> str:
    out = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=False)
    if out.returncode != 0:
        raise SandboxError(f"git {' '.join(args)} in {cwd}: {out.stderr.strip()}")
    return out.stdout.strip()


def primary_checkout(repo: Path) -> Path:
    """The primary checkout behind any worktree of a repository."""
    common = Path(_git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    return common.parent


def target_checkout(home: Path, name: str) -> Path:
    """The primary checkout of repository `name`, the one an arc works on: the sibling of `home`'s primary checkout
    under the ecosystem root (Juniper/). `home` is the orchestrator's own checkout (config.checkout()), which is not
    the target once the orchestrator lives in a repository of its own (plan §9.9)."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name):
        raise SandboxError(f"target {name!r} is not a repository name")
    path = primary_checkout(home).parent / name
    if not path.is_dir() or primary_checkout(path) != path.resolve():
        raise SandboxError(f"target {name!r}: {path} is not a primary checkout")
    return path


def results_root(home: Path) -> Path:
    """Where attempts, packs and session results go: the orchestrator's own primary checkout's tmp/orchestrator/,
    whichever repository the work is on."""
    return primary_checkout(home) / "tmp" / "orchestrator"


def default_root(repo: Path) -> Path:
    """Juniper/worktrees/, the sibling of the primary checkout."""
    return primary_checkout(repo).parent / "worktrees"


def _slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "-", text).strip("-").lower()[:40] or "task"


def _check_owned(path: Path, root: Path) -> Path:
    path = path.resolve()
    if path.parent != root.resolve() or not path.name.startswith(PREFIX):
        raise SandboxError(f"{path} is not a sandbox: it must be {root}/{PREFIX}*")
    return path


def create(repo: Path, task: str, base: str, root: Path | None = None) -> Path:
    """Clone `repo` at commit `base` into a new sandbox and lock its pushes; return its path."""
    repo = Path(repo).resolve()
    root = Path(root or default_root(repo)).resolve()
    sha = _git(repo, "rev-parse", "--verify", f"{base}^{{commit}}")
    name = f"{PREFIX}{_slug(primary_checkout(repo).name)}--{_slug(task)}--{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    path = root / name
    if path.exists():
        raise SandboxError(f"{path} exists")
    root.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(repo), str(path)], check=True, capture_output=True)
    _git(path, "checkout", "-q", "--detach", sha)
    _git(path, "remote", "set-url", "--push", "origin", PUSH_URL)
    _git(path, "config", "core.hooksPath", "/dev/null")
    (path / "tmp").mkdir(exist_ok=True)
    return path


def verify(path: Path, root: Path) -> list[str]:
    """Return the problems that make `path` unsafe to run a local attempt in; empty when it is a sandbox."""
    problems = []
    try:
        path = _check_owned(Path(path), Path(root))
    except SandboxError as exc:
        return [str(exc)]
    if (path / ".git").is_file():
        problems.append("a linked worktree shares its repository's config")
    push = subprocess.run(["git", "-C", str(path), "config", "--get-all", "remote.origin.pushurl"], capture_output=True, text=True).stdout.split()
    if push != [PUSH_URL]:
        problems.append(f"push URL is {push or 'unset'}, not {PUSH_URL}")
    return problems


def real_dir(root: Path, *parts: str) -> Path:
    """`root/parts...`, each part created if absent. A sandboxed command may have left a symlink at any of them, so
    one that is not a real directory raises SandboxError instead of being followed out of the sandbox."""
    path = Path(root)
    for part in parts:
        path = path / part
        try:
            path.mkdir()
        except FileExistsError:
            if path.is_symlink() or not path.is_dir():
                raise SandboxError(f"{path} is not a real directory") from None
    return path


def run(path: Path, argv: list[str], timeout: float, env: dict | None = None, binds: tuple[str, ...] = ()) -> subprocess.CompletedProcess:
    """Run argv inside the sandbox under bubblewrap; the sandbox (and `binds`) alone are writable, its `.git` excepted."""
    path = Path(path).resolve()
    tmp = real_dir(path, "tmp", "run")
    child = {k: os.environ[k] for k in ENV_KEEP if k in os.environ}
    child.update(env or {})
    child["TMPDIR"] = str(tmp)
    git_dir = path / ".git"
    cmd = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--unshare-all", "--die-with-parent", "--bind", str(path), str(path)]
    for extra in binds:
        cmd += ["--bind", extra, extra]
    cmd += ["--ro-bind", str(git_dir), str(git_dir)]  # after every writable bind, so none of them reopens it
    cmd += ["--clearenv"]
    for key, value in child.items():
        cmd += ["--setenv", key, value]
    cmd += ["--chdir", str(path), "--", *argv]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        return subprocess.CompletedProcess(cmd, 124, exc.stdout or "", (exc.stderr or "") + f"\ntimed out after {timeout}s")


def remove(path: Path, root: Path) -> None:
    """Delete a sandbox; refuse anything that is not one."""
    path = _check_owned(Path(path), Path(root))
    shutil.rmtree(path)
