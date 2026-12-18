"""Run gates P3 to P7 on an attempt's checkout and return a verdict per gate with its log.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Status:      permanent utility (phase O2)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§6.1, §6.2);
             conf/orchestrator/gates.yaml; tests/test_orchestrator.py

The checkout holds the attempt's change uncommitted on top of the base commit; `run_gates` stages it (so new
files count) and judges it. One runner serves shadow attempts, probes and, later, live work, so certification
evidence and live checks are the same checks (§6.2).

  P3  the repository's pre-commit hooks on the changed files; a hook that fails or rewrites a file fails it
  P4  the task's mechanical check and its `tests` commands (flake8, mypy and bandit run as P3's hooks)
  P5  `diff-cover` at gates.yaml's floor on the changed Python lines, from coverage of the task's `coverage`
      unittest targets. Skipped when no Python line changed; failed when one did and no targets are named
  P6  for a bug fix (`regression` names a command): it passes on the attempt and fails once every changed
      non-test file is put back to the base commit
  P7  the task's `integration` commands, when it names any

Each command runs through `runner(checkout, argv, timeout)`: sandbox.run under bubblewrap for real attempts, a
plain subprocess in tests. A task's gate spec is the `gates` mapping of its decomposition entry.

Git commands this module runs on the checkout do not honor that checkout's git config or `.lfsconfig`. The
command under test is chosen by the task and, for a bug fix, executes the attempt's new test. That test can point
`core.fsmonitor`, a clean/smudge filter, or a hook at a script, or replace a changed file with a symlink. The
next `git checkout`, `git add`, or `Path.write_bytes` runs in this process, outside the sandbox. A `.git/commondir`
file would send those commands to a different config, and a symlink under `.git/objects` would let `git add`
create an object outside the checkout, so both are refused before git runs.
"""

from __future__ import annotations

import contextlib
import os
import re
import stat
import subprocess
from pathlib import Path

GATE_KEYS = {"tests", "coverage", "regression", "integration", "timeout_seconds"}
RUNNER_DIR = Path(os.environ.get("JUNIPER_ORCH_RUNNER") or Path.home() / ".local" / "share" / "juniper" / "orchestrator" / "runner")
LOG_TAIL = 4000
# Local config only, rewritten for the duration of one git command and then put back. No hooks, no fsmonitor, no
# filter commands, no pager, no aliases: those keys are whatever the checkout currently has, and a test just ran there.
_SAFE_CONFIG = (
    "[core]\n"
    "\trepositoryformatversion = 0\n"
    "\tfilemode = true\n"
    "\tbare = false\n"
    "\tlogallrefupdates = true\n"
    "\thooksPath = /dev/null\n"
).encode()


def _lstat(path: Path):
    try:
        return path.lstat()
    except FileNotFoundError:
        return None


def _real_dir(path: Path) -> bool:
    st = _lstat(path)
    return st is not None and stat.S_ISDIR(st.st_mode)


def _read_nofollow(path: Path) -> bytes:
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        chunks = []
        while True:
            block = os.read(fd, 1024 * 1024)
            if not block:
                break
            chunks.append(block)
        return b"".join(chunks)
    finally:
        os.close(fd)


