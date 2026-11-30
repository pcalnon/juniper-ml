"""Regression pins: a task of one round never counts toward the next.

The Cursor flood-4 disposition record (juniper-ml
``notes/JUNIPER_2026-11-06_JUNIPER-ECOSYSTEM_CURSOR-FLOOD-4-DISPOSITION.md``, section 8, ruling 50) has
``WorkerCoordinator`` port juniper-cascor's round-boundary fix (juniper-cascor 0.8.0, released 2026-08-10).
Before it, ``submit_tasks`` cleared ``_results`` and ``_completed_task_ids`` at a round's start but neither
``_pending_tasks`` nor ``_unassigned_tasks``, and ``submit_result`` checked neither ``task.completed`` nor
``task.round_id``. ``util/ad-hoc/2026-11-29_flood4_s19_coordinator_stale_round_probe.py`` reproduced what that
allowed on ``main``:

- **A late copy.** Round A's task completes; round B's task goes to the same worker; that worker sends round
  A's result again. The copy was accepted, round B read complete with round A's value, and the copy's
  ``complete_task`` cleared the worker's in-flight round-B task in the registry.
- **A leftover queue.** Round A's tasks are never dispatched (no worker; ``collect_results`` gives up at
  once). Round B's first assignment was one of round A's tasks, and its result completed round B.
- **Growth.** ``pending_tasks_count()`` counted every task of every completed round.

Now a new round drops the previous round's tasks and releases each worker still holding an unfinished one, and
``submit_result`` refuses a task whose ``round_id`` is not the current round's. The first five tests follow
juniper-cascor's own (``src/tests/unit/api/test_worker_coordinator.py``: the prior-round clear, the release,
idle workers left alone, the stale-result refusal and the lingering-task defense); the next four are the
probe's routes, and the last is a control of the duplicate check. Tests marked "Control" pass before the fix
too; against ``main``'s coordinator before it, the other seven fail.
"""

from __future__ import annotations

from juniper_service_core.workers import JsonTaskProtocol, ParsedResult, PendingTask, WorkerCoordinator, WorkerRegistry


def _coordinator(*workers: str) -> tuple[WorkerCoordinator, WorkerRegistry]:
    registry = WorkerRegistry()
    for worker_id in workers:
        registry.register(worker_id, {})
    return WorkerCoordinator(registry, JsonTaskProtocol()), registry


def _result(task_id: str, value: object) -> dict:
    return {"task_id": task_id, "result": value}


class _CountingProtocol:
    """``JsonTaskProtocol``, wrapped (it is final), recording the task id of every ``parse_result`` call."""

    def __init__(self) -> None:
        self._inner = JsonTaskProtocol()
        self.parsed: list[str] = []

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
    msg, _frames = assignment
    return msg["task_id"]


# ======================================================================================
# juniper-cascor's tests, ported
# ======================================================================================


def test_submit_tasks_clears_the_prior_rounds_pending_and_unassigned_tasks() -> None:
    coord, _registry = _coordinator("w1")
    old_ids = coord.submit_tasks("round-old", [{"n": 0}, {"n": 1}])
    _assign(coord, "w1")  # one assigned, one still queued
    assert len(coord._pending_tasks) == 2
    assert len(coord._unassigned_tasks) == 1

    new_ids = coord.submit_tasks("round-new", [{"n": 2}])

    assert set(coord._pending_tasks) == set(new_ids)
    assert not set(old_ids) & set(coord._pending_tasks)
    assert coord._unassigned_tasks == new_ids
    assert coord._current_round_id == "round-new"
    assert coord._current_round_task_count == 1


def test_the_round_boundary_releases_each_worker_holding_a_cleared_task() -> None:
    coord, registry = _coordinator("w1", "w2")
    coord.submit_tasks("round-old", [{"n": 0}, {"n": 1}])
    _assign(coord, "w1")
    _assign(coord, "w2")
    assert registry.get("w1").idle is False
    assert registry.get("w2").idle is False

    new_ids = coord.submit_tasks("round-new", [{"n": 2}, {"n": 3}])

    for worker_id in ("w1", "w2"):
        registration = registry.get(worker_id)
        assert registration.idle is True, worker_id
        assert registration.active_task_id is None, worker_id
        assert registration.tasks_failed == 1, worker_id  # abandoned at the boundary, not completed
        assert registration.tasks_completed == 0, worker_id
    _assign(coord, "w1")
    _assign(coord, "w2")
    assert {coord._pending_tasks[task_id].assigned_worker_id for task_id in new_ids} == {"w1", "w2"}


def test_the_round_boundary_leaves_idle_workers_and_completed_tasks_alone() -> None:
    """Control: the release must not reach a worker whose task finished, or one that had none."""
    coord, registry = _coordinator("w1", "w2")
    (done,) = coord.submit_tasks("round-old", [{"n": 0}])
    assert _assign(coord, "w1") == done
    assert coord.submit_result("w1", _result(done, "old"), {})  # w1 finished; w2 never had work
    before = {worker_id: (registry.get(worker_id).tasks_completed, registry.get(worker_id).tasks_failed) for worker_id in ("w1", "w2")}

    coord.submit_tasks("round-new", [{"n": 1}])

    after = {worker_id: (registry.get(worker_id).tasks_completed, registry.get(worker_id).tasks_failed) for worker_id in ("w1", "w2")}
    assert after == before == {"w1": (1, 0), "w2": (0, 0)}
    assert registry.get("w1").idle is True
    assert registry.get("w2").idle is True


