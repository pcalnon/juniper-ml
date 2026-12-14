#!/usr/bin/env python3
"""
Mutation check for juniper-ml#2947's cleanup: does each test (or the leak census) fail when the code does LESS?

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-13
Status: ad-hoc -- verification (the mutation evidence for juniper-ml#2947's fix)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-ml#2947; tests/process_cleanup.py; tests/test_experiment_stack_script.py;
         util/ad-hoc/2026-12-12_stack_test_leak_census.py

SAFETY. The first draft of this fix, ``kill_by_env``, was mutation-tested in place on 2026-12-12: a mutant that
disabled its malformed-entry guard met a test that handed it ``""``, matched every process the user owned, and
SIGKILLed the whole desktop session -- twice, and each time the shell's ``trap restore`` died with it, leaving the
mutant in the checkout. This script is built so that neither can happen again:

* Every mutant makes the cleanup do LESS (or breaks a pure check that signals nothing). None can widen what is
  signaled: ``kill_group``'s one kill is ``os.killpg`` on a group a test made, and no mutant here changes its
  argument. The refused values reach only ``group_kill_refusal``; the one refused value ``kill_group`` is handed
  is a negative id, which ``killpg`` rejects (EINVAL) without signaling anything.
* Mutants are applied to a COPY of ``tests/`` and ``util/`` in a fresh directory under this checkout's ``tmp/``,
  never to the checkout itself, so a crash leaves no mutant behind. The copy is removed at the end.
* Linux only, and only where ``killpg`` refuses a negative id. M6 switches the check off, and the suite then hands
  ``kill_group`` the id ``-4242``. glibc's ``killpg`` answers EINVAL for a negative id without signaling; FreeBSD's
  and Apple's (``compat-43/killpg.c``) compute ``kill(-pgid, sig)``, which would SIGKILL process 4242. So the script
  refuses (exit 2) on any other platform, and on Linux it first probes ``killpg(-4242, 0)``: signal 0 delivers
  nothing, and anything but EINVAL is a refusal too.

Each mutant names the check that should catch it: a unittest target (KILLED when it fails), or the leak census on a
class (KILLED when it reports a leaked directory or a live process). A control run with no mutation must pass first.
The census only reports, so the three ``sleep 60`` processes each of M1 and M2 leaks are left to exit on their own,
within a minute; nothing here kills them.

Usage::

    python3 util/ad-hoc/2026-12-13_kill_group_mutation_check.py --out tmp/kill_group_mutants.json

Exit 0 when the control passes and every mutant is KILLED, 1 otherwise, 2 when this host must not run the mutants.
"""

from __future__ import annotations

import argparse
import errno
import json
import os
import shutil
import subprocess  # nosec B404 - runs python3 -m unittest and the census only
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CLEANUP = "tests/process_cleanup.py"
SUITE = "tests/test_experiment_stack_script.py"
CENSUS = "util/ad-hoc/2026-12-12_stack_test_leak_census.py"
T = "tests.test_experiment_stack_script."
# The negative id TestKillGroup.test_kill_group_refuses_before_signaling hands kill_group, which M6 lets through.
NEGATIVE_ID = -4242

# (label, file, old, new, check). check is ("unittest", target) or ("census", target).
MUTANTS = [
    (
        "M1 launcher not a group leader",
        SUITE,
        "text=True, env=env, start_new_session=True)\n    case.addCleanup(kill_group, proc.pid)",
        "text=True, env=env)\n    case.addCleanup(kill_group, proc.pid)",
        ("census", T + "TestDoUpFailClosedTeardown"),
    ),
    (
        "M2 no group-kill cleanup",
        SUITE,
        "    case.addCleanup(kill_group, proc.pid)\n",
        "",
        ("census", T + "TestDoUpFailClosedTeardown"),
    ),
    (
        "M3 kill only the leader pid",
        CLEANUP,
        "        os.killpg(pgid, signal.SIGKILL)\n",
        "        os.kill(pgid, signal.SIGKILL)\n",
        ("unittest", T + "TestKillGroup"),
    ),
    (
        "M4 check admits pgid 1",
        CLEANUP,
        "    if pgid <= 1:\n",
        "    if pgid < 1:\n",
        ("unittest", T + "TestKillGroup"),
    ),
    (
        "M5 check admits an ancestor's group",
        CLEANUP,
        "    if pgid in ancestor_groups():\n",
        "    if False:\n",
        ("unittest", T + "TestKillGroup"),
    ),
    (
        "M6 kill_group skips the check",
        CLEANUP,
        "    reason = group_kill_refusal(pgid)\n",
        "    reason = None\n",
        ("unittest", T + "TestKillGroup"),
    ),
    (
        "M7 kill_group does not wait",
        CLEANUP,
        "    for _ in range(40):\n        if not group_members(pgid):\n            return\n        time.sleep(0.05)\n",
        "    return\n",
        ("unittest", T + "TestKillGroup"),
    ),
    (
        "M8 TestHealthGateLiveness dirs not removed",
        SUITE,
        "        self.addCleanup(shutil.rmtree, tmp, True)\n        return Path(tmp)\n",
        "        return Path(tmp)\n",
        ("census", T + "TestHealthGateLiveness"),
    ),
    (
        "M9 check trusts a /proc that does not show this process",
        CLEANUP,
        "    if own is None or own[2] != os.getpgrp():\n",
        "    if False:\n",
        ("unittest", T + "TestKillGroup"),
    ),
    (
        "M10 check reads its own group but does not compare it",
        CLEANUP,
        "    if own is None or own[2] != os.getpgrp():\n",
        "    if own is None:\n",
        ("unittest", T + "TestKillGroup"),
    ),
]