def _write_nofollow(path: Path, data: bytes, mode: int = 0o644) -> None:
    """Write a regular file. O_NOFOLLOW fails if `path` is a symlink instead of following it."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o644)
    try:
        os.fchmod(fd, mode)
        view = memoryview(data)
        while view:
            written = os.write(fd, view)
            if written == 0:
                raise OSError(f"short write to {path}")
            view = view[written:]
    finally:
        os.close(fd)


def _refuse_git_symlinks(git_dir: Path) -> None:
    """Refuse every symlink under `.git`. A fanout symlink is where `git add` creates a loose object."""
    stack = [git_dir]
    while stack:
        current = stack.pop()
        try:
            entries = list(current.iterdir())
        except OSError as exc:
            raise OSError(f"{current} cannot be listed") from exc
        for entry in entries:
            st = _lstat(entry)
            if st is None:
                continue
            if stat.S_ISLNK(st.st_mode):
                raise OSError(f"{entry} is a symlink")
            if stat.S_ISDIR(st.st_mode):
                stack.append(entry)


def _assert_git_dir(checkout: Path) -> None:
    """Refuse a checkout whose git metadata is redirected or a symlink.

    `git add` writes through a symlinked object store, including a fanout directory. A `commondir` file makes git
    read config, hooks and objects from somewhere else, so the safe config written into `.git/config` never applies.
    """
    git_dir = Path(checkout) / ".git"
    if not _real_dir(git_dir):
        raise OSError(f"{checkout}: .git is not a real directory")
    if _lstat(git_dir / "commondir") is not None:
        raise OSError(f"{checkout}: .git/commondir redirects git config, hooks and objects")
    for name in ("objects", "refs"):
        if not _real_dir(git_dir / name):
            raise OSError(f"{checkout}: .git/{name} is not a real directory")
    index = git_dir / "index"
    st = _lstat(index)
    if st is not None and stat.S_ISLNK(st.st_mode):
        raise OSError(f"{checkout}: .git/index is a symlink")
    config = git_dir / "config"
    st = _lstat(config)
    if st is not None and not stat.S_ISREG(st.st_mode):
        raise OSError(f"{checkout}: .git/config is not a regular file")
    _refuse_git_symlinks(git_dir)


def _git_exec(checkout: Path, args: list[str], *, text: bool) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "--no-pager", "-C", str(checkout), *args], capture_output=True, text=text)


def _strip_lfs_agents(data: bytes) -> bytes:
    """Drop git-lfs custom transfer agents. Any other line is kept, so a real `.lfsconfig` edit still gets staged."""
    out, skipping, dropped = [], False, False
    for line in data.decode("utf-8", errors="replace").splitlines(keepends=True):
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            header = stripped[1:-1].strip().lower()
            skipping = header.startswith("lfs ") and "customtransfer" in header
            if skipping:
                dropped = True
                continue
        if skipping or re.match(r"(?i)standalonetransferagent\s*=", stripped):
            dropped = True
            continue
        out.append(line)
    return data if not dropped else "".join(out).encode()


def _suspend_lfsconfig(checkout: Path):
    """Hide a symlink or a transfer agent in `.lfsconfig` for one git command. git-lfs would run what it names."""
    path = Path(checkout) / ".lfsconfig"
    st = _lstat(path)
    if st is None:
        return None
    if stat.S_ISLNK(st.st_mode):
        target = os.readlink(path)
        path.unlink()
        return ("link", target)
    if not stat.S_ISREG(st.st_mode):
        raise OSError(f"{path} is not a regular file")
    data = _read_nofollow(path)
    safe = _strip_lfs_agents(data)
    if safe == data:
        return None
    _write_nofollow(path, safe)
    return ("file", data)


def _restore_lfsconfig(checkout: Path, held) -> None:
    if not held:
        return
    path = Path(checkout) / ".lfsconfig"
    kind, payload = held
    st = _lstat(path)
    if st is not None and stat.S_ISLNK(st.st_mode):
        path.unlink()
        st = None
    if kind == "link":
        if st is not None:
            path.unlink()
        path.symlink_to(payload)
        return
    _write_nofollow(path, payload)


@contextlib.contextmanager
def _neutralized(checkout: Path):
    """Rewrite the checkout's git config for one command, then restore it byte for byte."""
    _assert_git_dir(checkout)
    config = Path(checkout) / ".git" / "config"
    st = _lstat(config)
    original = _read_nofollow(config) if st is not None else None
    held = None
    try:
        _write_nofollow(config, _SAFE_CONFIG)
        held = _suspend_lfsconfig(checkout)
        yield
    finally:
        try:
            _restore_lfsconfig(checkout, held)
        finally:
            if original is None:
                if _lstat(config) is not None and stat.S_ISREG(_lstat(config).st_mode):
                    config.unlink()
            else:
                _write_nofollow(config, original)


def _git_run(checkout: Path, args: list[str]) -> subprocess.CompletedProcess:
    with _neutralized(checkout):
        return _git_exec(checkout, args, text=True)


