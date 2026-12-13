"""A failed result is accepted: the worker is freed, the failure is counted, and the round can finish.

``JsonTaskProtocol`` maps a JSON ``false`` to ``ParsedResult.success is False``. ``submit_result``
stores that result, marks the task completed, and calls ``complete_task(..., success=parsed.success)``.
The worker is then idle, so the next dispatch can hand it another task. The failed task is not put
back on the queue: a requeue follows a result ``parse_result`` rejects (``None``), or one the stream
refuses for its attachments while it names the task its worker holds (``release_refused_result``,
once per task per round). The round becomes ready when every result is in, a failure included.

The coordinator suites submit ``success`` True, or omit it, which this protocol reads as True, except
``tests/test_duplicate_result_keeps_the_next_task.py``, whose ``success`` false is a duplicate, refused before
the parse.
``tests/test_workers_coverage.py`` checks the protocol's ``False`` flag through ``parse_result``
only; its ``submit_result`` calls send ``success`` True. ``tests/test_refused_result_keeps_the_task.py``
is the opposite case: a result that matches no task is refused, and the worker keeps the one it holds.
None of those fail if a ``success=False`` result is rejected, counted as a success, or requeued. After
juniper-ml#2773 a rejection that leaves the worker busy also makes the dispatch that follows send
nothing, and the round never completes.
"""

from __future__ import annotations

from juniper_service_core.workers import JsonTaskProtocol, WorkerCoordinator, WorkerRegistry


def _coordinator(worker_id: str) -> tuple[WorkerCoordinator, WorkerRegistry]:
    registry = WorkerRegistry()
    registry.register(worker_id, {})
    return WorkerCoordinator(registry, JsonTaskProtocol()), registry


def _assign(coord: WorkerCoordinator, worker_id: str) -> str:
    assignment = coord.get_next_assignment(worker_id)
    assert assignment is not None
    message, _frames = assignment
    return message["task_id"]


def test_a_failed_result_frees_the_worker_and_the_round_still_completes() -> None:
    coord, registry = _coordinator("w1")
    task_ids = coord.submit_tasks("round-1", [{"n": 0}, {"n": 1}])
    failed_id = _assign(coord, "w1")

    assert coord.submit_result("w1", {"task_id": failed_id, "result": "failed-value", "success": False}, {}) is True

    failed = coord._pending_tasks[failed_id]
    assert failed.completed is True
    assert failed_id not in coord._unassigned_tasks
    assert coord._results[failed_id] == "failed-value"
    assert not coord._results_ready.is_set()
    registration = registry.get("w1")
    assert registration is not None
    assert registration.idle is True
    assert registration.active_task_id is None
    assert (registration.tasks_completed, registration.tasks_failed) == (0, 1)

    other_id = _assign(coord, "w1")
    assert other_id != failed_id
    assert other_id in task_ids
    assert coord.submit_result("w1", {"task_id": other_id, "result": "ok-value"}, {}) is True
    registration = registry.get("w1")
    assert registration is not None
    assert (registration.tasks_completed, registration.tasks_failed) == (1, 1)
    assert coord._results_ready.is_set()
    assert sorted(coord.collect_results(timeout=1.0)) == ["failed-value", "ok-value"]
