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
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

GATE_KEYS = {"tests", "coverage", "regression", "integration", "timeout_seconds"}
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
    return subprocess.run(["git", "-C", str(checkout), *args], capture_output=True, text=True, check=True).stdout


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
    data = Path(checkout) / "tmp" / "gates"
    data.mkdir(parents=True, exist_ok=True)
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
    saved = {f: (Path(checkout) / f).read_bytes() if (Path(checkout) / f).exists() else None for f in code}
    try:
        for f in code:
            existed = subprocess.run(["git", "-C", str(checkout), "cat-file", "-e", f"{base}:{f}"], capture_output=True).returncode == 0
            if existed:
                _git(checkout, "checkout", base, "--", f)
            elif (Path(checkout) / f).exists():
                (Path(checkout) / f).unlink()
        on_base = runner(checkout, ["sh", "-c", command], timeout)
        logs.append(_log(on_base))
    finally:
        for f, content in saved.items():
            if content is not None:
                (Path(checkout) / f).write_bytes(content)
            elif (Path(checkout) / f).exists():
                (Path(checkout) / f).unlink()  # the attempt deleted it; the base check put it back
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