def _worktree_file(checkout: Path, rel: str) -> Path:
    """`checkout/rel`, refusing absolute paths, `..`, and any symlink directory along the way."""
    parts = Path(rel).parts
    if not parts or Path(rel).is_absolute() or any(part in ("", ".", "..") for part in parts):
        raise OSError(f"refusing path {rel}")
    cur = Path(checkout)
    if not _real_dir(cur):
        raise OSError(f"{checkout} is not a real directory")
    for part in parts[:-1]:
        cur = cur / part
        if not _real_dir(cur):
            raise OSError(f"{cur} is not a real directory")
    return cur / parts[-1]


def _capture_regular(checkout: Path, rel: str):
    """`(mode, bytes)` of a regular file, None if it is absent. Never read through a symlink."""
    path = _worktree_file(checkout, rel)
    st = _lstat(path)
    if st is None:
        return None
    if not stat.S_ISREG(st.st_mode):
        raise OSError(f"{rel} is not a regular file")
    return (stat.S_IMODE(st.st_mode), _read_nofollow(path))


def _recapture(checkout: Path, rel: str, before):
    """The file after a command. A symlink (or anything else) is not read; the caller restores `before`."""
    path = _worktree_file(checkout, rel)
    st = _lstat(path)
    if st is None:
        return None, False
    if not stat.S_ISREG(st.st_mode):
        return before, True
    return (stat.S_IMODE(st.st_mode), _read_nofollow(path)), False


def _restore_file(checkout: Path, rel: str, saved) -> None:
    path = _worktree_file(checkout, rel)
    st = _lstat(path)
    if st is not None and stat.S_ISLNK(st.st_mode):
        path.unlink()  # the symlink itself, not its target
        st = None
    if saved is None:
        if st is not None and stat.S_ISREG(st.st_mode):
            path.unlink()
        elif st is not None:
            raise OSError(f"refusing to remove {rel}")
        return
    if st is not None and not stat.S_ISREG(st.st_mode):
        raise OSError(f"refusing to write {rel}")
    _write_nofollow(path, saved[1], saved[0])


def _mkdir_real(root: Path, rel: str) -> None:
    """Create `root/rel`. A symlink anywhere along it is an error, not a directory to write into."""
    if Path(rel).is_absolute() or any(part in ("", ".", "..") for part in Path(rel).parts):
        raise OSError(f"refusing path {rel}")
    cur = Path(root)
    if not _real_dir(cur):
        raise OSError(f"{root} is not a real directory")
    for part in Path(rel).parts:
        cur = cur / part
        st = _lstat(cur)
        if st is None:
            cur.mkdir()
        elif not stat.S_ISDIR(st.st_mode):
            raise OSError(f"{cur} is not a real directory")


def default_tools() -> dict:
    """The sandbox runner's environment (pre-commit, coverage, diff-cover), outside every shared environment."""
    bin_ = RUNNER_DIR / "bin"
    return {"pre_commit": [str(bin_ / "pre-commit")], "python": str(bin_ / "python"), "diff_cover": [str(bin_ / "diff-cover")]}


