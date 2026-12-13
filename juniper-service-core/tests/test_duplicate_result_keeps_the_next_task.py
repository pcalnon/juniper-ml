"""A retry of an accepted task must not free the worker from the next task of the same round.

``test_coordinator_round_boundary.py`` refuses a duplicate while the worker is idle, and refuses a
late copy after the next round has already dropped the task. ``complete_task`` on an idle worker is
a no-op, so calling it from that duplicate return still passes. The late copy never reaches the
duplicate return: the task is gone, so it is an unknown task.

Here the worker has accepted the first task of a round and is holding the second. The message loop
dispatches again after every ``task_result``, so a retry of the first arrives while the second is
in flight. That retry, including one that says ``success`` false, is the duplicate return. It must
not parse, must not call ``complete_task``, and must not rewrite the stored result. Otherwise the
registry drops the second task, ``tasks_failed`` moves, and the dispatch that follows can hand the
worker a third task while the second is still assigned.
"""

from __future__ import annotations

from juniper_service_core.workers import JsonTaskProtocol, ParsedResult, PendingTask, WorkerCoordinator, WorkerRegistry


class _CountingProtocol:
    """``JsonTaskProtocol``, wrapped (it is final), recording every ``parse_result`` task id."""

    def __init__(self) -> None:
        self._inner = JsonTaskProtocol()
        self.parsed: list[object] = []

    def build_assignment(self, task: PendingTask) -> tuple[dict, list[bytes]]:
        return self._inner.build_assignment(task)

    def result_attachments(self, msg: dict) -> list[str]:
        return self._inner.result_attachments(msg)

    def parse_result(self, worker_id: str, msg: dict, frames: dict[str, bytes]) -> ParsedResult | None:
        self.parsed.append(msg.get("task_id"))
        return self._inner.parse_result(worker_id, msg, frames)


def _assign(coord: WorkerCoordinator, worker_id: str) -> str:
    assignment = coord.get_next_assignment(worker_id)
    assert assignment is not None
    message, _frames = assignment
    return message["task_id"]


def test_a_duplicate_while_the_worker_holds_the_next_task_does_not_free_it() -> None:
    """The retry is refused before parse. The in-flight task, the counters, and the stored result stay."""
    registry = WorkerRegistry()
    registry.register("w1", {})
    protocol = _CountingProtocol()
    coord = WorkerCoordinator(registry, protocol)
    first, second = coord.submit_tasks("round-1", [{"n": "first"}, {"n": "second"}])

    assert _assign(coord, "w1") == first
    assert coord.submit_result("w1", {"task_id": first, "success": True, "result": "kept"}, {}) is True
    assert _assign(coord, "w1") == second
    assert registry.get("w1").active_task_id == second
    parsed_before = list(protocol.parsed)

    assert coord.submit_result("w1", {"task_id": first, "success": False, "result": "retry"}, {}) is False

    worker = registry.get("w1")
    assert worker is not None
    assert worker.active_task_id == second
    assert worker.idle is False
    assert worker.tasks_completed == 1
    assert worker.tasks_failed == 0
    assert protocol.parsed == parsed_before
    assert coord._results == {first: "kept"}
    assert not coord._results_ready.is_set()
    assert coord._pending_tasks[first].completed is True
    assert coord._pending_tasks[second].completed is False
    assert coord._pending_tasks[second].assigned_worker_id == "w1"
    assert first not in coord._unassigned_tasks
    assert second not in coord._unassigned_tasks
    assert coord.get_next_assignment("w1") is None

    assert coord.submit_result("w1", {"task_id": second, "success": True, "result": "second-kept"}, {}) is True
    assert coord._results_ready.is_set()
    assert coord.collect_results(timeout=1.0) == ["kept", "second-kept"]
    assert registry.get("w1").tasks_completed == 2
    assert registry.get("w1").tasks_failed == 0
    assert registry.get("w1").idle is True
