"""Run the scope gate and gates P3 to P7 on an attempt's checkout and return a verdict per gate with its log.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Status:      permanent utility (phases O2 and O5)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§6.1, §6.2);
             conf/orchestrator/gates.yaml; tests/test_orchestrator.py

The checkout holds the attempt's change uncommitted on top of the base commit; `run_gates` stages it (so new
files count) and judges it. One runner serves shadow attempts, probes and, later, live work, so certification
evidence and live checks are the same checks (§6.2).

  scope  every one of the task's `files` changed, and none of its `optional_files`, which the task only reads; an
         entry ending in `/` is a directory, changed when anything under it is. A task naming no files and no
         optional files skips it. Measured: both gate passes on row 1's task 8 left CHANGELOG.md, one of its two
         files, untouched (2026-12-22, the orchestrator plan's §9.5), and qwen3:8b's attempt 137 wrote a comment into
         a file its task only reads (2026-12-23, §9.6); every other gate passed all three
  P3  the repository's pre-commit hooks on the changed files; a hook that fails or rewrites a file fails it
  P4  the task's mechanical check and its `tests` commands (flake8, mypy and bandit run as P3's hooks)
  P5  `diff-cover` at gates.yaml's floor on the changed Python lines, from coverage of the task's `coverage`
      unittest targets. Skipped when no Python line changed; failed when one did and no targets are named
  P6  for a bug fix (`regression` names a command): it passes on the attempt and fails once every changed
      non-test file is put back to the base commit
  P7  the task's `integration` commands, when it names any

Each command runs through `runner(checkout, argv, timeout)`: sandbox.run under bubblewrap for real attempts, a
plain subprocess in tests. A task's gate spec is the `gates` mapping of its decomposition entry.

Between sandboxed commands this module works on the checkout from the host: git, and P6's read, restore and
removal of the changed files. sandbox.run keeps `.git` read-only, so the git config, hooks and objects the host's
git uses are the ones sandbox.create wrote. The worktree stays writable, so a command may leave a symlink where a
changed file or a directory on its path was: P6 reads, writes and removes those files one directory at a time
without following a symlink, and refuses one instead of reading a file outside the checkout or writing into it.
"""

from __future__ import annotations

import os
import re
import stat
import subprocess
from pathlib import Path

from orchestrator import sandbox

GATE_KEYS = {"tests", "coverage", "regression", "integration", "timeout_seconds", "optional_files"}
RUNNER_DIR = Path(os.environ.get("JUNIPER_ORCH_RUNNER") or Path.home() / ".local" / "share" / "juniper" / "orchestrator" / "runner")
LOG_TAIL = 4000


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
    for key in ("tests", "coverage", "integration", "optional_files"):
        value = spec.get(key, [])
        if not (isinstance(value, list) and all(isinstance(v, str) and v.strip() for v in value)):
            raise ValueError(f"{where}: gates.{key} must be a list of non-empty strings")
    if "regression" in spec and not (isinstance(spec["regression"], str) and spec["regression"].strip()):
        raise ValueError(f"{where}: gates.regression must be a non-empty command")
    if "timeout_seconds" in spec and not (isinstance(spec["timeout_seconds"], int) and not isinstance(spec["timeout_seconds"], bool) and spec["timeout_seconds"] > 0):
        raise ValueError(f"{where}: gates.timeout_seconds must be a positive integer")
    return spec


def _git(checkout: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(checkout), *args], capture_output=True, text=True, check=True).stdout


def _parent(checkout: Path, rel: str) -> tuple[int, str]:
    """A descriptor for `rel`'s directory, opened a component at a time without following a symlink, and its name."""
    parts = Path(rel).parts
    fd = os.open(checkout, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in parts[:-1]:
            fd, old = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd), fd
            os.close(old)
    except OSError:
        os.close(fd)
        raise
    return fd, parts[-1]


def _read(checkout: Path, rel: str) -> tuple[int, bytes] | None:
    """`rel`'s mode and bytes, None when it is absent; OSError when it, or a directory on its path, is not real.
    O_NONBLOCK opens a FIFO without waiting for a writer, so the regular-file check refuses it instead of blocking."""
    try:
        parent, name = _parent(checkout, rel)
    except FileNotFoundError:
        return None
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    except FileNotFoundError:
        return None
    finally:
        os.close(parent)
    with os.fdopen(fd, "rb") as fh:
        mode = os.fstat(fh.fileno()).st_mode
        if not stat.S_ISREG(mode):
            raise OSError(f"{rel} is not a regular file")
        return stat.S_IMODE(mode), fh.read()


def _write(checkout: Path, rel: str, saved: tuple[int, bytes]) -> None:
    """Put `saved` (mode, bytes) back at `rel`, replacing a symlink there rather than writing through it. A file
    created here gets the saved mode, less the umask; O_NONBLOCK makes a FIFO fail to open (ENXIO), not block."""
    mode, content = saved
    parent, name = _parent(checkout, rel)
    try:
        try:
            fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW | os.O_NONBLOCK, mode, dir_fd=parent)
        except OSError:
            if not stat.S_ISLNK(os.stat(name, dir_fd=parent, follow_symlinks=False).st_mode):
                raise
            os.unlink(name, dir_fd=parent)
            fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode, dir_fd=parent)
    finally:
        os.close(parent)
    with os.fdopen(fd, "wb") as fh:
        fh.write(content)


