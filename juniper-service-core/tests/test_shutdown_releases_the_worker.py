"""``shutdown`` abandons a held task the same way ``cancel_round`` does.

``tests/test_t2_worker_coordinator.py`` submits a round and never dispatches it, so a
``shutdown`` that clears the task maps and the send callbacks without
``complete_task`` stays green. ``tests/test_coordinator_busy_refusal_and_cancel_release.py``
calls ``cancel_round`` itself. ``WorkerCoordinator.shutdown`` is the path that must do
both: stop the monitor, release every worker still holding an unfinished task (a
failure, not a completion), and drop send callbacks. A worker whose task already
completed, and a worker who held nothing, are not failed. A second call does not
fail the released worker again, and that worker can take a later round.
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


def test_shutdown_releases_the_worker_holding_a_task() -> None:
    """Clearing the maps without ``complete_task`` leaves the holder busy, so the next round cannot dispatch."""
    coord, registry = _coordinator("holder", "finished", "idle")
    held, done, queued = coord.submit_tasks("round-old", [{"n": 0}, {"n": 1}, {"n": 2}])
    assert _assign(coord, "holder") == held
    assert _assign(coord, "finished") == done
    assert coord.submit_result("finished", {"task_id": done, "result": "kept"}, {}) is True
    assert coord._unassigned_tasks == [queued]

    async def _send(msg, frames=None):
        return True

    coord.register_send_callback("holder", _send)

    coord.shutdown()

    released = _registration(registry, "holder")
    assert released.idle is True
    assert released.active_task_id is None
    assert (released.tasks_completed, released.tasks_failed) == (0, 1)
    assert (_registration(registry, "finished").tasks_completed, _registration(registry, "finished").tasks_failed) == (1, 0)
    assert (_registration(registry, "idle").tasks_completed, _registration(registry, "idle").tasks_failed) == (0, 0)
    assert coord.pending_tasks_count() == 0
    assert coord.has_pending_tasks() is False
    assert coord._current_round_id is None
    assert coord._current_round_task_count == 0
    assert coord._send_callbacks == {}
    assert coord.submit_result("holder", {"task_id": held, "result": "late"}, {}) is False
    assert released.tasks_failed == 1

    coord.shutdown()
    assert (released.tasks_completed, released.tasks_failed) == (0, 1)
    assert (_registration(registry, "finished").tasks_completed, _registration(registry, "finished").tasks_failed) == (1, 0)
    assert (_registration(registry, "idle").tasks_completed, _registration(registry, "idle").tasks_failed) == (0, 0)

    (next_id,) = coord.submit_tasks("round-next", [{"n": 3}])
    assert _assign(coord, "holder") == next_id
    assert released.active_task_id == next_id
    assert coord.submit_result("holder", {"task_id": next_id, "result": "next"}, {}) is True
    assert coord.collect_results(timeout=0) == ["next"]
    assert (released.tasks_completed, released.tasks_failed) == (1, 1)
