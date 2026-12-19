#!/usr/bin/env python3
"""
Mutation check for juniper-ml#2947's cleanup and juniper-ml#2763's process groups: does each test (or the leak census) fail when the code is wrong?

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-13
Status: ad-hoc -- verification (the mutation evidence for juniper-ml#2947's fix)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-ml#2947; juniper-ml#2763; tests/process_cleanup.py; tests/test_experiment_stack_script.py;
         util/experiment_stack.bash; util/ad-hoc/2026-12-12_stack_test_leak_census.py

Updated 2026-12-19 for juniper-ml#2763 (owner ruling S-Q1): the launcher now starts each service with ``setsid`` and its
teardown signals ``kill -- -PGID``. The old M1 and M2 mutated the launcher's group in ``_run_own_group``, which no
longer holds a service, so they could not fail; they are replaced by L1 to L11 (the launcher) and C1 (the cleanup of
the groups the launcher records), and C0, which must PASS, shows that cleanup catching what a broken teardown leaves.

SAFETY. The first draft of this fix, ``kill_by_env``, was mutation-tested in place on 2026-12-12: a mutant that
disabled its malformed-entry guard met a test that handed it ``""``, matched every process the user owned, and
SIGKILLed the whole desktop session -- twice, and each time the shell's ``trap restore`` died with it, leaving the
mutant in the checkout. This script is built so that neither can happen again:

* The cleanup mutants (M3 to M10, C1) make it do LESS (or break a pure check that signals nothing).
  ``kill_group``'s one kill is ``os.killpg`` on a group a test made, and no mutant here changes its argument. The
  refused values reach only ``group_kill_refusal``; the one refused value ``kill_group`` is handed is a negative id,
  which ``killpg`` rejects (EINVAL) without signaling anything.
* Some launcher mutants WIDEN what teardown signals (L2 signals a group whose leader is gone; L3 to L5 admit a
  leader or group that should not verify), and every control and mutant runs the launcher's teardown. So the script
  runs only inside a private PID namespace with its own ``/proc``: ``sandbox_refusal`` refuses (exit 2) unless
  ``/proc/self`` names this process, ``/proc/1/comm`` is ``bwrap`` and ``/proc`` lists at most a handful of pids.
  Run it as ``bwrap --ro-bind / / --dev /dev --proc /proc --unshare-all --die-with-parent --bind <checkout-tmp>
  <checkout-tmp> --clearenv --setenv PATH … --setenv HOME … --setenv TMPDIR <checkout-tmp>/<run> --chdir <checkout>
  -- setsid python3 …``, where ``<checkout-tmp>`` is the ``tmp`` directory of a worktree, never the primary checkout. (``setsid``: under ``--unshare-pid`` the
  runner's group is outside the namespace, ``os.getpgrp()`` reads 0, and TestKillGroup's "another namespace's
  /proc" case, which stands in group 0, would pass for the wrong reason.)
* Mutants are applied to a COPY of ``tests/`` and ``util/`` in a fresh directory under this checkout's ``tmp/``,
  never to the checkout itself, so a crash leaves no mutant behind. The copy is removed at the end.
* Linux only, and only where ``killpg`` refuses a negative id. M6 switches the check off, and the suite then hands
  ``kill_group`` the id ``-4242``. glibc's ``killpg`` answers EINVAL for a negative id without signaling; FreeBSD's
  and Apple's (``compat-43/killpg.c``) compute ``kill(-pgid, sig)``, which would SIGKILL process 4242. So the script
  refuses (exit 2) on any other platform, and on Linux it first probes ``killpg(-4242, 0)``: signal 0 delivers
  nothing, and anything but EINVAL is a refusal too.

Each mutant names the check that should catch it: a unittest target (KILLED when it fails), or the leak census on a
class (KILLED when it reports a leaked directory or a live process). A control run with no mutation must pass first.
The census only reports, so the ``sleep 60`` processes C1 leaks are left to exit on their own within a minute, or with
the sandbox; nothing here kills them.

Usage::

    python3 util/ad-hoc/2026-12-13_kill_group_mutation_check.py --out tmp/kill_group_mutants.json

Exit 0 when every control passes and every mutant is KILLED, 1 otherwise, 2 when this host or process must not run
the mutants. A control that fails is read before any mutant: a mutant's KILLED means nothing against a failing check.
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
LAUNCHER = "util/experiment_stack.bash"
CENSUS = "util/ad-hoc/2026-12-12_stack_test_leak_census.py"
T = "tests.test_experiment_stack_script."
# The negative id TestKillGroup.test_kill_group_refuses_before_signaling hands kill_group, which M6 lets through.
NEGATIVE_ID = -4242

# The launcher's teardown signals no group and claims success (L1): it also deletes the leader record, so only a test
# can catch it. Teardown that signals no group but keeps the record (reports the service not stopped) leaves the
# group to the suite's recorded-group cleanup (C0 passes with that cleanup, C1 leaks without it). The cleanup
# reads records the launcher leaves; a teardown that falsely reports success and removes them is beyond it.
NO_GROUP_TEARDOWN = (LAUNCHER, '    log "Stopping ${label}: process group ${leader} (its verified leader) with SIGTERM"\n', "    return 0\n")
NO_GROUP_TEARDOWN_KEEPS_RECORD = (LAUNCHER, '    log "Stopping ${label}: process group ${leader} (its verified leader) with SIGTERM"\n', "    return 1\n")
NO_RECORDED_GROUP_CLEANUP = (SUITE, "                case.addCleanup(kill_group, int(text))\n", "                pass\n")

# (label, edits, check, expect). edits is a list of (file, old, new), each old occurring once. check is
# ("unittest", target) or ("census", target). expect is "killed" for a mutant, "passes" for a mutated control.
MUTANTS = [
    ("C0 control: teardown signals no group and keeps its record; the recorded-group cleanup catches it", [NO_GROUP_TEARDOWN_KEEPS_RECORD], ("census", T + "TestDoUpFailClosedTeardown"), "passes"),
    ("C1 teardown signals no group and keeps its record, and no recorded-group cleanup", [NO_GROUP_TEARDOWN_KEEPS_RECORD, NO_RECORDED_GROUP_CLEANUP], ("census", T + "TestDoUpFailClosedTeardown"), "killed"),
    ("L1 teardown signals no group", [NO_GROUP_TEARDOWN], ("unittest", T + "TestListenerOwnership"), "killed"),
    (
        "L2 a group whose leader is gone is signalled",
        [(LAUNCHER, '    if ! kill -0 "${leader}" 2>/dev/null || [[ "${owner}" != "$(id -u)" ]] || ! leads_own_group "${leader}" "${started}" || ! pid_is_this_runs "${leader}"; then\n', "    if false; then\n")],
        ("unittest", T + "TestListenerOwnership"),
        "killed",
    ),
    (
        "L3 the leader's start time is not checked",
        [(LAUNCHER, '    [[ "${fields[2]:-}" == "${pid}" && "${fields[3]:-}" == "${pid}" && "${fields[19]:-}" == "${start}" ]]\n', '    [[ "${fields[2]:-}" == "${pid}" && "${fields[3]:-}" == "${pid}" ]]\n')],
        ("unittest", T + "TestListenerOwnership"),
        "killed",
    ),
    (
        "L4 the leader's run identity is not checked",
        [(LAUNCHER, ' || ! leads_own_group "${leader}" "${started}" || ! pid_is_this_runs "${leader}"; then\n', ' || ! leads_own_group "${leader}" "${started}"; then\n')],
        ("unittest", T + "TestListenerOwnership"),
        "killed",
    ),
    (
        "L5 the bash refusal admits an ancestor's group",
        [(LAUNCHER, '            GROUP_REFUSAL="${pgid} is the process group of this launcher or of one of its ancestors"\n            return 0\n', "            :\n")],
        ("unittest", T + "TestGroupKillRefusedBash"),
        "killed",
    ),
    (
        "L6 the bash refusal trusts a /proc that does not show this shell",
        [(LAUNCHER, '    if [[ "${stat%% *}" != "${BASHPID}" || "${stat}" != *") "* ]]; then\n', '    if [[ "${stat}" != *") "* ]] && false; then\n')],
        ("unittest", T + "TestGroupKillRefusedBash"),
        "killed",
    ),
    (
        "L7 no runtime setsid check",
        [(LAUNCHER, '    if leads_own_group "${pid}" "${start}"; then\n        log "${svc}: launch pid ${pid} leads its own session and process group"\n', '    if true; then\n        log "${svc}: launch pid ${pid} leads its own session and process group"\n')],
        ("unittest", T + "TestDataUpLive"),
        "killed",
    ),
    (
        "L8 data launched without setsid",
        [(LAUNCHER, '            exec setsid nohup env "${gil_env[@]}" "${python_bin}" -m juniper_data', '            exec nohup env "${gil_env[@]}" "${python_bin}" -m juniper_data')],
        ("unittest", T + "TestDataUpLive"),
        "killed",
    ),
    (
        "L9 a service with nothing found is listed as stopped",
        [(LAUNCHER, "            2) ;;\n", '            2) stopped+=("\\"${svc}\\"") ;;\n')],
        ("unittest", T + "TestListenerOwnership"),
        "killed",
    ),
    (
        "L10 bridge_down ignores a relay's group",
        [(LAUNCHER, '        if [[ -f "${RUN_DIR}/relays/${svc}.group" ]]; then\n', "        if false; then\n")],
        ("unittest", T + "TestListenerOwnership"),
        "killed",
    ),
    (
        "L11 the leader is recorded only after the health gate",
        [
            (LAUNCHER, '    record_group_leader "juniper-data" "$!"\n', '    leader_pid="$!"\n'),
            (LAUNCHER, '    verify_group_leader "juniper-data" || return 1\n', '    record_group_leader "juniper-data" "${leader_pid}"\n    verify_group_leader "juniper-data" || return 1\n'),
        ],
        ("unittest", T + "TestListenerPidRule"),
        "killed",
    ),
    ("M3 kill only the leader pid", [(CLEANUP, "        os.killpg(pgid, signal.SIGKILL)\n", "        os.kill(pgid, signal.SIGKILL)\n")], ("unittest", T + "TestKillGroup"), "killed"),
    ("M4 check admits pgid 1", [(CLEANUP, "    if pgid <= 1:\n", "    if pgid < 1:\n")], ("unittest", T + "TestKillGroup"), "killed"),
    ("M5 check admits an ancestor's group", [(CLEANUP, "    if pgid in ancestor_groups():\n", "    if False:\n")], ("unittest", T + "TestKillGroup"), "killed"),
    ("M6 kill_group skips the check", [(CLEANUP, "    reason = group_kill_refusal(pgid)\n", "    reason = None\n")], ("unittest", T + "TestKillGroup"), "killed"),
    ("M7 kill_group does not wait", [(CLEANUP, "    for _ in range(40):\n        if not group_members(pgid):\n            return\n        time.sleep(0.05)\n", "    return\n")], ("unittest", T + "TestKillGroup"), "killed"),
    ("M8 TestHealthGateLiveness dirs not removed", [(SUITE, "        self.addCleanup(shutil.rmtree, tmp, True)\n        return Path(tmp)\n", "        return Path(tmp)\n")], ("census", T + "TestHealthGateLiveness"), "killed"),
    ("M9 check trusts a /proc that does not show this process", [(CLEANUP, "    if own is None or own[2] != os.getpgrp():\n", "    if False:\n")], ("unittest", T + "TestKillGroup"), "killed"),
    ("M10 check reads its own group but does not compare it", [(CLEANUP, "    if own is None or own[2] != os.getpgrp():\n", "    if own is None:\n")], ("unittest", T + "TestKillGroup"), "killed"),
]


# At most this many pids in /proc: the sandbox's init (bwrap), setsid's python and its children, nothing of the host's.
SANDBOX_MAX_PIDS = 20


def sandbox_refusal(proc: Path = Path("/proc")) -> "str | None":
    """Why this process is not in a private PID namespace with its own ``proc`` mount, or ``None`` when it is.

    Comparing ``/proc/self/ns/pid`` with the host's would show only that the namespace is not the host's, not that
    ``/proc`` is private; these three facts are read from the ``/proc`` this script would act through.
    """
    try:
        self_pid = os.readlink(proc / "self")
    except OSError as exc:
        return f"{proc}/self is unreadable ({exc.strerror})"
    if self_pid != str(os.getpid()):
        return f"{proc}/self names pid {self_pid}, not this process ({os.getpid()}): this /proc is not this PID namespace's"
    try:
        init = (proc / "1" / "comm").read_text().strip()
    except OSError as exc:
        return f"{proc}/1/comm is unreadable ({exc.strerror})"
    if init != "bwrap":
        return f"pid 1 is {init!r}, not bwrap: this is not the private sandbox"
    pids = [entry for entry in proc.iterdir() if entry.name.isdigit()]
    if len(pids) > SANDBOX_MAX_PIDS:
        return f"{proc} lists {len(pids)} pids, more than the sandbox's {SANDBOX_MAX_PIDS}"
    return None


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


def all_refusals() -> "str | None":
    """The host's refusal, then the sandbox's: ``main`` runs nothing unless both are ``None``."""
    return host_refusal() or sandbox_refusal()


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
    refusal = all_refusals()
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
        pristine = {name: (REPO / name).read_text() for name in (CLEANUP, SUITE, LAUNCHER)}
        control_checks = [
            ("unittest", T + "TestKillGroup"),
            ("census", T + "TestDoUpFailClosedTeardown"),
            ("census", T + "TestHealthGateLiveness"),
            ("unittest", T + "TestListenerOwnership"),
            ("unittest", T + "TestGroupKillRefusedBash"),
            ("unittest", T + "TestDataUpLive"),
            ("unittest", T + "TestListenerPidRule"),
        ]
        for check in control_checks:
            passed, detail = run_check(sandbox, check, env)
            results.append({"label": "control", "check": list(check), "passed": passed, "verdict": "OK" if passed else "CONTROL FAILED", "detail": detail})
            print(f"control {check[1]}: {'OK' if passed else 'FAILED'} -- {detail}", flush=True)
        for label, edits, check, expect in MUTANTS:
            texts = dict(pristine)
            for name, old, new in edits:
                if texts[name].count(old) != 1:
                    raise SystemExit(f"{label}: the text to mutate occurs {texts[name].count(old)} times in {name}, not once")
                texts[name] = texts[name].replace(old, new)
            for name, text in texts.items():
                (sandbox / name).write_text(text)
            passed, detail = run_check(sandbox, check, env)
            if expect == "passes":
                verdict = "OK" if passed else "CONTROL FAILED"
            else:
                verdict = "SURVIVED" if passed else "KILLED"
            results.append({"label": label, "files": sorted({name for name, _old, _new in edits}), "check": list(check), "expect": expect, "passed": passed, "verdict": verdict, "detail": detail})
            print(f"{label}: {verdict} -- {detail}", flush=True)
    finally:
        shutil.rmtree(sandbox, ignore_errors=True)
    if args.out:
        args.out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    controls_ok = all(r["passed"] for r in results if r["label"] == "control" or r.get("expect") == "passes")
    all_killed = all(r["verdict"] == "KILLED" for r in results if r.get("expect") == "killed")
    return 0 if controls_ok and all_killed else 1


if __name__ == "__main__":
    sys.exit(main())
