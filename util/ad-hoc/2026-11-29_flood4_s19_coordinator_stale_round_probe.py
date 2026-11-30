#!/usr/bin/env python3
"""
Probe: does juniper-service-core's WorkerCoordinator count a previous round's task toward the next round?

Project: juniper-ml
Sub-Project: ad-hoc tooling (Cursor flood-4 disposition, session 19)
Author: Paul Calnon
Created: 2026-11-29
Status: ad-hoc -- evidence for a residue item of the flood-4 record (the juniper-ml docs manifest's
        open_questions[4], "WorkerCoordinator.submit_tasks keeps finished tasks across rounds", reported only)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md (section 8);
         reports/2026-11-08_flood4-disposition/manifest_juniper-ml_docs.json (open_questions[4], validator_findings[11]);
         docs/REFERENCE.md before ruling 50's fix ("submit_tasks clears the duplicate set but keeps finished tasks in _pending_tasks")

Why
---
Written before ruling 50's fix: where this describes juniper-service-core's coordinator in the present tense, it
means ``main``'s before that fix.
``WorkerCoordinator.submit_tasks`` (``juniper-service-core/juniper_service_core/workers/coordinator.py``) clears
``_results`` and ``_completed_task_ids`` at a round's start but neither ``_pending_tasks`` nor ``_unassigned_tasks``,
and ``submit_result`` checks neither ``task.completed`` nor ``task.round_id``. juniper-cascor's own coordinator
(``src/api/workers/coordinator.py`` on its ``main``) does both: it clears pending tracking at a round's start,
releasing any worker that still held an unfinished task, and rejects a result whose task belongs to another round
("Stale-round defense"). Reading the code says the shared copy lets an earlier round's task count toward a later one.
This script runs the real class to see whether it does, by two routes, with ``cancel_round()`` as the control.

What it does
------------
Imports ``juniper_service_core`` from this checkout's ``juniper-service-core/`` (and refuses to run if the import
resolves anywhere else, such as an installed wheel), then drives a ``WorkerCoordinator`` with the package's own
``JsonTaskProtocol`` and ``WorkerRegistry``, in memory, with no thread, socket or file:

1. LATE COPY: round A's one task completes; round B starts and its task goes to the same worker; that worker then
   sends round A's result again. Observed: whether it is accepted, whether round B then reads as complete with
   round A's value, and whether the worker's in-flight round-B task is cleared in the registry.
2. LEFTOVER QUEUE: round A's two tasks are never dispatched (no worker; ``collect_results`` gives up at once), round
   B submits one task, and a worker then connects. Observed: which round's task it is given first, and whether
   that task's result completes round B.
3. CONTROL: route 1 again with ``cancel_round()`` between the rounds, which ``docs/REFERENCE.md`` names as the
   escape; the late copy should then be refused.
4. GROWTH: ``pending_tasks_count()`` (the pending-tasks gauge's source) after ten one-task rounds that each
   completed.

Prints one line per observation and a summary; exits 0 whatever it observes (it is a probe, not a gate), 2 if the
import resolves outside this checkout.

Usage
-----
    python3 util/ad-hoc/2026-11-29_flood4_s19_coordinator_stale_round_probe.py
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PKG_ROOT = REPO_ROOT / "juniper-service-core"
sys.path.insert(0, str(PKG_ROOT))

from juniper_service_core.workers import coordinator as coordinator_module  # noqa: E402
from juniper_service_core.workers.coordinator import JsonTaskProtocol, WorkerCoordinator  # noqa: E402
from juniper_service_core.workers.registry import WorkerRegistry  # noqa: E402

FINDINGS: list[tuple[str, bool]] = []


def observe(label: str, condition: bool, detail: object) -> None:
    """Print one observation and keep it for the summary."""
    FINDINGS.append((label, condition))
    print(f"  [{'YES' if condition else 'no '}] {label}: {detail!r}")


def fresh(workers: tuple[str, ...]) -> tuple[WorkerCoordinator, WorkerRegistry]:
    registry = WorkerRegistry()
    for worker_id in workers:
        registry.register(worker_id, {})
    return WorkerCoordinator(registry, JsonTaskProtocol()), registry


def route_late_copy(cancel_between: bool) -> None:
    coord, registry = fresh(("w1",))
    [task_a] = coord.submit_tasks("round-A", [{"n": "A"}])
    msg, _ = coord.get_next_assignment("w1")
    assert msg["task_id"] == task_a
    assert coord.submit_result("w1", {"task_id": task_a, "result": "A-value"}, {})
    assert coord.collect_results(timeout=0.5) == ["A-value"]
    if cancel_between:
        coord.cancel_round()
    [task_b] = coord.submit_tasks("round-B", [{"n": "B"}])
    msg_b, _ = coord.get_next_assignment("w1")
    assert msg_b["task_id"] == task_b
    before = registry.get("w1").active_task_id
    accepted = coord.submit_result("w1", {"task_id": task_a, "result": "A-value, late copy"}, {})
    after = registry.get("w1").active_task_id
    tag = "control, cancel_round() between rounds" if cancel_between else "no cancel_round()"
    observe(f"late copy of round A's task accepted during round B ({tag})", accepted, accepted)
    if not cancel_between:
        observe("round B reads complete before its own task's result arrived", coord._results_ready.is_set(), coord._results_ready.is_set())
        observe("round B's collect_results returns round A's value", coord.collect_results(timeout=0.2) == ["A-value, late copy"], coord.collect_results(timeout=0.2))
        observe("w1's in-flight round-B task cleared in the registry by round A's copy", before == task_b and after is None, {"before": before, "after": after})
        late_b = coord.submit_result("w1", {"task_id": task_b, "result": "B-value"}, {})
        observe("round B then holds two results for its one task", late_b and len(coord.collect_results(timeout=0.2)) == 2, coord.collect_results(timeout=0.2))


def route_leftover_queue() -> None:
    coord, registry = fresh(())
    tasks_a = coord.submit_tasks("round-A", [{"n": "A1"}, {"n": "A2"}])
    gave_up = coord.collect_results(timeout=0.5)
    [task_b] = coord.submit_tasks("round-B", [{"n": "B1"}])
    registry.register("w1", {})
    msg, _ = coord.get_next_assignment("w1")
    first = msg["task_id"]
    observe("with no worker, round A's collect_results returned at once, empty", gave_up == [], gave_up)
    observe("the first task round B hands out is round A's", first in tasks_a, {"given": msg["round_id"], "payload": msg["payload"]})
    accepted = coord.submit_result("w1", {"task_id": first, "result": "A1-value"}, {})
    observe("round A's result completes round B", first in tasks_a and accepted and coord.collect_results(timeout=0.2) == ["A1-value"], coord.collect_results(timeout=0.2))
    observe("pending_tasks_count() counts round A's tasks during round B", coord.pending_tasks_count() == 3, coord.pending_tasks_count())
    del task_b


def route_growth() -> None:
    coord, _ = fresh(("w1",))
    for n in range(10):
        [task] = coord.submit_tasks(f"round-{n}", [{"n": n}])
        msg, _ = coord.get_next_assignment("w1")
        assert msg["task_id"] == task
        assert coord.submit_result("w1", {"task_id": task, "result": n}, {})
        coord.collect_results(timeout=0.5)
    observe("pending_tasks_count() after ten completed one-task rounds", coord.pending_tasks_count() == 10, coord.pending_tasks_count())


def main() -> int:
    logging.basicConfig(level=logging.CRITICAL)
    module_path = Path(coordinator_module.__file__).resolve()
    if PKG_ROOT not in module_path.parents:
        print(f"REFUSED: juniper_service_core resolved to {module_path}, outside {PKG_ROOT}")
        return 2
    print(f"coordinator under test: {module_path.relative_to(REPO_ROOT)}")
    print("1. late copy")
    route_late_copy(cancel_between=False)
    print("2. leftover queue")
    route_leftover_queue()
    print("3. control")
    route_late_copy(cancel_between=True)
    print("4. growth")
    route_growth()
    yes = sum(1 for _, ok in FINDINGS if ok)
    print(f"SUMMARY: {yes} of {len(FINDINGS)} observations YES (the control's YES would mean cancel_round() does not protect)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
