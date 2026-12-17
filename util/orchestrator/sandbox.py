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


def run(path: Path, argv: list[str], timeout: float, env: dict | None = None, binds: tuple[str, ...] = ()) -> subprocess.CompletedProcess:
    """Run argv inside the sandbox under bubblewrap; the sandbox (and `binds`) alone are writable."""
    path = Path(path).resolve()
    tmp = path / "tmp" / "run"
    tmp.mkdir(parents=True, exist_ok=True)
    child = {k: os.environ[k] for k in ENV_KEEP if k in os.environ}
    child.update(env or {})
    child["TMPDIR"] = str(tmp)
    cmd = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc", "--unshare-all", "--die-with-parent", "--bind", str(path), str(path)]
    for extra in binds:
        cmd += ["--bind", extra, extra]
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
