#!/usr/bin/env python3
"""
Add ruling 53's code lens's ninth test and fixes to a copy of the build, and measure the counts the texts state.

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 21)
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- applies tmp/flood4/session21/val/r53-code/ (MINOR-1 F1 and F3, MINOR-2's candidate test) to a copy of
        tmp/flood4/session20/fix/r53/ before util/ad-hoc/2026-12-03_flood4_s21_r53_recut.py re-cuts it over main
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_flood4_s21_r53_recut.py (takes the copy as its --build)

Why
---
The code lens found the refusal's "no longer registered" half unpinned: two mutants that break it pass the whole suite.
It wrote and verified a deterministic test (a registry whose ``assign_task`` deregisters the worker first) and left it
out of its fixes because a ninth test moves counts in the test docstring, both CHANGELOG entries and the PR texts. It
also found that a result the stream refuses for its attachments no longer earns the busy worker a second task (F1, F3).
All of these edit text the change itself wrote, so they are applied to the build (``--build``/final), which the re-cut
then lays over main; applying them to a re-cut's output would be lost at the next re-cut.

What it does
------------
1. Inserts the test after the last unit test of the new file (before the scripted-socket section), so the file's "first
   four tests follow juniper-cascor's own" stays true, and updates the docstring.
2. Updates the counts in both CHANGELOG entries and applies F1 (service-core CHANGELOG) and F3 (REFERENCE.md).
3. With ``--sc`` (a copy of main's ``juniper-service-core/``) and ``--variants`` (session 20's four coordinator variants),
   runs the new file against each variant in its own copy, with ``PYTHONPATH`` at that copy (the import is printed), and
   prints each variant's pass and fail counts.
Every replacement must match exactly once, or nothing is written.

Usage
-----
    python3 util/ad-hoc/2026-12-03_flood4_s21_r53_ninth_test.py --build DIR [--sc DIR --variants DIR --work DIR]
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess  # nosec B404 - runs pytest with fixed argument lists
import sys
from pathlib import Path

TEST = "juniper-service-core/tests/test_coordinator_busy_refusal_and_cancel_release.py"
SC_CHANGELOG = "juniper-service-core/CHANGELOG.md"
CHANGELOG = "CHANGELOG.md"
REF = "docs/REFERENCE.md"

NEW_TEST = '''

class _LeavesBeforeTheAssignment(WorkerRegistry):
    """A worker that disconnects between ``get_next_assignment``'s registry check and its ``assign_task``."""

    def assign_task(self, worker_id: str, task_id: str) -> bool:
        self.deregister(worker_id)
        return super().assign_task(worker_id, task_id)


def test_a_worker_that_left_after_the_registry_check_is_refused_without_consuming_a_task() -> None:
    """The refusal's other half: the registry also refuses a worker that is no longer registered.

    The check ahead of the pop (CONC-10) refuses a worker that is already gone, so the control above never reaches
    ``assign_task``. Between that check and the assignment the stream's ``finally`` or the stale-heartbeat sweep can
    deregister the worker, the window juniper-cascor's commit names: the task must go back to the head of the queue,
    not to a worker that no longer exists, and not be lost.
    """
    registry = _LeavesBeforeTheAssignment()
    registry.register("w1", {})
    coord = WorkerCoordinator(registry, JsonTaskProtocol())
    task_ids = coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}])

    assert coord.get_next_assignment("w1") is None

    assert registry.get("w1") is None
    assert coord._unassigned_tasks == task_ids  # back at the head, in order: nothing lost or reordered
    assert all(task.assigned_worker_id is None for task in coord._pending_tasks.values())
'''

TEST_ANCHOR = '''    assert registry.get("w1").idle is True
    assert registry.get("w2").idle is True
