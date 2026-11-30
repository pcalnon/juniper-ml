#!/usr/bin/env python3
"""
Mutation check for ruling 50's fix: does each fixed site of WorkerCoordinator have a test that fails without it?

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 19)
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- provenance for the ruling-50 pull request (juniper-service-core's round-boundary fix)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md (section 8, ruling 50);
         juniper-service-core/juniper_service_core/workers/coordinator.py; juniper-service-core/tests/test_coordinator_round_boundary.py;
         util/ad-hoc/2026-11-29_flood4_s19_coordinator_stale_round_probe.py (the probe the tests come from)

Why
---
A test file that passes with the fix proves nothing about the fix unless each part of it is needed for some test to
pass. Each mutant below re-breaks one fixed site by an exact, once-only text replacement; the round-boundary suite
must then fail. A mutant that survives names a site no test pins.

What it does
------------
Records the sha256 of ``coordinator.py``, then for each mutant writes the mutated text in place, runs
``python3 -m pytest tests/test_coordinator_round_boundary.py`` from ``juniper-service-core/`` (so this checkout's
package is the one imported: the conda env's editable install points at another checkout), reads the exit code and
the failing test names, and restores the original text. The original is restored in a ``finally`` and its sha256 is
checked at the end; the script exits 3 if it differs. Exit 0 when every mutant is killed, 1 otherwise. A run killed
outright (SIGKILL, a session limit) skips the ``finally`` and leaves the mutant in place: compare ``coordinator.py``'s
sha256 with the one the first line printed before trusting the checkout.

One mutant is deliberately absent: capturing workers of FINISHED tasks too (dropping ``not task.completed``) is
equivalent, because ``WorkerRegistry.complete_task`` does nothing for a worker with no active task, and a worker that
finished its task and took another of the round is captured for the unfinished one anyway.

Usage
-----
    python3 util/ad-hoc/2026-11-30_flood4_s19_r50_mutants.py
"""

from __future__ import annotations

import hashlib
import re
import subprocess  # nosec B404 - runs pytest on this checkout's own tests
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PKG_DIR = REPO_ROOT / "juniper-service-core"
TARGET = PKG_DIR / "juniper_service_core" / "workers" / "coordinator.py"
SUITE = "tests/test_coordinator_round_boundary.py"

MUTANTS = [
    (
        "M1 no pending clear at the boundary",
        "            self._pending_tasks.clear()\n            self._unassigned_tasks.clear()\n            for stale_worker_id in busy_worker_ids:",
        "            self._unassigned_tasks.clear()\n            for stale_worker_id in busy_worker_ids:",
    ),
    (
        "M2 no unassigned clear at the boundary",
        "            self._pending_tasks.clear()\n            self._unassigned_tasks.clear()\n            for stale_worker_id in busy_worker_ids:",
        "            self._pending_tasks.clear()\n            for stale_worker_id in busy_worker_ids:",
    ),
    (
        "M3 no release of the holders",
        "                self._registry.complete_task(stale_worker_id, success=False)",
        "                pass",
    ),
    (
        "M4 release counted as a success",
        "                self._registry.complete_task(stale_worker_id, success=False)",
        "                self._registry.complete_task(stale_worker_id, success=True)",
    ),
    (
        "M5 no stale-round refusal",
        "            if self._current_round_id is not None and task.round_id != self._current_round_id:",
        "            if False:",
    ),
    (
        "M6 release captured after the clear (captures nothing)",
        "            busy_worker_ids = [task.assigned_worker_id for task in self._pending_tasks.values() if task.assigned_worker_id is not None and not task.completed]\n            self._pending_tasks.clear()\n            self._unassigned_tasks.clear()\n",
        "            self._pending_tasks.clear()\n            self._unassigned_tasks.clear()\n            busy_worker_ids = [task.assigned_worker_id for task in self._pending_tasks.values() if task.assigned_worker_id is not None and not task.completed]\n",
    ),
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_suite() -> tuple[int, list[str]]:
    proc = subprocess.run(  # nosec B603 - fixed argv
        [sys.executable, "-m", "pytest", SUITE, "-p", "no:cacheprovider", "-o", "addopts=", "-q", "-rf", "--tb=no"],
        cwd=PKG_DIR,
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    failed = re.findall(r"^FAILED \S+::(\S+)", proc.stdout, flags=re.MULTILINE)
    return proc.returncode, failed


def main() -> int:
    original = TARGET.read_text(encoding="utf-8")
    original_sha = sha256(TARGET)
    print(f"target: {TARGET.relative_to(REPO_ROOT)} sha256 {original_sha[:16]}")
    rc, failed = run_suite()
    print(f"baseline: rc={rc} failed={failed}")
    if rc != 0:
        print("REFUSED: the suite does not pass on the unmutated file")
        return 1
    survived = []
    try:
        for label, old, new in MUTANTS:
            count = original.count(old)
            if count != 1:
                print(f"{label}: anchor occurs {count} times -- SKIPPED (fix the mutant, not the code)")
                survived.append(label)
                continue
            TARGET.write_text(original.replace(old, new, 1), encoding="utf-8")
            rc, failed = run_suite()
            verdict = "KILLED" if rc != 0 else "SURVIVED"
            if rc == 0:
                survived.append(label)
            print(f"{label}: {verdict} (rc={rc}) by {failed}")
    finally:
        TARGET.write_text(original, encoding="utf-8")
    final_sha = sha256(TARGET)
    if final_sha != original_sha:
        print(f"RESTORE FAILED: sha256 {final_sha[:16]} != {original_sha[:16]}")
        return 3
    print(f"restored: sha256 {final_sha[:16]} (unchanged)")
    print(f"SUMMARY: {len(MUTANTS) - len(survived)} of {len(MUTANTS)} mutants killed; survived/skipped: {survived or 'none'}")
    return 0 if not survived else 1


if __name__ == "__main__":
    sys.exit(main())