def plain_runner(checkout: Path, argv: list[str], timeout: float) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(argv, cwd=checkout, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        return subprocess.CompletedProcess(argv, 124, exc.stdout or "", f"timed out after {timeout}s")


def check_spec(spec: dict, where: str) -> dict:
    """Validate a task's gate spec; raise ValueError naming the bad key."""
    if not isinstance(spec, dict):
        raise ValueError(f"{where}: gates must be a mapping")
    unknown = set(spec) - GATE_KEYS
    if unknown:
        raise ValueError(f"{where}: gates: unknown key(s) {sorted(unknown)}")
    for key in ("tests", "coverage", "integration"):
        value = spec.get(key, [])
        if not (isinstance(value, list) and all(isinstance(v, str) and v.strip() for v in value)):
            raise ValueError(f"{where}: gates.{key} must be a list of non-empty strings")
    if "regression" in spec and not (isinstance(spec["regression"], str) and spec["regression"].strip()):
        raise ValueError(f"{where}: gates.regression must be a non-empty command")
    if "timeout_seconds" in spec and not (isinstance(spec["timeout_seconds"], int) and not isinstance(spec["timeout_seconds"], bool) and spec["timeout_seconds"] > 0):
        raise ValueError(f"{where}: gates.timeout_seconds must be a positive integer")
    return spec


def _git(checkout: Path, *args: str) -> str:
    """Run git in `checkout` without executing the hooks, filters, or fsmonitor its config names."""
    result = _git_run(checkout, list(args))
    if result.returncode != 0:
        raise subprocess.CalledProcessError(result.returncode, ["git", "--no-pager", "-C", str(checkout), *args], result.stdout, result.stderr)
    return result.stdout


def changed_files(checkout: Path, base: str) -> list[str]:
    """Stage everything and list the paths that differ from `base` (new, modified and deleted)."""
    _git(checkout, "add", "-A")
    return [p for p in _git(checkout, "diff", "--cached", "--no-ext-diff", "--name-only", base).splitlines() if p]


def is_test(path: str) -> bool:
    name = Path(path).name
    return path.startswith("tests/") or "/tests/" in path or name.startswith("test_") or name.endswith("_test.py")


def _log(result: subprocess.CompletedProcess) -> str:
    text = f"$ {' '.join(map(str, result.args))}\nexit {result.returncode}\n{result.stdout}{result.stderr}"
    return text if len(text) <= LOG_TAIL else "...\n" + text[-LOG_TAIL:]


def _shell(runner, checkout, commands, timeout) -> tuple[bool, str]:
    logs, ok = [], True
    for cmd in commands:
        result = runner(checkout, ["sh", "-c", cmd], timeout)
        logs.append(_log(result))
        ok = ok and result.returncode == 0
    return ok, "\n".join(logs)


def verdict(status: str, reason: str, log: str = "") -> dict:
    return {"status": status, "reason": reason, "log": log}


def p3(checkout, files, runner, tools, timeout) -> dict:
    present = [f for f in files if (Path(checkout) / f).exists()]
    if not present:
        return verdict("skip", "no changed file left to check")
    # pre-commit's check-merge-conflict looks only while a merge is in progress, so it passes these (measured
    # 2026-12-17 on a local model's merged edit blocks). Lines added with a conflict marker fail P3 here.
    added = [line[1:] for line in _git(checkout, "diff", "--cached", "--no-ext-diff", "-U0").splitlines() if line.startswith("+") and not line.startswith("+++")]
    markers = [line for line in added if re.match(r"(<<<<<<<|>>>>>>>)( |$)", line)]
    if markers:
        return verdict("fail", f"{len(markers)} added line(s) start with a conflict marker", "\n".join(markers[:5]))
    before = _git(checkout, "diff", "--no-ext-diff", "--binary")
    result = runner(checkout, [*tools["pre_commit"], "run", "--files", *present], timeout)
    rewritten = _git(checkout, "diff", "--no-ext-diff", "--binary") != before
    if result.returncode != 0 or rewritten:
        return verdict("fail", "a hook failed" + (" and rewrote a file" if rewritten else ""), _log(result))
    return verdict("pass", f"hooks passed on {len(present)} file(s)", _log(result))


def p4(checkout, task, spec, runner, timeout) -> dict:
    commands = ([task["check"]] if task.get("check") else []) + list(spec.get("tests", []))
    if not commands:
        return verdict("fail", "the task names no mechanical check and no tests")
    ok, log = _shell(runner, checkout, commands, timeout)
    return verdict("pass" if ok else "fail", f"{len(commands)} command(s) " + ("passed" if ok else "did not all pass"), log)


def p5(checkout, files, base, spec, floor, runner, tools, timeout) -> dict:
    python = [f for f in files if f.endswith(".py") and (Path(checkout) / f).exists()]
    if not python:
        return verdict("skip", "no Python line changed")
    targets = spec.get("coverage", [])
    if not targets:
        return verdict("fail", f"Python changed ({', '.join(python)}) but the task names no coverage targets")
    try:
        _mkdir_real(Path(checkout), "tmp/gates")
    except OSError as exc:
        return verdict("fail", f"the coverage directory is not a real directory: {exc}")
    data = Path(checkout) / "tmp" / "gates"
    env_file, xml = data / ".coverage", data / "coverage.xml"
    logs = []
    for argv in ([tools["python"], "-m", "coverage", "run", f"--data-file={env_file}", "-m", "unittest", *targets], [tools["python"], "-m", "coverage", "xml", f"--data-file={env_file}", "-o", str(xml)]):
        result = runner(checkout, argv, timeout)
        logs.append(_log(result))
        if result.returncode != 0:
            return verdict("fail", "the coverage run failed", "\n".join(logs))
    result = runner(checkout, [*tools["diff_cover"], str(xml), f"--compare-branch={base}", f"--fail-under={floor}"], timeout)
    logs.append(_log(result))
    return verdict("pass" if result.returncode == 0 else "fail", f"changed-line coverage {'at or above' if result.returncode == 0 else 'below'} {floor}%", "\n".join(logs))


def p6(checkout, files, base, spec, runner, timeout) -> dict:
    command = spec.get("regression")
    if not command:
        return verdict("skip", "not a bug fix: no regression command named")
    code = [f for f in files if not is_test(f)]
    if not code or len(code) == len(files):
        return verdict("fail", "a regression check needs both a code change and a test change")
    before = {f: _capture_regular(checkout, f) for f in code}
    on_attempt = runner(checkout, ["sh", "-c", command], timeout)
    logs = [_log(on_attempt)]
    saved, tampered = {}, False
    for f in code:
        content, bad = _recapture(checkout, f, before[f])
        saved[f] = content
        tampered = tampered or bad
    try:
        for f in code:
            path = _worktree_file(checkout, f)
            st = _lstat(path)
            if st is not None and stat.S_ISLNK(st.st_mode):
                path.unlink()
            existed = _git_run(checkout, ["cat-file", "-e", f"{base}:{f}"]).returncode == 0
            if existed:
                _git(checkout, "checkout", base, "--", f)
            else:
                st = _lstat(path)
                if st is not None and stat.S_ISLNK(st.st_mode):
                    path.unlink()
                elif st is not None and stat.S_ISREG(st.st_mode):
                    path.unlink()
        on_base = runner(checkout, ["sh", "-c", command], timeout)
        logs.append(_log(on_base))
    finally:
        for f, content in saved.items():
            _restore_file(checkout, f, content)
        _git(checkout, "add", "-A")
    if tampered:
        return verdict("fail", "a changed file was not a regular file after the regression command", "\n".join(logs))
    if on_attempt.returncode == 0 and on_base.returncode != 0:
        return verdict("pass", "the new test fails on the base code and passes on the attempt", "\n".join(logs))
    return verdict("fail", f"exit {on_attempt.returncode} on the attempt and {on_base.returncode} on the base code; want 0 and non-zero", "\n".join(logs))


def p7(checkout, spec, runner, timeout) -> dict:
    commands = spec.get("integration", [])
    if not commands:
        return verdict("skip", "no integration test required")
    ok, log = _shell(runner, checkout, commands, timeout)
    return verdict("pass" if ok else "fail", f"{len(commands)} integration command(s) " + ("passed" if ok else "did not all pass"), log)


def run_gates(checkout: Path, base: str, task: dict, cfg: dict, runner=plain_runner, tools: dict | None = None) -> dict:
    """Return {"passed", "changed", "gates": {"P3".."P7": verdict}}. An empty change fails."""
    tools = tools or default_tools()
    spec = check_spec(task.get("gates") or {}, "task")
    timeout = spec.get("timeout_seconds", 600)
    files = changed_files(checkout, base)
    if not files:
        return {"passed": False, "changed": [], "gates": {}, "reason": "the attempt changed nothing"}
    floor = cfg["gates"]["coverage"]["changed_lines_floor_percent"]
    gates = {
        "P3": p3(checkout, files, runner, tools, timeout),
        "P4": p4(checkout, task, spec, runner, timeout),
        "P5": p5(checkout, files, base, spec, floor, runner, tools, timeout),
        "P6": p6(checkout, files, base, spec, runner, timeout),
        "P7": p7(checkout, spec, runner, timeout),
    }
    return {"passed": all(g["status"] != "fail" for g in gates.values()), "changed": files, "gates": gates}