def host_refusal() -> "str | None":
    """Why this host must not run the mutants, or ``None`` when it may (see SAFETY in the module docstring)."""
    if not sys.platform.startswith("linux"):
        return f"Linux only (sys.platform is {sys.platform!r}): there killpg({NEGATIVE_ID}) may signal process {-NEGATIVE_ID}"
    try:
        # Signal 0 delivers nothing, whatever this libc does with a negative id.
        os.killpg(NEGATIVE_ID, 0)
    except OSError as exc:
        if exc.errno == errno.EINVAL:
            return None
        return f"killpg({NEGATIVE_ID}, 0) failed with {errno.errorcode.get(exc.errno, exc.errno)}, not EINVAL: this libc may not refuse a negative id"
    return f"killpg({NEGATIVE_ID}, 0) succeeded: this libc turns a negative id into a process id"


def run_check(sandbox: Path, check: "tuple[str, str]", env: "dict[str, str]") -> "tuple[bool, str]":
    """Run one check in the sandbox; return (passed, detail)."""
    # Never let a check read bytecode cached from another variant: two mutants of one file can have the same size,
    # and a rewrite within the same second then matches the older .pyc's (mtime, size) stamp. The first version of
    # this script reported M5's verdict as M6's that way. ``env`` also carries PYTHONDONTWRITEBYTECODE=1.
    for cache in sorted(sandbox.rglob("__pycache__")):
        shutil.rmtree(cache, ignore_errors=True)
    kind, target = check
    if kind == "unittest":
        result = subprocess.run(  # nosec B603 - fixed argv
            [sys.executable, "-m", "unittest", target], cwd=sandbox, env=env, capture_output=True, text=True, timeout=600, check=False
        )
        last = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else ""
        return result.returncode == 0, f"rc={result.returncode} {last}"
    out = sandbox / "tmp" / "census.json"
    result = subprocess.run(  # nosec B603 - fixed argv
        [sys.executable, str(sandbox / CENSUS), "--out", str(out), target], cwd=sandbox, env=env, capture_output=True, text=True, timeout=900, check=False
    )
    records = json.loads(out.read_text()) if out.exists() else []
    leaks = sum(len(r["leaked_dirs"]) + len(r["live_processes"]) for r in records)
    passed = result.returncode == 0 and bool(records) and leaks == 0
    return passed, f"rc={result.returncode} " + result.stdout.strip().replace("\n", " | ")


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("--out", type=Path, help="write the results here as JSON")
    args = parser.parse_args(argv)
    refusal = host_refusal()
    if refusal is not None:
        print(f"refusing to run the mutants: {refusal}", file=sys.stderr)
        return 2
    (REPO / "tmp").mkdir(exist_ok=True)
    sandbox = Path(tempfile.mkdtemp(prefix="kill-group-mutants-", dir=REPO / "tmp"))
    env = dict(os.environ)
    # A directory inside a checkout makes git, run under it, find the enclosing repository (AGENTS.md § Temporary files).
    ceilings = [part for part in env.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if part]
    env["GIT_CEILING_DIRECTORIES"] = os.pathsep.join([str(sandbox), *ceilings])
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    results = []
    try:
        for part in ("tests", "util"):
            shutil.copytree(REPO / part, sandbox / part, ignore=shutil.ignore_patterns("__pycache__"))
        pristine = {name: (REPO / name).read_text() for name in (CLEANUP, SUITE)}
        control_checks = [("unittest", T + "TestKillGroup"), ("census", T + "TestDoUpFailClosedTeardown"), ("census", T + "TestHealthGateLiveness")]
        for check in control_checks:
            passed, detail = run_check(sandbox, check, env)
            results.append({"label": "control", "check": list(check), "passed": passed, "verdict": "OK" if passed else "CONTROL FAILED", "detail": detail})
            print(f"control {check[1]}: {'OK' if passed else 'FAILED'} -- {detail}", flush=True)
        for label, name, old, new, check in MUTANTS:
            for other, text in pristine.items():
                (sandbox / other).write_text(text)
            text = pristine[name]
            if text.count(old) != 1:
                raise SystemExit(f"{label}: the text to mutate occurs {text.count(old)} times in {name}, not once")
            (sandbox / name).write_text(text.replace(old, new))
            passed, detail = run_check(sandbox, check, env)
            verdict = "SURVIVED" if passed else "KILLED"
            results.append({"label": label, "file": name, "check": list(check), "passed": passed, "verdict": verdict, "detail": detail})
            print(f"{label}: {verdict} -- {detail}", flush=True)
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)
    if args.out:
        args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    controls_ok = all(r["passed"] for r in results if r["label"] == "control")
    all_killed = all(r["verdict"] == "KILLED" for r in results if r["label"] != "control")
    return 0 if controls_ok and all_killed else 1


if __name__ == "__main__":
    sys.exit(main())
