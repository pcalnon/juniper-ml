"""A queue id with no pending task is dropped, and the task behind it still goes out.

``get_next_assignment`` pops the head of ``_unassigned_tasks`` and looks it up in
``_pending_tasks``. When the id is not there, the call returns ``None`` and the id stays
popped. The task behind it is not assigned during that call, and its dispatch stamp is left alone.

``test_get_next_assignment_none_when_task_missing_from_pending``
(``juniper-service-core/tests/test_workers_coverage.py``) checks one such call: it returns
``None`` and the worker stays idle. Putting the missing id back at the head, the way a busy
refusal puts a real task back (``test_coordinator_busy_refusal_and_cancel_release.py``), leaves
that test green. Every later call pops the same id, puts it back, and returns ``None``, so the
real task behind it never goes out.

A worker that already holds a task must not be handed the one behind the missing id.
The missing-id return happens before ``assign_task``. A loop that skips a missing id and
assigns the next one without asking the registry would hand that task to a worker that
already holds one.
"""

from __future__ import annotations

from juniper_service_core.workers import JsonTaskProtocol, WorkerCoordinator, WorkerRegistry


def _coordinator(*workers: str) -> tuple[WorkerCoordinator, WorkerRegistry]:
    registry = WorkerRegistry()
    for worker_id in workers:
        registry.register(worker_id, {})
    return WorkerCoordinator(registry, JsonTaskProtocol()), registry


def test_a_missing_queue_id_is_dropped_and_the_task_behind_it_is_assigned_next() -> None:
    coord, registry = _coordinator("w1")
    (real,) = coord.submit_tasks("round-1", [{"n": 0}])
    coord._pending_tasks[real].dispatched_at = 0.0
    coord._unassigned_tasks.insert(0, "orphan-task-id")

    assert coord.get_next_assignment("w1") is None

    assert coord._unassigned_tasks == [real]
    assert "orphan-task-id" not in coord._pending_tasks
    assert coord._pending_tasks[real].assigned_worker_id is None
    assert coord._pending_tasks[real].dispatched_at == 0.0
    assert registry.get("w1").active_task_id is None
    assert registry.get("w1").idle is True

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
