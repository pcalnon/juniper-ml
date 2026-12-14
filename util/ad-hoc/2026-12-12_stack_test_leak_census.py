#!/usr/bin/env python3
"""
Count what a launcher test class leaves behind: temp directories, and processes still running after it ends.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-12
Status: ad-hoc -- investigation (the before-and-after counts of juniper-ml#2947)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: juniper-ml#2947; tests/test_experiment_stack_script.py; tests/process_cleanup.py

Each TARGET (a unittest name, e.g. ``tests.test_experiment_stack_script.TestHealthGateLiveness``) runs in its own
``python3 -m unittest`` child whose ``TMPDIR`` is a fresh, empty directory made for that run alone. ``tempfile``
follows ``TMPDIR``, so every directory the target makes and does not remove is left in it; and every process the
target starts inherits ``TMPDIR``, so a process still running when the child exits is found by that one environment
entry, however it was reparented. ``--settle`` seconds after the child exits, the census lists both:

* ``leaked_dirs``: the entries left in the run's ``TMPDIR``;
* ``live_processes``: this user's processes whose environment holds ``TMPDIR=<that directory>`` (pid, age, cmdline).

Then it removes the directory, unless ``--keep``. It never signals a process. A process it lists is left running for
whoever runs the census to judge; a stub's ``sleep 60`` exits on its own within the minute.

REPORT ONLY, by rule. Finding these processes means scanning every process of this user for a marker, and
``tests/process_cleanup.py`` forbids a cleanup of that shape: the first draft of juniper-ml#2947's fix killed by such a
scan, and a mutant of it SIGKILLed every process the user owned, twice. This census SIGKILLed its matches too when it
landed (juniper-ml#2954), guarded only by the entry check in ``processes_with_env``; it now lists them and nothing more.

Linux only: it reads ``/proc/<pid>/environ``.

Usage::

    python3 util/ad-hoc/2026-12-12_stack_test_leak_census.py --out tmp/census.json \\
        tests.test_experiment_stack_script.TestHealthGateLiveness \\
        tests.test_experiment_stack_script.TestDoUpFailClosedTeardown

Exit 0 when every target ran (whatever it leaked), 1 when a target's tests failed, 2 on bad arguments or on a host
other than Linux.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess  # nosec B404 - runs python3 -m unittest only
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def processes_with_env(entry: bytes) -> "list[dict[str, object]]":
    """This user's processes whose environment holds ``entry`` exactly (e.g. ``b"TMPDIR=/x/y"``).

    An ``environ`` file ends in a NUL, so splitting it yields an empty last item: an empty ``entry`` would
    match every process. ``census`` only lists what this returns, but a match that broad is no census of one
    run, and this function once chose what the census SIGKILLed (see ``tests/process_cleanup.py`` on why a
    broad match is never tolerable there). Empty items are therefore dropped, and an entry without both a
    name and a value is refused.
    """
    name, sep, value = entry.partition(b"=")
    if not sep or not name or not value:
        raise ValueError(f"processes_with_env needs NAME=value, not {entry!r}")
    uid = os.getuid()
    me = os.getpid()
    found = []
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit() or int(proc.name) == me:
            continue
        try:
            if proc.stat().st_uid != uid:
                continue
            if entry not in [item for item in (proc / "environ").read_bytes().split(b"\0") if item]:
                continue
            cmdline = (proc / "cmdline").read_bytes().replace(b"\0", b" ").decode("utf-8", "replace").strip()
            started = proc.stat().st_mtime
        except OSError:
            continue
        found.append({"pid": int(proc.name), "age_s": round(time.time() - started, 1), "cmdline": cmdline})
    return sorted(found, key=lambda item: item["pid"])


def census(target: str, *, settle: float, keep: bool) -> "dict[str, object]":
    (REPO / "tmp").mkdir(exist_ok=True)  # gitignored; absent in a fresh checkout
    run_tmp = Path(tempfile.mkdtemp(prefix="leak-census-", dir=REPO / "tmp"))
    env = dict(os.environ)
    env["TMPDIR"] = str(run_tmp)
    # A temp dir inside a checkout makes git, run under it, find the enclosing repository (AGENTS.md § Temporary files).
    ceilings = [part for part in env.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if part]
    env["GIT_CEILING_DIRECTORIES"] = os.pathsep.join([str(run_tmp), *ceilings])
    started = time.time()
    result = subprocess.run(  # nosec B603 - fixed argv
        [sys.executable, "-m", "unittest", target],
        cwd=REPO,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    elapsed = round(time.time() - started, 1)
    time.sleep(settle)
    leaked = sorted(child.name for child in run_tmp.iterdir())
    live = processes_with_env(f"TMPDIR={run_tmp}".encode())
    summary = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else ""
    record = {
        "target": target,
        "returncode": result.returncode,
        "summary": summary,
        "elapsed_s": elapsed,
        "settle_s": settle,
        "leaked_dirs": leaked,
        "live_processes": live,
    }
    if not keep:
        # The directory only: the processes listed in ``live`` are left running (see the module docstring).
        shutil.rmtree(run_tmp, ignore_errors=True)
    return record


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0].strip())
    parser.add_argument("targets", nargs="+", help="unittest names to run, one child each")
    parser.add_argument("--out", type=Path, help="write the records here as JSON")
    parser.add_argument("--settle", type=float, default=2.0, help="seconds to wait after each child exits (default 2)")
    parser.add_argument("--keep", action="store_true", help="leave the run's directory in place (no process is ever signaled)")
    args = parser.parse_args(argv)
    if not sys.platform.startswith("linux"):
        parser.error(f"Linux only: the census reads /proc/<pid>/environ (sys.platform is {sys.platform!r})")
    records = []
    for target in args.targets:
        record = census(target, settle=args.settle, keep=args.keep)
        records.append(record)
        print(f"{target}: rc={record['returncode']} ({record['summary']}) in {record['elapsed_s']} s; leaked dirs {len(record['leaked_dirs'])}; live processes {len(record['live_processes'])}")
        for proc in record["live_processes"]:
            print(f"    pid {proc['pid']} age {proc['age_s']} s: {proc['cmdline']}")
    if args.out:
        args.out.write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")
    return 1 if any(record["returncode"] != 0 for record in records) else 0


if __name__ == "__main__":
    sys.exit(main())
