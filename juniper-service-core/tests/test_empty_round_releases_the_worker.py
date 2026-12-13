"""An empty round still drops the previous one and frees a worker that was holding a task.

``submit_tasks`` names every worker still holding an unfinished task, drops the previous round's
maps, then ``complete_task(..., success=False)`` for each of those workers, and only then records
the new round. Nothing in that sequence reads ``len(payloads)``. A round with no payloads is still
a new round: the held task is abandoned, the queued one is not dispatched, and a result already
accepted is not carried forward.

``tests/test_coordinator_round_boundary.py`` submits a non-empty next round, so returning before
the release when ``payloads`` is empty stays green there. After juniper-ml#2773 the worker left
busy is then refused the task of the round that follows the empty one. An idle worker, and a
worker whose task of the previous round already completed, are not failed by the empty round.
"""

from __future__ import annotations

from juniper_service_core.workers import JsonTaskProtocol, WorkerCoordinator, WorkerRegistry
from juniper_service_core.workers.registry import WorkerRegistration


def _coordinator(*workers: str) -> tuple[WorkerCoordinator, WorkerRegistry]:
    registry = WorkerRegistry()
    for worker_id in workers:
        registry.register(worker_id, {})
    return WorkerCoordinator(registry, JsonTaskProtocol()), registry


def _registration(registry: WorkerRegistry, worker_id: str) -> WorkerRegistration:
    registration = registry.get(worker_id)
    assert registration is not None
    return registration


def _assign(coord: WorkerCoordinator, worker_id: str) -> str:
    assignment = coord.get_next_assignment(worker_id)
    assert assignment is not None
    message, _frames = assignment
    return message["task_id"]


def test_an_empty_round_releases_the_worker_and_the_next_round_can_dispatch() -> None:
    """A zero-payload round abandons the held task and leaves nothing for the next dispatch to send."""
    coord, registry = _coordinator("w1", "w2", "w3")
    held, done, queued = coord.submit_tasks("round-old", [{"n": 0}, {"n": 1}, {"n": 2}])
    assert _assign(coord, "w1") == held
    assert _assign(coord, "w2") == done
    assert coord.submit_result("w2", {"task_id": done, "result": "kept"}, {}) is True
    assert coord._unassigned_tasks == [queued]

    assert coord.submit_tasks("round-empty", []) == []

    released = _registration(registry, "w1")
    assert released.idle is True
    assert released.active_task_id is None
    assert (released.tasks_completed, released.tasks_failed) == (0, 1)
    finished = _registration(registry, "w2")
    assert (finished.tasks_completed, finished.tasks_failed) == (1, 0)
    idle = _registration(registry, "w3")
    assert (idle.tasks_completed, idle.tasks_failed) == (0, 0)
    assert coord._current_round_id == "round-empty"
    assert coord._current_round_task_count == 0
    assert coord.pending_tasks_count() == 0
    assert coord._unassigned_tasks == []
    assert coord._pending_tasks == {}
    assert coord.collect_results(timeout=0) == []
    assert coord.get_next_assignment("w3") is None
    assert coord.submit_result("w1", {"task_id": held, "result": "late"}, {}) is False
    assert _registration(registry, "w1").tasks_failed == 1

    assert coord.submit_tasks("round-empty-again", []) == []
    assert (released.tasks_completed, released.tasks_failed) == (0, 1)
    assert (finished.tasks_completed, finished.tasks_failed) == (1, 0)

    (next_id,) = coord.submit_tasks("round-next", [{"n": 3}])
    assert _assign(coord, "w1") == next_id
    assert _registration(registry, "w1").active_task_id == next_id
    assert coord.submit_result("w1", {"task_id": next_id, "result": "next"}, {}) is True
    assert coord.collect_results(timeout=0) == ["next"]
    assert (_registration(registry, "w1").tasks_completed, _registration(registry, "w1").tasks_failed) == (1, 1)


def test_an_empty_first_round_does_not_fail_a_registered_worker() -> None:
    """No previous task means there is nothing to abandon, and the worker stays idle with a clean record."""
    coord, registry = _coordinator("w1")
    assert coord.submit_tasks("round-empty", []) == []
    registration = _registration(registry, "w1")
    assert registration.idle is True
    assert (registration.tasks_completed, registration.tasks_failed) == (0, 0)
    assert coord.get_next_assignment("w1") is None
    assert coord.collect_results(timeout=0) == []
    assert coord.pending_tasks_count() == 0
