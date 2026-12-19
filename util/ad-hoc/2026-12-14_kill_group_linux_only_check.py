#!/usr/bin/env python3
"""
Drive the Linux-only guards of juniper-ml#2947's cleanup tools from Linux: the paths a macOS host would take.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-14
Status: ad-hoc -- verification (the juniper-ml#2954 follow-ups: Linux only, a fail-closed check, a report-only census)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-ml#2954; tests/process_cleanup.py; tests/test_experiment_stack_script.py (TestKillGroup);
         util/ad-hoc/2026-12-13_kill_group_mutation_check.py; util/ad-hoc/2026-12-12_stack_test_leak_census.py

No macOS host was at hand, so each guard is driven from Linux. A child process sets ``sys.platform`` to ``"darwin"``
before it imports the code under test. ``os.killpg`` is replaced by fakes that record the call and signal nothing; the
real one is called only through the mutation check's own probe, with signal 0, which delivers nothing.

* C1 ``TestKillGroup`` under ``darwin``: every test is skipped.
* C2 ``TestKillGroup`` on this host: every test runs and passes (C1's control).
* C3 the census under ``darwin``: exit 2, naming Linux, before any target runs.
* C4 the mutation check's ``main`` under ``darwin``: returns 2 before it makes a sandbox or runs a check.
* C5 the mutation check's ``host_refusal``: ``None`` on this host; a refusal when a fake ``killpg(-4242, 0)``
  succeeds, or fails with anything but EINVAL; and the probe only ever sends signal 0. Its ``sandbox_refusal``
  (juniper-ml#2763): ``None`` here, which is why this script now runs inside the mutation check's sandbox, and a
  refusal for a fake ``/proc`` whose ``self`` names another pid, whose pid 1 is not ``bwrap``, or that lists more
  pids than the sandbox holds; ``None`` for a fake that has all three right.
* C6 the census signals nothing: its source names no ``kill``, ``killpg``, ``send_signal`` or ``terminate`` call
  and imports no ``signal``.

Usage (inside the sandbox the mutation check's docstring gives; C2 and C5 need it)::

    python3 util/ad-hoc/2026-12-14_kill_group_linux_only_check.py

Exit 0 when every check holds, 1 otherwise.
"""

from __future__ import annotations

import ast
import errno
import importlib.util
import json
import os
import subprocess  # nosec B404 - runs this interpreter on fixed code only
import sys
import tempfile
from pathlib import Path
from types import ModuleType
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
CENSUS = REPO / "util" / "ad-hoc" / "2026-12-12_stack_test_leak_census.py"
MUTATION = REPO / "util" / "ad-hoc" / "2026-12-13_kill_group_mutation_check.py"
KILL_GROUP_TESTS = "tests.test_experiment_stack_script.TestKillGroup"

RUN_CLASS = """
import json, sys, unittest
if {fake!r}:
    sys.platform = "darwin"
suite = unittest.defaultTestLoader.loadTestsFromName({target!r})
result = unittest.TextTestRunner(verbosity=0).run(suite)
print(json.dumps({{"run": result.testsRun, "skipped": len(result.skipped), "failures": len(result.failures), "errors": len(result.errors)}}))
"""

RUN_CENSUS = """
import runpy, sys
sys.platform = "darwin"
sys.argv = ["census", "tests.no_such_module_for_the_linux_only_check"]
runpy.run_path({path!r}, run_name="__main__")
"""

RUN_MUTATION_MAIN = """
import importlib.util, sys, tempfile
sys.platform = "darwin"
spec = importlib.util.spec_from_file_location("mutation_check", {path!r})
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
def reached(*args, **kwargs):
    raise SystemExit(99)  # past the gate: it let a non-Linux host through
module.run_check = reached
tempfile.mkdtemp = reached
print(module.main([]))
"""


def child(code: str) -> "subprocess.CompletedProcess[str]":
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run([sys.executable, "-c", code], cwd=REPO, env=env, capture_output=True, text=True, timeout=300, check=False)  # nosec B603 - fixed code