def _remove(checkout: Path, rel: str) -> None:
    """Remove `rel` if it is there; never through a symlinked directory."""
    try:
        parent, name = _parent(checkout, rel)
    except FileNotFoundError:
        return
    try:
        os.unlink(name, dir_fd=parent)
    except FileNotFoundError:
        pass  # already absent: nothing to remove
    finally:
        os.close(parent)


def changed_files(checkout: Path, base: str) -> list[str]:
    """Stage everything and list the paths that differ from `base` (new, modified and deleted)."""
    _git(checkout, "add", "-A")
    return [p for p in _git(checkout, "diff", "--cached", "--name-only", base).splitlines() if p]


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


def _covers(entry: str, path: str) -> bool:
    return path == entry or (entry.endswith("/") and path.startswith(entry))


def scope(task, spec, files) -> dict:
    optional = list(spec.get("optional_files", []))
    wanted = [f for f in task.get("files") or [] if f not in optional]
    if not wanted and not optional:
        return verdict("skip", "the task names no file")
    untouched = [f for f in wanted if not any(_covers(f, c) for c in files)]
    edited = [c for c in files if any(_covers(f, c) for f in optional)]
    problems = []
    if untouched:
        problems.append(f"the attempt left {len(untouched)} of the task's {len(wanted)} file(s) unchanged: {', '.join(untouched)}; the task needs a change to each")
    if edited:
        problems.append(f"the attempt changed {len(edited)} file(s) the task only reads: {', '.join(edited)}; leave each exactly as it is")
    if problems:
        return verdict("fail", "; ".join(problems))
    return verdict("pass", f"every one of the task's {len(wanted)} file(s) changed" + (f", and none of the {len(optional)} it only reads" if optional else ""))


def p3(checkout, files, runner, tools, timeout) -> dict:
    present = [f for f in files if (Path(checkout) / f).exists()]
    if not present:
        return verdict("skip", "no changed file left to check")
    # pre-commit's check-merge-conflict looks only while a merge is in progress, so it passes these (measured
    # 2026-12-17 on a local model's merged edit blocks). Lines added with a conflict marker fail P3 here.
    added = [line[1:] for line in _git(checkout, "diff", "--cached", "-U0").splitlines() if line.startswith("+") and not line.startswith("+++")]
    markers = [line for line in added if re.match(r"(<<<<<<<|>>>>>>>)( |$)", line)]
    if markers:
        return verdict("fail", f"{len(markers)} added line(s) start with a conflict marker", "\n".join(markers[:5]))
    before = _git(checkout, "diff", "--binary")
    result = runner(checkout, [*tools["pre_commit"], "run", "--files", *present], timeout)
    rewritten = _git(checkout, "diff", "--binary") != before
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
        data = sandbox.real_dir(Path(checkout), "tmp", "gates")
    except sandbox.SandboxError as exc:
        return verdict("fail", str(exc))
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
    on_attempt = runner(checkout, ["sh", "-c", command], timeout)
    logs = [_log(on_attempt)]
    try:
        saved = {f: _read(checkout, f) for f in code}
    except OSError as exc:
        return verdict("fail", f"a changed file is not a real file after the attempt's run: {exc}", "\n".join(logs))
    try:
        for f in code:
            existed = subprocess.run(["git", "-C", str(checkout), "cat-file", "-e", f"{base}:{f}"], capture_output=True).returncode == 0
            if existed:
                _git(checkout, "checkout", base, "--", f)
            else:
                _remove(checkout, f)
        on_base = runner(checkout, ["sh", "-c", command], timeout)
        logs.append(_log(on_base))
    finally:
        for f, content in saved.items():
            if content is not None:
                _write(checkout, f, content)
            else:
                _remove(checkout, f)  # the attempt deleted it; the base check put it back
        _git(checkout, "add", "-A")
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
    """Return {"passed", "changed", "gates": {"scope", "P3".."P7": verdict}}. An empty change fails."""
    tools = tools or default_tools()
    spec = check_spec(task.get("gates") or {}, "task")
    timeout = spec.get("timeout_seconds", 600)
    files = changed_files(checkout, base)
    if not files:
        return {"passed": False, "changed": [], "gates": {}, "reason": "the attempt changed nothing"}
    floor = cfg["gates"]["coverage"]["changed_lines_floor_percent"]
    gates = {
        "scope": scope(task, spec, files),
        "P3": p3(checkout, files, runner, tools, timeout),
        "P4": p4(checkout, task, spec, runner, timeout),
        "P5": p5(checkout, files, base, spec, floor, runner, tools, timeout),
        "P6": p6(checkout, files, base, spec, runner, timeout),
        "P7": p7(checkout, spec, runner, timeout),
    }
    return {"passed": all(g["status"] != "fail" for g in gates.values()), "changed": files, "gates": gates}