'''

EDITS: list[tuple[str, str, str]] = [
    (
        TEST,
        "The first four tests follow juniper-cascor's own (``src/tests/unit/api/test_coordinator_health_monitor_race.py``'s\n"
        "``TestBusyWorkerAssignmentRefused`` and ``src/tests/unit/api/test_worker_coordinator.py``'s\n"
        "``test_cancel_frees_registry_active_task``). Tests marked \"Control\" pass before the fix too; against ``main``'s\n"
        "coordinator before it, the other five fail.",
        "The first four tests follow juniper-cascor's own (``src/tests/unit/api/test_coordinator_health_monitor_race.py``'s\n"
        "``TestBusyWorkerAssignmentRefused`` and ``src/tests/unit/api/test_worker_coordinator.py``'s\n"
        "``test_cancel_frees_registry_active_task``), and the seventh pins the refusal's other half, a worker that leaves\n"
        "between the registry check and the assignment. Tests marked \"Control\" pass before the fix too; against ``main``'s\n"
        "coordinator before it, the other six fail.",
    ),
    (
        SC_CHANGELOG,
        "  - **Tests**: `tests/test_coordinator_busy_refusal_and_cancel_release.py` (8 tests). Four follow\n",
        "  - **Tests**: `tests/test_coordinator_busy_refusal_and_cancel_release.py` (9 tests). Four follow\n",
    ),
    (
        SC_CHANGELOG,
        "and two drive the real `/ws/workers` handler on a scripted socket through a round boundary and through a\n"
        "    `cancel_round()`. Against the previous `coordinator.py` 5 of them fail; the other 3 are controls: an\n"
        "    unknown worker, a worker that finished its task, and idle workers and finished tasks at a cancel. With\n"
        "    the refusal alone 3 fail, and with the release alone 3; the `cancel_round()` scenario fails under each.\n",
        "one pins the refusal's other half (a worker that leaves between the registry check and the assignment is\n"
        "    refused, and its task goes back to the head of the queue), and two drive the real `/ws/workers` handler on\n"
        "    a scripted socket through a round boundary and through a `cancel_round()`. Against the previous\n"
        "    `coordinator.py` 6 of them fail; the other 3 are controls: an unknown worker, a worker that finished its\n"
        "    task, and idle workers and finished tasks at a cancel. With the refusal alone 3 fail, and with the release\n"
        "    alone 4; the `cancel_round()` scenario fails under each.\n",
    ),
    (
        SC_CHANGELOG,
        "    before it finishes the dropped one, as under juniper-cascor.\n",
        "    before it finishes the dropped one, as under juniper-cascor. A result the stream refuses before it reaches\n"
        "    the coordinator, for naming more than `_MAX_ATTACHMENTS` attachments or for attachments adding up to more\n"
        "    than `_MAX_TOTAL_BINARY_SIZE` bytes, does not free the worker, so that dispatch now sends it nothing: the\n"
        "    worker and its task wait for the reassignment sweep (`task_reassignment_timeout`, 120 s by default), where\n"
        "    before it was handed a second task. juniper-cascor's manifest-size refusal behaves the same.\n",
    ),
    (
        CHANGELOG,
        "  - Pinned by `juniper-service-core/tests/test_coordinator_busy_refusal_and_cancel_release.py` (8 tests): 5 fail without\n"
        "    this change, 3 are controls.",
        "  - Pinned by `juniper-service-core/tests/test_coordinator_busy_refusal_and_cancel_release.py` (9 tests): 6 fail without\n"
        "    this change, 3 are controls.",
    ),
    (
        REF,
        "so none stays busy for a task nothing tracks.",
        "so none stays busy for a task nothing tracks. A result the stream refuses before it reaches the coordinator (more than `_MAX_ATTACHMENTS` attachments, or attachments adding up to more than `_MAX_TOTAL_BINARY_SIZE` bytes) does not free the worker: it is handed nothing more until the reassignment sweep (`task_reassignment_timeout`, 120 s by default) frees it.",
    ),
]


def apply(final: Path) -> None:
    texts = {rel: (final / rel).read_text(encoding="utf-8") for rel in (TEST, SC_CHANGELOG, CHANGELOG, REF)}
    t = texts[TEST]
    if t.count(TEST_ANCHOR) != 1:
        raise SystemExit(f"{TEST}: insertion anchor occurs {t.count(TEST_ANCHOR)} times")
    texts[TEST] = t.replace(TEST_ANCHOR, TEST_ANCHOR + NEW_TEST, 1)
    for rel, old, new in EDITS:
        n = texts[rel].count(old)
        if n != 1:
            raise SystemExit(f"{rel}: anchor occurs {n} times: {old[:80]!r}")
        texts[rel] = texts[rel].replace(old, new, 1)
    for rel, text in texts.items():
        (final / rel).write_text(text, encoding="utf-8")
    print("applied: the ninth test, its docstring, both CHANGELOG counts, F1, F3")


def measure(build: Path, sc: Path, variants: Path, work: Path) -> None:
    new_test = build / "final" / TEST
    for name in ("base", "refusal_only", "release_only", "both"):
        dest = work / name
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(sc, dest, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
        shutil.copyfile(variants / name / "juniper_service_core/workers/coordinator.py", dest / "juniper_service_core/workers/coordinator.py")
        shutil.copyfile(new_test, dest / "tests" / Path(TEST).name)
        env = dict(os.environ, PYTHONPATH=str(dest))
        where = subprocess.run([sys.executable, "-c", "import juniper_service_core.workers.coordinator as m; print(m.__file__)"], cwd=dest, env=env, capture_output=True, text=True, check=False).stdout.strip()  # nosec B603
        if where != str(dest / "juniper_service_core/workers/coordinator.py"):
            raise SystemExit(f"{name}: imported {where!r}, not the copy")
        proc = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-o", "addopts=", "-q", "tests/" + Path(TEST).name], cwd=dest, env=env, capture_output=True, text=True, check=False)  # nosec B603
        out = proc.stdout + proc.stderr
        summary = [line for line in out.splitlines() if re.search(r"\d+ (passed|failed)", line)]
        failed = [line.split("::")[-1].split(" ")[0] for line in out.splitlines() if line.startswith("FAILED ")]
        print(f"[{name}] {summary[-1] if summary else out[-300:]}" + (f" -- failed: {', '.join(failed)}" if failed else ""))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--build", required=True, type=Path)
    ap.add_argument("--sc", type=Path)
    ap.add_argument("--variants", type=Path)
    ap.add_argument("--work", type=Path)
    ap.add_argument("--measure-only", action="store_true")
    args = ap.parse_args()
    if not args.measure_only:
        apply(args.build / "final")
    if args.sc and args.variants and args.work:
        measure(args.build, args.sc.resolve(), args.variants.resolve(), args.work.resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main())
