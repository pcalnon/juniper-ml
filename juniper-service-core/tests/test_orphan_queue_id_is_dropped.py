"""A queue id with no pending task is skipped, and the task behind it goes out in the same call.

``get_next_assignment`` pops the head of ``_unassigned_tasks`` and looks it up in
``_pending_tasks``. A missing id is dropped and the next one is tried, so an orphaned id costs
nothing: juniper-cascor's loop, brought to the shared pool by stage 2 of the worker-pool migration
(``notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_CASCOR-WORKER-POOL-MIGRATION-PLAN.md``, row 10).
Before, the call returned ``None`` after dropping the id, and the task behind it waited for the next
call.

Putting the missing id back at the head, the way a busy refusal puts a real task back
(``test_coordinator_busy_refusal_and_cancel_release.py``), would make every later call pop the
same id and return ``None``, so the real task behind it would never go out.

A worker that already holds a task must not be handed the one behind the missing id.
The loop must still ask the registry (``assign_task``) about the task it found; one that
assigned it without asking would hand that task to a worker that already holds one.
"""

from __future__ import annotations

from juniper_service_core.workers import JsonTaskProtocol, WorkerCoordinator, WorkerRegistry


def _coordinator(*workers: str) -> tuple[WorkerCoordinator, WorkerRegistry]:
    registry = WorkerRegistry()
    for worker_id in workers:
        registry.register(worker_id, {})
    return WorkerCoordinator(registry, JsonTaskProtocol()), registry


def test_a_missing_queue_id_is_skipped_and_the_task_behind_it_goes_out_in_the_same_call() -> None:
    coord, registry = _coordinator("w1")
    (real,) = coord.submit_tasks("round-1", [{"n": 0}])
    coord._unassigned_tasks.insert(0, "orphan-task-id")
    coord._unassigned_tasks.insert(0, "another-orphan")

    assignment = coord.get_next_assignment("w1")

    assert assignment is not None
    message, frames = assignment
    assert message["task_id"] == real
    assert message["type"] == "task_assign"
    assert frames == []
    assert registry.get("w1").active_task_id == real
    assert coord._pending_tasks[real].assigned_worker_id == "w1"
    assert coord._unassigned_tasks == []


def test_a_busy_worker_does_not_take_the_task_behind_a_missing_id() -> None:
    """The worker already holds one task. The missing id in front of the next one is dropped, and that next one stays queued for someone idle."""
    coord, registry = _coordinator("w1", "w2")
    first, second = coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}])
    assert coord.get_next_assignment("w1") is not None
    assert registry.get("w1").active_task_id == first
    coord._pending_tasks[second].dispatched_at = 0.0
    coord._unassigned_tasks.insert(0, "orphan-task-id")

    assert coord.get_next_assignment("w1") is None

    assert coord._unassigned_tasks == [second]
    assert registry.get("w1").active_task_id == first
    assert coord._pending_tasks[second].assigned_worker_id is None
    assert coord._pending_tasks[second].dispatched_at == 0.0

    assignment = coord.get_next_assignment("w2")
    assert assignment is not None
    assert assignment[0]["task_id"] == second
    assert registry.get("w1").active_task_id == first
    assert registry.get("w2").active_task_id == second