def load(path: Path, name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None, path
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def class_counts(fake: bool) -> "dict[str, int]":
    result = child(RUN_CLASS.format(fake=fake, target=KILL_GROUP_TESTS))
    lines = result.stdout.strip().splitlines()
    return json.loads(lines[-1]) if lines else {"run": -1, "skipped": -1, "failures": -1, "errors": -1}


def check_c1() -> "tuple[bool, str]":
    counts = class_counts(fake=True)
    return counts["run"] > 0 and counts["skipped"] == counts["run"] and counts["failures"] == counts["errors"] == 0, str(counts)


def check_c2() -> "tuple[bool, str]":
    counts = class_counts(fake=False)
    return counts["run"] > 0 and counts["skipped"] == counts["failures"] == counts["errors"] == 0, str(counts)


def check_c3() -> "tuple[bool, str]":
    result = child(RUN_CENSUS.format(path=str(CENSUS)))
    last = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else ""
    return result.returncode == 2 and "Linux only" in last, f"rc={result.returncode} {last}"


def check_c4() -> "tuple[bool, str]":
    result = child(RUN_MUTATION_MAIN.format(path=str(MUTATION)))
    detail = f"rc={result.returncode} stdout={result.stdout.strip()!r} stderr={result.stderr.strip()[-160:]!r}"
    return result.returncode == 0 and result.stdout.strip() == "2" and "refusing to run the mutants" in result.stderr, detail


def check_c5() -> "tuple[bool, str]":
    module = load(MUTATION, "mutation_check_c5")
    outcomes = {"this host": module.host_refusal()}
    signals: "list[int]" = []

    def fake(effect: "BaseException | None"):
        def killpg(pgid: int, sig: int) -> None:
            signals.append(sig)
            if effect is not None:
                raise effect

        return killpg

    fakes = {
        "killpg succeeds": fake(None),
        "killpg fails ESRCH": fake(ProcessLookupError(errno.ESRCH, os.strerror(errno.ESRCH))),
        "killpg fails EPERM": fake(PermissionError(errno.EPERM, os.strerror(errno.EPERM))),
        "killpg fails EINVAL": fake(OSError(errno.EINVAL, os.strerror(errno.EINVAL))),
    }
    for label, killpg in fakes.items():
        with mock.patch.object(os, "killpg", killpg):
            outcomes[label] = module.host_refusal()
    expected_none = {"this host", "killpg fails EINVAL"}
    passed = all((outcomes[label] is None) == (label in expected_none) for label in outcomes) and signals == [0] * len(fakes)
    sandbox = {"this sandbox": module.sandbox_refusal()}
    with tempfile.TemporaryDirectory() as tmp:
        for label, self_pid, init, extra_pids in (
            ("a fake with all three right", str(os.getpid()), "bwrap", 0),
            ("self names another pid", str(os.getpid() + 1000), "bwrap", 0),
            ("pid 1 is systemd", str(os.getpid()), "systemd", 0),
            ("the host's pid count", str(os.getpid()), "bwrap", module.SANDBOX_MAX_PIDS + 5),
        ):
            proc = Path(tmp) / label.replace(" ", "-")
            (proc / "1").mkdir(parents=True)
            (proc / "1" / "comm").write_text(init + "\n")
            (proc / "self").symlink_to(self_pid)
            for pid in range(1000, 1000 + extra_pids):
                (proc / str(pid)).mkdir()
            sandbox[label] = module.sandbox_refusal(proc)
    sandbox_none = {"this sandbox", "a fake with all three right"}
    passed = passed and all((sandbox[label] is None) == (label in sandbox_none) for label in sandbox)
    return passed, json.dumps({"outcomes": outcomes, "signals sent by the fakes' callers": signals, "sandbox_refusal": sandbox})


def check_c6() -> "tuple[bool, str]":
    tree = ast.parse(CENSUS.read_text(encoding="utf-8"))
    banned_calls = {"kill", "killpg", "send_signal", "terminate", "pidfd_send_signal"}
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else func.id if isinstance(func, ast.Name) else ""
            if name in banned_calls:
                found.append(f"line {node.lineno}: {name}()")
        elif isinstance(node, ast.Import) and any(alias.name == "signal" for alias in node.names):
            found.append(f"line {node.lineno}: import signal")
        elif isinstance(node, ast.ImportFrom) and node.module == "signal":
            found.append(f"line {node.lineno}: from signal import")
    return not found, "; ".join(found) or "no signaling call or signal import"


def main() -> int:
    checks = {
        "C1 TestKillGroup under darwin: all skipped": check_c1,
        "C2 TestKillGroup on this host: all run and pass": check_c2,
        "C3 census under darwin: exit 2 before any target": check_c3,
        "C4 mutation check main under darwin: 2 before a sandbox": check_c4,
        "C5 mutation check host_refusal: EINVAL only; sandbox_refusal: the private sandbox only": check_c5,
        "C6 census signals nothing": check_c6,
    }
    failed = 0
    for label, check in checks.items():
        try:
            passed, detail = check()
        except Exception as exc:  # a check that cannot run has not held
            passed, detail = False, f"raised {type(exc).__name__}: {exc}"
        failed += not passed
        print(f"{'PASS' if passed else 'FAIL'} {label} -- {detail}", flush=True)
    print(f"{len(checks) - failed} of {len(checks)} checks hold")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