def test_an_unfinished_prior_round_tasks_late_result_is_refused() -> None:
    coord, registry = _coordinator("w1", "w2")
    (old_id,) = coord.submit_tasks("round-old", [{"n": 0}])
    assert _assign(coord, "w1") == old_id

    new_ids = coord.submit_tasks("round-new", [{"n": 1}, {"n": 2}])
    assert registry.get("w1").idle is True  # released at the boundary, so it takes new work
    assignees = {_assign(coord, "w1"): "w1", _assign(coord, "w2"): "w2"}
    assert set(assignees) == set(new_ids)

    assert coord.submit_result("w1", _result(old_id, "old"), {}) is False
    assert coord._results == {}
    assert not coord._results_ready.is_set()

    for task_id, worker_id in assignees.items():
        assert coord.submit_result(worker_id, _result(task_id, f"new-{task_id}"), {})
    assert coord._results_ready.is_set()
    assert sorted(coord.collect_results(timeout=1.0)) == sorted(f"new-{task_id}" for task_id in new_ids)


def test_a_lingering_task_of_another_round_is_refused() -> None:
    registry = WorkerRegistry()
    registry.register("w1", {})
    protocol = _CountingProtocol()
    coord = WorkerCoordinator(registry, protocol)
    (new_id,) = coord.submit_tasks("round-new", [{"n": 0}])
    assert _assign(coord, "w1") == new_id
    coord._pending_tasks["stale-lingering-task"] = PendingTask(task_id="stale-lingering-task", round_id="round-old", payload={"n": 99}, assigned_worker_id="w1")

    assert coord.submit_result("w1", _result("stale-lingering-task", "old"), {}) is False
    assert "stale-lingering-task" not in coord._results
    # Refused before the parse and with no side effect: w1 keeps its round-new task, and nothing is requeued.
    assert protocol.parsed == []
    assert registry.get("w1").active_task_id == new_id
    assert coord._unassigned_tasks == []
    assert coord.submit_result("w1", _result(new_id, "new"), {})
    assert coord.collect_results(timeout=1.0) == ["new"]


# ======================================================================================
# The probe's routes
# ======================================================================================


def test_a_late_copy_of_a_completed_task_does_not_complete_the_next_round() -> None:
    coord, registry = _coordinator("w1")
    (task_a,) = coord.submit_tasks("round-A", [{"n": "A"}])
    assert _assign(coord, "w1") == task_a
    assert coord.submit_result("w1", _result(task_a, "A-value"), {})
    assert coord.collect_results(timeout=1.0) == ["A-value"]

    (task_b,) = coord.submit_tasks("round-B", [{"n": "B"}])
    assert _assign(coord, "w1") == task_b
    completed_before = registry.get("w1").tasks_completed

    assert coord.submit_result("w1", _result(task_a, "A-value, late copy"), {}) is False
    assert not coord._results_ready.is_set()
    assert registry.get("w1").active_task_id == task_b  # the copy did not free w1 from its round-B task
    assert registry.get("w1").tasks_completed == completed_before

    assert coord.submit_result("w1", _result(task_b, "B-value"), {})
    assert coord.collect_results(timeout=1.0) == ["B-value"]


def test_an_abandoned_rounds_undispatched_tasks_are_not_handed_out_in_the_next() -> None:
    coord, registry = _coordinator()
    coord.submit_tasks("round-A", [{"n": "A1"}, {"n": "A2"}])
    assert coord.collect_results(timeout=1.0) == []  # no worker: the wait ends at once

    (task_b,) = coord.submit_tasks("round-B", [{"n": "B1"}])
    registry.register("w1", {})
    assert _assign(coord, "w1") == task_b
    assert coord.get_next_assignment("w1") is None  # nothing of round A is left to hand out

    assert coord.submit_result("w1", _result(task_b, "B1-value"), {})
    assert coord.collect_results(timeout=1.0) == ["B1-value"]


def test_pending_tasks_count_does_not_grow_from_round_to_round() -> None:
    coord, _registry = _coordinator("w1")
    for n in range(10):
        (task_id,) = coord.submit_tasks(f"round-{n}", [{"n": n}])
        assert _assign(coord, "w1") == task_id
        assert coord.submit_result("w1", _result(task_id, n), {})
        assert coord.collect_results(timeout=1.0) == [n]
    assert coord.pending_tasks_count() == 1  # the current round's one task, completed but still tracked


def test_control_cancel_round_between_rounds_refuses_a_late_copy() -> None:
    """Control: the escape ``docs/REFERENCE.md`` named before the fix still holds."""
    coord, _registry = _coordinator("w1")
    (task_a,) = coord.submit_tasks("round-A", [{"n": "A"}])
    assert _assign(coord, "w1") == task_a
    assert coord.submit_result("w1", _result(task_a, "A-value"), {})
    coord.cancel_round()

    (task_b,) = coord.submit_tasks("round-B", [{"n": "B"}])
    assert _assign(coord, "w1") == task_b
    assert coord.submit_result("w1", _result(task_a, "A-value, late copy"), {}) is False
    assert coord.submit_result("w1", _result(task_b, "B-value"), {})
    assert coord.collect_results(timeout=1.0) == ["B-value"]


# ======================================================================================
# The duplicate check
# ======================================================================================


def test_control_a_duplicate_within_the_round_is_still_refused() -> None:
    """Control: a duplicate within the round is still refused (one round cannot show that the duplicate check runs first)."""
    coord, _registry = _coordinator("w1")
    (task_id,) = coord.submit_tasks("round-A", [{"n": 0}, {"n": 1}])[:1]
    assert _assign(coord, "w1") == task_id
    assert coord.submit_result("w1", _result(task_id, "first"), {})
    assert coord.submit_result("w1", _result(task_id, "second"), {}) is False
    assert list(coord._results.values()) == ["first"]
